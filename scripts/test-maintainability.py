# /// script
# requires-python = ">=3.11"
# dependencies = ["tree-sitter==0.27.0", "tree-sitter-language-pack==0.13.0"]
# ///
"""Run with uv run --no-project --script scripts/test-maintainability.py."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "assets/repository-template/.ai/scripts"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPTS))
from cc_metrics import analyze, compare


def findings(source, old=b"", lang="python"):
    result, partial = compare(old, source, lang)
    assert not partial
    return {f["metric"]: f["level"] for f in result}


def sample(lines=1, args=1, depth=0, decisions=0):
    signature = ", ".join("p%d" % i for i in range(args))
    body = ["def sample(" + signature + "):"]
    body.extend("    if p0: pass" for _ in range(decisions))
    body.extend("    " * (i + 1) + "if p0:" for i in range(depth))
    body.append("    " * (depth + 1) + "pass")
    body.extend(["    pass"] * (lines - len(body)))
    return ("\n".join(body) + "\n").encode()


class Metrics(unittest.TestCase):
    def test_all_bands(self):
        cases = [
            ("file_lines", 300, 500, lambda n: b"# line\n" * n),
            ("function_lines", 50, 80, lambda n: sample(lines=n)),
            ("parameters", 5, 7, lambda n: sample(args=n)),
            ("nesting", 3, 4, lambda n: sample(depth=n)),
            ("complexity", 10, 15, lambda n: sample(decisions=n-1)),
        ]
        for key, low, high, make in cases:
            with self.subTest(key=key):
                self.assertNotIn(key, findings(make(low)))
                self.assertEqual(findings(make(low+1))[key], "attention")
                self.assertEqual(findings(make(high))[key], "attention")
                self.assertEqual(findings(make(high+1))[key], "priority")
                self.assertNotIn(key, findings(make(high), make(high+1)))
                self.assertEqual(findings(make(high+2), make(high+1))[key], "priority")

    def test_grammars(self):
        sources = {
            "swift": "func f(_ a:Int, b:Int) { if a>0 && b>0 { return } }",
            "go": "package a\nfunc (s *S) f(a,b int){ if a>0 && b>0 {return} }",
            "java": "class C { void f(int a,int b){if (a>0 && b>0) return;} }",
            "kotlin": "fun f(a:Int, b:Int) { if (a>0 && b>0) return }\n",
            "c": "void f(int a,int b){if (a && b) return;}",
            "cpp": "int *f(int a,int b){if(a && b) return 0; return 0;}",
            "objc": "@implementation X\n- (void)f:(int)a b:(int)b {if(a && b) return;}\n@end",
            "javascript": "const f=(a,b)=>{if (a && b) return 1;}",
            "typescript": "function f(a:string,b?:boolean){if(a && b) return;}",
            "tsx": "const f=(a:string,b:boolean)=>{if(a && b) return <span/>;}",
            "rust": "fn f(a:bool,b:bool){if a && b {return;}}",
            "csharp": "class X {void F(bool a,bool b){if(a && b)return;}}",
            "python": "def f(a,/,*,b=True):\n    if a and b: pass\n",
        }
        for lang, source in sources.items():
            with self.subTest(lang=lang):
                groups, partial = analyze(source.encode(), lang)
                self.assertFalse(partial)
                fn, = [f for funcs in groups.values() for f in funcs]
                self.assertEqual((fn.parameters, fn.nesting, fn.complexity), (2, 1, 3))

    def test_component_positions_and_partial_parse(self):
        data = b'<template>if (a && b)</template>\n<script setup lang="uts">\n'
        data += b'function f(a,b,c,d,e,f){ let s = "|| if"; /* if(a){} */ }\n</script>'
        groups, partial = analyze(data, "vue")
        fn, = groups["f"]
        self.assertFalse(partial)
        self.assertEqual((fn.line, fn.parameters, fn.complexity), (3, 6, 1))
        self.assertTrue(analyze(b"func f( {", "go")[1])

    def test_control_flow_isolation(self):
        src = b"""function f(x) {
          if (x) { if (x) return 2; } else if (x) { return 3; }
          function inner() { while(x) { if(x) break; } }
        }"""
        groups, _ = analyze(src, "javascript")
        self.assertEqual((groups["f"][0].complexity, groups["f"][0].nesting), (4, 2))
        self.assertEqual(groups["f.inner"][0].complexity, 3)
        self.assertEqual(findings(b"\n" + sample(args=9), sample(args=9)), {})

    def test_linkage_guard_offsets(self):
        src = b'#ifdef __cplusplus\nextern "C" {\n#endif\nvoid f(void) { if (1) return; }\n'
        groups, partial = analyze(src + b"#ifdef __cplusplus\n}\n#endif\n", "c")
        self.assertFalse(partial)
        fn, = groups["f"]
        self.assertEqual((fn.line, fn.parameters, fn.complexity), (4, 0, 2))
        self.assertTrue(analyze(src, "c")[1])


class Repository(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.file = self.repo / "测试 file.py"

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo)

    def scan(self, *args):
        data = subprocess.check_output([sys.executable, "-B", str(SCRIPTS / "ai-maintainability.py"),
                                        "--repo", str(self.repo), "--json", *args])
        return json.loads(data)

    def test_delta_and_inventory(self):
        self.file.write_bytes(sample(lines=81))
        self.assertEqual(self.scan()["count"], 1)
        self.git("add", ".")
        self.git("commit", "-qm", "initial")
        self.assertEqual(self.scan()["count"], 0)
        self.assertEqual(self.scan("--inventory", "--days", "90")["findings"][0]["commits"], 1)
        self.git("mv", self.file.name, "renamed.py")
        self.file = self.repo / "renamed.py"
        self.assertEqual(self.scan("--staged")["count"], 0)
        self.file.write_bytes(sample(lines=83))
        self.git("add", ".")
        self.file.write_bytes(sample(lines=50))
        self.assertEqual(self.scan()["count"], 0)
        self.assertEqual(self.scan("--staged")["findings"][0]["before"], 81)
        self.git("commit", "-qm", "increase")
        self.assertEqual(self.scan("--base", "HEAD^", "--target", "HEAD")["findings"][0]["value"], 83)
        self.file.unlink()
        self.assertEqual(self.scan()["count"], 0)

    def test_exclusions(self):
        self.git("commit", "--allow-empty", "-qm", "empty")
        for name in ["vendor/lib.py", "include/3rdparty/lib.h", "config.json",
                     "node_modules/a.js", "x.pb.go", "a.min.js"]:
            path = self.repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(sample(lines=520))
        (self.repo / "code.go").write_bytes(b"// Code generated by test. DO NOT EDIT.\n" * 600)
        (self.repo / "link.py").symlink_to(self.repo / "vendor/lib.py")
        (self.repo / "binary.py").write_bytes(b"\0\n" * 600)
        self.assertEqual(self.scan()["scanned"], 0)

    def test_ci_commit_range(self):
        self.file.write_bytes(sample(args=5))
        self.git("add", ".")
        self.git("commit", "-qm", "baseline")
        base = self.git("rev-parse", "HEAD").decode().strip()
        self.file.write_bytes(sample(args=8))
        self.git("commit", "-qam", "increase")
        self.git("commit", "--allow-empty", "-qm", "unrelated")
        self.file.write_bytes(sample(args=3))
        env = dict(os.environ, CI_HEAD_SHA="HEAD", CI_COMMIT_BEFORE_SHA="")
        def check(ref):
            return subprocess.run(["sh", str(SCRIPTS / "ci-maintainability.sh")],
                                  env=dict(env, CI_BASE_SHA=ref), cwd=self.repo,
                                  check=True, text=True, capture_output=True).stdout

        self.assertIn("parameters 5 -> 8", check(base))
        self.assertIn("findings 0", check(""))
        self.assertIn("inventory", check("0" * 40))
        with self.assertRaises(subprocess.CalledProcessError):
            check("missing-ref")


if __name__ == "__main__":
    unittest.main()
