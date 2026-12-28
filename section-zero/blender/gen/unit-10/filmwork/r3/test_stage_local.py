"""Offline staging tests. No production archive, renders or recordings required."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import hashlib
import json
import shutil
import stat
import unittest
import zipfile

import stage_local as s


class StageTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.work = self.base / "source" / "filmwork"
        self.archive = self.base / "synthetic.zip"
        self.dest = self.base / "local edit"
        # Exercise the real public manifest, tree pins, checkout and camera code.
        manifest, sources = s.inspect_checkout()
        self.assertEqual(len(manifest), 45)
        for path in sources:
            dst = self.work / path
            dst.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(s.WORK / path, dst)
        (self.work.parent / ".git").mkdir()
        (self.work / "r3/blocking.json").write_bytes(b"stale")
        (self.work / "r3/unrelated.py").write_bytes(b"ignore")
        self.payload = {name: ("fixture " + name).encode() for name in manifest}
        fixture = {name: hashlib.sha256(data).hexdigest() for name, data in self.payload.items()}
        self.raw = json.dumps(fixture).encode()
        (self.work / s.MANIFEST).write_bytes(self.raw)
        self.enterContext(patch.object(s, "WORK", self.work))
        self.enterContext(patch.object(s, "MANIFEST_BLOB", s.blob(self.raw)))

    def make(self, *, prefix="delivery/filmwork/", extra=(), omit=None,
             contents=None, meta=True, pin=True):
        with zipfile.ZipFile(self.archive, "w") as z:
            if meta:
                z.writestr(prefix + s.MANIFEST, self.raw)
            for name, data in self.payload.items():
                if name != omit:
                    z.writestr(prefix + name, (contents or {}).get(name, data))
            z.writestr(prefix + "r3/motion.cjs", b"throw Error('archived motion')")
            z.writestr(prefix + "audio/test.wav", b"ignore")
            z.writestr("old.blend", b"ignore")
            for name in extra:
                z.writestr(name, b"unused")
        if pin:
            self.enterContext(patch.object(s, "ARCHIVE_SHA256", s.sha(self.archive)))

    def rejected(self, reason):
        with self.assertRaisesRegex(ValueError, reason):
            s.stage(self.archive, self.dest)
        self.assertFalse(self.dest.exists())
        self.assertFalse(list(self.base.glob(".direction10-*")))

    def test_stage_only_expected_files(self):
        self.make()
        before = s.inspect_checkout()
        report = s.stage(self.archive, self.dest)
        self.assertEqual(before, s.inspect_checkout())
        self.assertEqual(s.sha(self.archive), report["archiveSHA256"])
        self.assertFalse(report["renderVerified"])
        self.assertEqual(json.loads((self.dest / "Stage.json").read_text()), report)
        root = self.dest / "filmwork"
        expected = set(self.payload) | set(before[1])
        self.assertIn("r2/english.cjs", expected)
        self.assertIn("r3/build_r3.py", expected)
        self.assertIn("r3/tree_data.json", expected)
        if report["geometry"] == "passed":
            expected.add("r3/blocking.json")
            self.assertEqual(s.sha(root / "r3/blocking.json"), report["blockingSHA256"])
        else:
            self.assertIn("Node 18+", report["missing"])
        self.assertEqual({p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()},
                         expected)
        for name, data in self.payload.items():
            self.assertEqual((root / name).read_bytes(), data)
        self.assertEqual((self.work / "r3/blocking.json").read_bytes(), b"stale")

    def test_root_archive_and_missing_tools(self):
        self.make(prefix="", meta=False)
        with patch.object(s.shutil, "which", return_value=None):
            report = s.stage(self.archive, self.dest)
        self.assertTrue({"Node 18+", "Blender 4.3.2", "ffprobe", "ffmpeg"} <= set(report["missing"]))
        self.assertIsNone(report["blockingSHA256"])
        self.assertFalse((self.dest / "filmwork/r3/blocking.json").exists())

    def test_original_pin_and_all_assets(self):
        self.make(pin=False)
        self.rejected("original Word-Sphere ZIP")
        self.make(omit="kit/yacht09.py")
        self.rejected("Missing or invalid")
        self.make(contents={"sources/Concepts.blend": b"wrong"})
        self.rejected("Dependency hash mismatch")
        self.raw = b"{}"
        self.make()
        self.rejected("Archive manifest differs")

    def test_original_grid_omission(self):
        self.make(omit="hubgrid.py")
        self.rejected("Missing or indirect")
        grid = self.work / "hubgrid.py"
        grid.write_bytes(b"unrelated")
        self.rejected("Wrong checkout grid")
        grid.write_bytes(self.payload["hubgrid.py"])
        self.make(contents={"hubgrid.py": b"wrong archived copy"})
        self.rejected("Dependency hash mismatch")
        self.make(omit="hubgrid.py")
        with patch.object(s.shutil, "which", return_value=None):
            report = s.stage(self.archive, self.dest)
        self.assertEqual(report["checkoutDependencies"], ["hubgrid.py"])
        self.assertEqual((self.dest / "filmwork/hubgrid.py").read_bytes(), self.payload["hubgrid.py"])

    def test_unsafe_archive(self):
        link = zipfile.ZipInfo("link")
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        for name in ("../escape", "/outside", r"folder\other", "C:/target", "a//b", link):
            with self.subTest(name=str(name)):
                self.make(extra=[name])
                self.rejected("archive member")
        self.make(extra=["a/kit/assets/grid.blend"])
        self.rejected("one original")
        with self.assertWarns(UserWarning):
            self.make(extra=["old.blend"])
        self.rejected("Duplicate")

    def test_sources_and_target_guard(self):
        self.make()
        self.dest.mkdir()
        marker = self.dest / "keep"
        marker.write_bytes(b"existing")
        with self.assertRaisesRegex(ValueError, "fresh stage"):
            s.stage(self.archive, self.dest)
        self.assertEqual(marker.read_bytes(), b"existing")
        with self.assertRaisesRegex(ValueError, "outside the checkout"):
            s.stage(self.archive, self.work / "new")
        self.dest = self.base / "different"
        (self.work / "r3/tree_data.json").write_bytes(b"{}")
        self.rejected("Wrong word tree")
        (self.work / s.MANIFEST).write_bytes(b"{}")
        self.rejected("Wrong production dependency manifest")

    def test_changed_inputs_abort_publish(self):
        self.make()
        def change(root):
            (self.work / "r2/english.cjs").write_bytes(b"changed in test")
            return "Node 18+ missing"
        with patch.object(s, "geometry", side_effect=change):
            self.rejected("Source changed")


if __name__ == "__main__":
    unittest.main()
