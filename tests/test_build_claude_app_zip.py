import importlib.util
import tempfile
import unittest
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_claude_app_zip", ROOT / "scripts" / "build_claude_app_zip.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class BuildClaudeAppZipTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.tmp = Path(self.temp_dir.name)

    def write_skill(self, text):
        path = self.tmp / "SKILL.md"
        path.write_text(text, encoding="utf-8")
        return path

    def test_canonical_skill_packages_under_named_folder(self):
        out = self.tmp / "out" / "skill.zip"
        name, dropped = builder.build(ROOT / "skills" / "i-have-adhd" / "SKILL.md", out, ROOT / "LICENSE")
        self.assertEqual(name, "i-have-adhd")
        self.assertIn("disable-model-invocation", dropped)
        with zipfile.ZipFile(out) as zf:
            self.assertEqual(sorted(zf.namelist()), ["i-have-adhd/LICENSE", "i-have-adhd/SKILL.md"])
            packaged = zf.read("i-have-adhd/SKILL.md").decode("utf-8")
        self.assertNotIn("disable-model-invocation", packaged)
        self.assertIn("metadata:\n  tags:", packaged)  # spec keys and children kept
        source_body = (ROOT / "skills" / "i-have-adhd" / "SKILL.md").read_text(encoding="utf-8").split("\n---\n", 1)[1]
        self.assertTrue(packaged.endswith(source_body))

    def test_everyday_edition_packages(self):
        out = self.tmp / "everyday.zip"
        name, dropped = builder.build(ROOT / "claude-app" / "everyday" / "i-have-adhd" / "SKILL.md", out, None)
        self.assertEqual(name, "i-have-adhd")
        self.assertEqual(dropped, [])

    def test_build_is_reproducible(self):
        a, b = self.tmp / "a.zip", self.tmp / "b.zip"
        src = ROOT / "skills" / "i-have-adhd" / "SKILL.md"
        builder.build(src, a, None)
        builder.build(src, b, None)
        self.assertEqual(a.read_bytes(), b.read_bytes())

    def test_rejects_bad_name(self):
        path = self.write_skill("---\nname: Bad_Name\ndescription: x\n---\nbody\n")
        with self.assertRaises(builder.SkillError):
            builder.build(path, self.tmp / "x.zip", None)

    def test_rejects_long_description(self):
        path = self.write_skill(f"---\nname: ok\ndescription: {'a' * 1025}\n---\nbody\n")
        with self.assertRaises(builder.SkillError):
            builder.build(path, self.tmp / "x.zip", None)

    def test_rejects_missing_frontmatter(self):
        path = self.write_skill("# no frontmatter\n")
        with self.assertRaises(builder.SkillError):
            builder.build(path, self.tmp / "x.zip", None)

    def test_does_not_modify_source(self):
        src = self.write_skill("---\nname: ok\ndescription: d\ndisable-model-invocation: true\n---\nbody\n")
        before = src.read_bytes()
        builder.build(src, self.tmp / "x.zip", None)
        self.assertEqual(src.read_bytes(), before)

    def test_cli_rejects_non_zip_output(self):
        with self.assertRaises(SystemExit):
            builder.main(["--skill", str(ROOT / "skills" / "i-have-adhd" / "SKILL.md"), "--out", str(self.tmp / "x.tar")])


if __name__ == "__main__":
    unittest.main()
