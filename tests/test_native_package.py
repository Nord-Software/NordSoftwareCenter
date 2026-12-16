"""Exercise native packaging with a small payload and the actual Thor CLI."""

import hashlib
import json
import os
from pathlib import Path
import plistlib
import runpy
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
BUILD = runpy.run_path(str(ROOT / "scripts/build-native-package.py"))
THOR = Path(os.environ.get("NORD_PROJECTS", ROOT.parent)) / "NordThor/thor"


class NativePackagingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.icon = self.root / "icon.svg"
        self.icon.write_bytes(b"<svg/>")
        self.version = BUILD["native_version"](self.icon)
        self.files = BUILD["payload"](b"fixture", self.icon, self.version)

    def test_bundle(self):
        self.assertEqual(set(self.files), {
            "MacOS/nord-software", "MacOS/launch", "Info.plist",
            "Resources/branding.json", "Resources/LICENSE", "Resources/icon.svg",
        })
        for name, (mode, _) in self.files.items():
            self.assertEqual(mode, 0o755 if name.startswith("MacOS/") else 0o644)
        launch = self.files["MacOS/launch"][1]
        self.assertTrue(launch.endswith(b'exec "$HERE/nord-software" --native\n'))
        info = plistlib.loads(self.files["Info.plist"][1])
        self.assertEqual(info["CFBundleShortVersionString"], self.version)
        self.assertEqual(info["TypewriterID"], "nord-software")
        self.assertEqual(info["CFBundleIdentifier"], "org.nordos.software")
        self.assertEqual(info["NordOSRuntimeProfile"], "isolated-graphical-v1")
        self.assertIs(info["NordOSOutboundNetwork"], False)
        self.assertEqual(info["NordOSServiceCapabilities"], [])

    def test_version_tracks_content(self):
        self.icon.touch()
        self.assertEqual(self.version, BUILD["native_version"](self.icon))
        self.icon.write_bytes(b"<svg>changed</svg>")
        self.assertNotEqual(self.version, BUILD["native_version"](self.icon))

    def build(self, name):
        work = self.root / name
        work.mkdir()
        return BUILD["package"](work, THOR, self.files, self.version)

    @unittest.skipUnless(THOR.is_file(), "requires NordThor checkout")
    def test_reproducible(self):
        first = self.build("first")
        second = self.build("second")
        self.assertEqual(first.read_bytes(), second.read_bytes())

    @unittest.skipUnless(THOR.is_file(), "requires NordThor checkout")
    def test_development_signature(self):
        archive = self.build("signed")
        key = self.root / "private.pem"
        subprocess.run(["/usr/bin/openssl", "genpkey", "-algorithm", "ED25519",
                        "-out", key], check=True)
        key.chmod(0o600)
        with self.assertRaisesRegex(ValueError, "fingerprint mismatch"):
            BUILD["sign"](THOR, archive, key, "0" * 64)
        self.assertFalse(archive.with_suffix(".npkg.sig").exists())
        der = subprocess.check_output(["/usr/bin/openssl", "pkey", "-in", key,
                                       "-pubout", "-outform", "DER"])
        fingerprint = hashlib.sha256(der).hexdigest()
        _, _, verification = BUILD["sign"](THOR, archive, key, fingerprint)
        report = json.loads(verification.read_text())
        self.assertEqual(report["publisherKeySha256"], fingerprint)
        self.assertIs(report["authenticated"], True)
        self.assertIs(report["installationAuthorized"], False)
