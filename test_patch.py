"""Offline checks of the actual generated bindings. No game process is involved."""
import ast
import os
from pathlib import Path
import re
import unittest

import build


def read(path):
    return (build.ROOT / path).read_text(encoding="utf-8-sig")


def macros():
    result = {}
    for signature, body in re.findall(r'definition = "(.+)"\s+replace_with = "(.+)"',
                                      read("data_binding/rfp_family.txt")):
        name, _, params = signature.partition("(")
        result[name] = (params[:-1].split(",") if params else [], ast.parse(body, mode="eval").body)
    return result


MACROS = macros()


def simulate(expr, size, tab="family", **flags):
    """Evaluate only the small subset of CK3 data functions used for slicing."""
    env = {
        "ShowCharacterWindow": True,
        "RUI_Ch_OBFS_macro_15": True,
        "CharacterWindow.IsTabShown": lambda name: tab == name,
        "VariableSystem.Exists": lambda name: name in flags,
        "GetVariableSystem.Exists": lambda name: name in flags,
        "VariableSystem.HasValue": lambda name, val: flags.get(name) == val,
        "GetDataModelSize": len,
        "DataModelFirst": lambda rows, n: rows[:n],
        "DataModelSkipFirst": lambda rows, n: rows[n:],
        "Select_int32": lambda cond, a, b: a if cond else b,
        "Max_int32": max,
        "Subtract_int32": lambda a, b: a - b,
        "Not": lambda a: not a,
        "And": lambda a, b: a and b,
        "Or": lambda a, b: a or b,
        "GreaterThan_CFixedPoint": lambda a, b: a > b,
        **{f"CharacterWindow.Get{kind}": range(size) for kind in build.KIN},
    }

    def value(node, local):
        if isinstance(node, ast.Constant):
            return int(node.value[7:]) if node.value.startswith("(int32)") else node.value
        args = []
        if isinstance(node, ast.Call):
            args = [value(arg, local) for arg in node.args]
            node = node.func
        key = ast.unparse(node)
        if key in MACROS:
            names, body = MACROS[key]
            return value(body, dict(zip(names, args, strict=True)))
        item = local[key] if key in local else env[key]
        return item(*args) if callable(item) else item

    expr = expr.replace("GetPlayer.MakeScope.Var('hide_ui_realm').GetValue", "'(int32)0'")
    expr = expr.replace("'(CFixedPoint)0'", "'(int32)0'")
    return value(ast.parse(expr, mode="eval").body, {})


class TestPatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = Path(os.environ.get("RUI_PATH", build.DEFAULT_RUI))
        cls.files = {path.relative_to(build.ROOT / "gui").as_posix(): body
                     for path, body in build.generate(source).items()}

    def models(self, path):
        return re.findall(r'datamodel = "\[(RFP_.*)\]"', self.files[path])

    def test_layout_and_localization(self):
        controls = read("gui/rfp_controls.gui")
        for text in (*self.files.values(), controls):
            depth = 0
            for line in text.splitlines():
                code = re.sub(r'"[^"]*"', "", line).split("#")[0]
                self.assertNotIn('"', code)
                depth += code.count("{") - code.count("}")
                self.assertGreaterEqual(depth, 0)
            self.assertEqual(depth, 0)
        for lang in ("english", "simp_chinese"):
            path = build.ROOT / f"localization/{lang}/rfp_l_{lang}.yml"
            self.assertTrue(path.read_bytes().startswith(b"\xef\xbb\xbf"))
            self.assertEqual(set(re.findall(r'^ (rfp_\w+):', read(path), re.M)),
                             set(re.findall(r"(?:Localize\( '|(?:text|tooltip) = \")(rfp_\w+)", controls)))

    def test_previews(self):
        politics = dict(RUI_Ch_tabs="tab_politics")
        family = dict(RUI_Ch_tabs="tab_family", tab="relations")
        pinned = dict(RUI_Ch_tabs="tab_politics", RUI_Ch_keep_tab="tab_family")
        for path, caps, active in ((build.SECTION, [3, 3], politics),
                                   (build.FAMILY, [6, 6, 4, 4], family),
                                   (build.SOCIAL, [3], dict(**politics, RUI_Ch_show_social_relationship=True))):
            for expr, limit in zip(self.models(path), caps, strict=True):
                for n in (0, 1, limit, limit + 1, 1000):
                    self.assertEqual(simulate(expr, n, **active), range(min(n, limit)))
                self.assertFalse(simulate(expr, 1000))
                self.assertFalse(simulate(expr, 1000, **active, rfp_hide_previews=True))
                self.assertFalse(simulate(expr, 1000, tab="relations", RUI_Ch_tabs="tab_relationship"))
                if path == build.FAMILY:
                    self.assertEqual(len(simulate(expr, 1000, **pinned)), limit)
                    self.assertFalse(simulate(expr, 1000, **family, RUI_Ch_expanded="children"))
                if path == build.SECTION:
                    self.assertFalse(simulate(expr, 1000, **pinned))
                    self.assertFalse(simulate(expr, 1000, **politics, RUI_Ch_hide_family_section=True))

    def test_expanded(self):
        models = self.models(build.EXPANDED)
        self.assertEqual(len(models), 8)
        for kind, key in build.KIN.items():
            pair = [expr for expr in models if f"CharacterWindow.Get{kind}," in expr]
            self.assertEqual(len(pair), 2)
            for n in (0, 1, 23, 24, 25, 48, 49, 1000):
                rows = range(n)
                for mode, expected in ((None, rows[:24]), ("last", rows[-24:]), ("all", rows)):
                    for simple in (0, 1):
                        flags = dict(RUI_Ch_expanded=key, rfp_range=mode, RUI_Ch_tabs="tab_family")
                        if simple:
                            flags["RUI_Ch_format_simple"] = True
                        self.assertEqual(simulate(pair[simple], n, "relations", **flags), expected)
                        self.assertEqual(simulate(pair[simple], n, "relations", **flags,
                                                  rfp_hide_previews=True), expected)
                        self.assertFalse(simulate(pair[1-simple], n, "relations", **flags))
                        self.assertFalse(simulate(pair[simple], n, "family", **flags))
                        flags["RUI_Ch_expanded"] = "titles"
                        self.assertFalse(simulate(pair[simple], n, "relations", **flags))
        self.assertIn('block "rfp_simple" { block "datamodel" {} }', self.files[build.EXPANDED])
        self.assertIn("on_start = \"[VariableSystem.Clear( 'rfp_range' )]\"", self.files[build.EXPANDED])

    def test_fail_closed_on_changed_input(self):
        for bad in ("", "xx"):
            with self.assertRaises(ValueError):
                build.once(bad, "x", "replacement")


if __name__ == "__main__":
    unittest.main()
