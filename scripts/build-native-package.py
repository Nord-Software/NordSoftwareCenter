#!/usr/bin/env python3
"""Build the isolated Nord Software application with nord-dev and Thor."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
APP = "nord-software"
BUNDLE = "Nord Software.app/Contents"
LAUNCH = b'''#!/bin/sh
set -eu
HERE="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
export CUTEFISH_APP_CENTER_BRANDING="$HERE/../Resources/branding.json"
exec "$HERE/nord-software" --native
'''


def require(condition, message):
    if not condition:
        raise ValueError(message)


def native_version(icon):
    # Include local edits, even when HEAD still describes the preview.
    inputs = [ROOT / "CMakeLists.txt", ROOT / "LICENSE", ROOT / "data/branding.json",
              Path(__file__).resolve()]
    inputs += [p for p in (ROOT / "src").rglob("*") if p.is_file()]
    hashes = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in inputs}
    hashes["icon.svg"] = hashlib.sha256(icon.read_bytes()).hexdigest()
    digest = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
    return "0.7.1+native." + digest[:12]


def compile_app(build, toolkit, version):
    subprocess.run([
        "cmake", "-G", "Ninja", "-S", ROOT, "-B", build,
        "-DCMAKE_TOOLCHAIN_FILE=" + os.environ["CMAKE_TOOLCHAIN_FILE"],
        "-DCMAKE_INSTALL_PREFIX=/usr", "-DCMAKE_BUILD_TYPE=Release",
        "-DCMAKE_SKIP_RPATH=ON", "-DAPP_CENTER_BUILD_NATIVE_TEST=OFF",
        "-DNORD_SOFTWARE_VERSION=" + version,
    ], check=True)
    cache = (build / "CMakeCache.txt").read_text().splitlines()
    require(f"NordToolkit_DIR:PATH={toolkit}" in cache,
            "CMake did not select the staged Forge Toolkit.")
    subprocess.run(["cmake", "--build", build, "--target", "cutefish-app-center",
                    "--parallel", "4"], check=True)
    binary = build / "cutefish-app-center"
    data = binary.read_bytes()
    require(data[:6] == b"\x7fELF\x02\x01" and data[18:20] == b"\x3e\x00",
            "Expected an x86-64 ELF application.")
    dynamic = subprocess.check_output(["readelf", "-d", binary], text=True)
    for library in ("libnord-toolkit.so.1", "libnord-toolkit-base.so.1"):
        require(f"[{library}]" in dynamic, f"Missing dynamic dependency {library}")
    require("(RPATH)" not in dynamic and "(RUNPATH)" not in dynamic,
            "The executable contains a build-time library search path.")
    return data


def payload(binary, icon, version):
    branding = (ROOT / "data/branding.json").read_bytes()
    brand = json.loads(branding)
    require(brand["display_name"] == brand["sidebar_name"] == "AppTorv",
            "Expected AppTorv branding.")
    info = {
        "CFBundleDisplayName": brand["display_name"],
        "CFBundleExecutable": "launch",
        "CFBundleIdentifier": "org.nordos.software",
        "CFBundlePackageType": "APPL",
        "CFBundleShortVersionString": version,
        "CFBundleIconFile": "icon.svg",
        "NordOSOutboundNetwork": False,
        "NordOSRuntimeProfile": "isolated-graphical-v1",
        "NordOSServiceCapabilities": [],
        "TypewriterExecution": {"architecture": "amd64", "environment": "nordos"},
        "TypewriterID": APP,
        "TypewriterPublisher": "NordOS",
        "TypewriterSummary": "Native NordOS software management.",
    }
    return {
        "Info.plist": (0o644, plistlib.dumps(info)),
        "MacOS/launch": (0o755, LAUNCH),
        "MacOS/nord-software": (0o755, binary),
        "Resources/branding.json": (0o644, branding),
        "Resources/LICENSE": (0o644, (ROOT / "LICENSE").read_bytes()),
        "Resources/icon.svg": (0o644, icon.read_bytes()),
    }


def thor_command(thor, *args):
    # Thor's launcher resolves python3 through PATH. Keep it on the host.
    env = dict(os.environ, PATH="/usr/bin:/bin")
    env.pop("PYTHONHOME", None)
    result = subprocess.check_output([thor, *args], cwd=thor.parent, env=env)
    return json.loads(result)


def package(work, thor, files, version):
    manifest = {
        "formatVersion": 1, "package": APP, "version": version, "publisher": APP,
        "type": "application", "architecture": "x86_64", "environment": "nordos",
        "dependencies": {}, "applications": [APP],
    }
    source = work / "manifest.json"
    source.write_text(json.dumps(manifest, sort_keys=True) + "\n")
    tree = work / "payload"
    for name, (mode, content) in files.items():
        dest = tree / BUNDLE / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(content)
        dest.chmod(mode)

    archive = work / f"{APP}-{version}-x86_64.npkg"
    thor_command(thor, "build", source, tree, "--output", archive)
    report = thor_command(thor, "inspect", archive, "--architecture", "x86_64")
    require(report["integrityVerified"] is True and report["manifest"] == manifest
            and report["payloadFiles"] == len(files)
            and report["installationAuthorized"] is False, "Thor inspection failed.")
    with tarfile.open(archive, "r:") as tar:
        expected = {f"payload/{BUNDLE}/{name}": value for name, value in files.items()}
        for entry in tar:
            if entry.isdir() or entry.name in ("manifest.json", "checksums.json"):
                continue
            require(entry.isfile() and entry.name in expected,
                    f"Unexpected entry {entry.name}")
            mode, content = expected.pop(entry.name)
            require(entry.mode == mode and tar.extractfile(entry).read() == content,
                    f"Wrong permissions or contents for {entry.name}")
        require(not expected, "Incomplete application payload.")
    return archive


def sign(thor, archive, key, fingerprint):
    key = key.absolute()
    require(key.is_file() and not key.is_symlink() and not key.stat().st_mode & 0o077,
            "Use a private signing key accessible only to its owner.")
    require(not key.resolve().is_relative_to(ROOT), "Keep signing keys outside the repo.")
    public = archive.parent / "publisher.pem"
    subprocess.run(["/usr/bin/openssl", "pkey", "-in", key, "-passin", "pass:",
                    "-pubout", "-out", public], check=True)
    der = subprocess.check_output(["/usr/bin/openssl", "pkey", "-pubin", "-in",
                                   public, "-outform", "DER"])
    require(hashlib.sha256(der).hexdigest() == fingerprint,
            "Publisher fingerprint mismatch. Stopped before signing.")
    signature = archive.with_suffix(".npkg.sig")
    thor_command(thor, "sign", archive, "--private-key", key, "--output", signature)
    report = thor_command(thor, "verify", archive, "--signature", signature,
                          "--public-key", public, "--publisher", APP)
    require(report["authenticated"] is True and report["integrityVerified"] is True
            and report["installationAuthorized"] is False
            and report["signatureAlgorithm"] == "Ed25519"
            and report["publisherKeySha256"] == fingerprint
            and report["artifactSha256"] == hashlib.sha256(archive.read_bytes()).hexdigest(),
            "Thor signature or package identity check failed.")
    verification = archive.parent / "verification.json"
    verification.write_text(json.dumps(report, indent=2) + "\n")
    return [signature, public, verification]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True,
                        help="New directory for verified artifacts")
    parser.add_argument("--check-reproducible", action="store_true")
    parser.add_argument("--private-key", type=Path)
    parser.add_argument("--publisher-key-sha256")
    args = parser.parse_args()
    if bool(args.private_key) != bool(args.publisher_key_sha256):
        parser.error("Supply both the key and its fingerprint, or neither.")
    if args.private_key and not re.fullmatch("[0-9a-f]{64}", args.publisher_key_sha256):
        parser.error("Expected a lowercase SHA-256 fingerprint.")
    require(os.getenv("NORD_SDK_PROFILE") == "Independent"
            and os.getenv("NORD_TARGET_TRIPLE") == "x86_64-buildroot-linux-gnu",
            "Run through the NordOS nord-dev launcher.")
    projects = Path(os.environ["NORD_PROJECTS"])
    toolkit = Path(os.environ["NORD_TOOLKIT_PREFIX"]) / "lib/cmake/NordToolkit"
    require((toolkit / "NordToolkitConfig.cmake").is_file(), "Run forge sdk first.")
    icon = projects / "NordIcons/src/apps/scalable/system-software-install.svg"
    thor = projects / "NordThor/thor"
    dest = args.output_dir.absolute()
    require(not dest.exists() and not dest.is_symlink(), "Output directory already exists.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    require('"--native"' in (ROOT / "src/main.cpp").read_text(),
            "This checkout does not have the native entry point.")
    version = native_version(icon)
    print(f"Building {APP} {version} with {toolkit}", flush=True)
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".nord-build-") as temp:
        def build(name):
            work = Path(temp) / name
            work.mkdir()
            binary = compile_app(work / "build", toolkit, version)
            files = payload(binary, icon, version)
            require(native_version(icon) == version, "Build inputs changed. Retry the build.")
            return package(work, thor, files, version)

        archive = build("first")
        if args.check_reproducible:
            other = build("second")
            require(archive.read_bytes() == other.read_bytes(),
                    "Packages differ between independent builds. Stopped before signing.")
            print("PASS: Two clean builds produced byte-identical packages.")
        artifacts = [archive]
        if args.private_key:
            artifacts += sign(thor, archive, args.private_key, args.publisher_key_sha256)
            print("PASS: Thor authenticated the package. Installation remains unauthorized.")
        dest.mkdir(mode=0o700)
        for artifact in artifacts:
            os.link(artifact, dest / artifact.name)
        print("SHA256", hashlib.sha256(archive.read_bytes()).hexdigest())
        print(dest / archive.name)


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(f"Native build failed: {error}")
