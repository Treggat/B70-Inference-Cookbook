#!/usr/bin/env python3
"""Plants mistakes in a small fake cookbook and expects check_docs.py to report each. python tools/test_check_docs.py"""
import os
import subprocess
import sys
import tempfile
import unittest

CHECK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_docs.py")
GOOD = {
    "README.md": "[e](eng/README.md) [r](eng/rec/README.md)\n",
    "eng/README.md": "[r](rec/README.md)\n",
    "eng/rec/README.md": "# R\n\n## Layout\n\n| path | what |\n|---|---|\n| `run.sh` | runs |\n",
    "eng/rec/run.sh": "echo hi\n",
    "eng/rec/docs/RECIPE.md": "# Recipe\n",
    "eng/rec/docs/PITFALLS.md": "# Pitfalls\n",
    "tools/private_names.txt": "\\bour-box\\b\tname of our own setup\n",
    ".gitignore": "tools/private_names.txt\n",
}


class CheckDocs(unittest.TestCase):
    def check(self, changes, drop=()):
        with tempfile.TemporaryDirectory() as root:
            for path, text in {**GOOD, **changes}.items():
                if path in drop:
                    continue
                full = os.path.join(root, path)
                os.makedirs(os.path.dirname(full), exist_ok=True)
                with open(full, "w", encoding="utf-8") as f:
                    f.write(text)
            subprocess.run(["git", "init", "-q", root], check=True)
            p = subprocess.run([sys.executable, CHECK, root], capture_output=True, text=True)
            return p.returncode, p.stdout

    def expect(self, words, changes, drop=()):
        code, out = self.check(changes, drop)
        self.assertEqual(code, 1, out)
        self.assertIn(words, out)

    def test_clean_book(self):
        self.assertEqual(self.check({}), (0, "OK\n"))

    def test_private_address_in_a_recipe(self):
        self.expect("private IP address", {"eng/rec/run.sh": "curl http://192.168.1.7:80\n"})

    def test_private_name_in_a_patch(self):
        self.expect("local path", {"eng/rec/run.sh": "ls /home/someone/x\n"})

    def test_patch_context_is_upstreams_but_added_lines_are_ours(self):
        self.assertEqual(self.check({"docs/x.patch": " see 192.168.1.7\n"})[0], 0)
        self.expect("private IP address", {"docs/x.patch": "+see 192.168.1.7\n"})

    def test_credit_line_of_a_patch(self):
        self.assertEqual(self.check({"docs/x.patch": "Co-Authored-By: DSH Local Build <x@example.com>\n"})[0], 0)

    def test_our_seat_name(self):
        self.expect("name of our own setup", {"docs/x.md": "load it on our-box\n"})

    def test_broken_link(self):
        self.expect("broken link", {"eng/rec/docs/RECIPE.md": "[x](../gone.md)\n"})

    def test_link_to_an_old_book(self):
        self.expect("use a relative link", {"docs/x.md": "[x](https://github.com/Treggat/B70-Vllm-Cookbook)\n"})

    def test_recipe_missing_from_its_chapter(self):
        self.expect("eng/README.md: no row", {"eng/README.md": "nothing\n"})

    def test_recipe_missing_from_the_front_page(self):
        self.expect("README.md: no front-page row linking eng/rec", {"README.md": "[e](eng/README.md)\n"})

    def test_archived_recipe_may_be_off_the_front_page(self):
        self.assertEqual(self.check({"README.md": "[e](eng/README.md)\n",
                                     "eng/README.md": "## Archive\n\n[r](rec/README.md)\n"})[0], 0)

    def test_engine_missing_from_the_front_page(self):
        self.expect("linking eng/README.md", {"README.md": "[r](eng/rec/README.md)\n"})

    def test_recipe_without_a_page(self):
        self.expect("eng/rec: missing README.md", {}, drop=("eng/rec/README.md",))

    def test_file_outside_the_layout(self):
        self.expect("does not cover", {"eng/rec/extra.py": "x = 1\n"})


if __name__ == "__main__":
    unittest.main()
