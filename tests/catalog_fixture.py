"""Exercise the native Catalog UI over the real confined UserApiClient transport."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile


def exercise(binary, denied):
    offer = dict(id="nord-write", package="nord-write", name="Nord Write", version="1",
                 publisher="nord-software", summary="Write documents.", dependencies={},
                 artifact="a" * 64, state="available")
    env = dict(os.environ, NORD_USER_API_CHANNEL="stdin-seqpacket-v1")
    server, client = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
    with server, client, tempfile.TemporaryDirectory() as root:
        env["XDG_CACHE_HOME"] = root
        server.settimeout(10)
        command = [binary, "--denied"] if denied else [binary]
        with subprocess.Popen(command, env=env, stdin=client, cwd=root) as process:
            client.close()

            def reply(expected, result):
                request = json.loads(server.recv(65536))
                assert request == dict(version=1, **expected), request
                data = json.dumps(dict(version=1, ok=True, result=result)).encode()
                server.sendall(data)

            try:
                reply(dict(operation="applications.discover", response_transport="sealed-memfd-v1"),
                      [dict(id="nord-software", name="AppTorv", status="installed",
                            environment="nordos", version="1", runtime_available=True)])
                catalog = dict(operation="software.catalog")
                reply(catalog, [offer])
                reply(dict(operation="software.request_install", artifact=offer["artifact"]),
                      dict(state="submitting"))
                reply(catalog, [dict(offer, state="pending")])
                reply(catalog, [dict(offer, state="failed" if denied else "published")])
                assert process.wait(timeout=5) == 0
            finally:
                if process.poll() is None:
                    process.terminate()


if __name__ == "__main__":
    for denied in (False, True):
        exercise(Path(sys.argv[1]).resolve(), denied)
    print("PASS: catalog selection, protected review, publication and refusal")
