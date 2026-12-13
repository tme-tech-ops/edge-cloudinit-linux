"""Additional disks without a datastore path go to the OS disk's datastore."""
import ast
import unittest
from pathlib import Path

import jmespath
import yaml


ROOT = Path(__file__).resolve().parents[1]


def disks_expression(path, node, known):
    """The node's additional_disks jmespath, with the concat parts filled in from known."""
    inputs = yaml.safe_load((ROOT / path).read_text())["node_templates"][node]["properties"][
        "resource_config"]["deployment"]["inputs"]
    parts = inputs["additional_disks"]["jmespath"][0]["concat"]
    return "".join(p if isinstance(p, str) else known[str(next(iter(p.values())))] for p in parts)


class BaseVmTests(unittest.TestCase):
    expression = disks_expression("vm/definitions.yaml", "base_vm", {"disk_wrapper": "/Shared_DataStore"})

    def disks(self, enabled, disks):
        return jmespath.search(self.expression, [enabled, disks])

    def test_empty_missing_and_null_path(self):
        for disk in ({"disk": ""}, {}, {"disk": None}):
            with self.subTest(disk=disk):
                self.assertEqual([{"name": "a", "storage": 16, "storage_unit": "GB", "disk": "/Shared_DataStore"}],
                                 self.disks(True, [{"name": "a", "storage": 16, "storage_unit": "GB", **disk}]))

    def test_named_path_is_passed_unchanged(self):
        # A running deployment keeps the paths it has, so its next update changes nothing.
        disks = [{"name": "a", "disk": "/DataStore0", "storage": 16, "storage_unit": "GB"},
                 {"name": "b", "disk": "/DataStore1", "storage": 1}]
        self.assertEqual(disks, self.disks(True, disks))

    def test_no_disks(self):
        for enabled, disks in ((False, [{"name": "a"}]), (True, []), (True, None), (None, None)):
            with self.subTest(enabled=enabled, disks=disks):
                self.assertEqual([], self.disks(enabled, disks))


class AdditionalVmTests(unittest.TestCase):
    expression = disks_expression("multi-node/definitions.yaml", "add_vm",
                                  {"['add_vm_prep_config', 'vm_name']": "vm2",
                                   "['add_vm_prep_config', 'disk']": "/DataStore1"})

    def disks(self, **vm):
        return jmespath.search(self.expression, [{"name": "other", "add_disks": True, "disks": [{"name": "x"}]},
                                                 {"name": "vm2", **vm}])

    def test_empty_and_named_path(self):
        self.assertEqual(
            [{"name": "a", "disk": "/DataStore1", "storage": 16, "storage_unit": "GB"},
             {"name": "b", "disk": "/Shared_DataStore", "storage": 8, "storage_unit": "TB"}],
            self.disks(add_disks=True, disks=[{"name": "a", "disk": "", "storage": 16},
                                              {"name": "b", "disk": "/Shared_DataStore", "storage": 8,
                                               "storage_unit": "TB"}]))

    def test_no_disks(self):
        self.assertEqual([], self.disks(add_disks=False, disks=[{"name": "a"}]))
        self.assertEqual([], self.disks(add_disks=True, disks=None))

    def test_prepare_script_accepts_a_disk_without_path(self):
        path = ROOT / "multi-node/scripts/prepare_additional_vm.py"
        tree = ast.parse(path.read_text())
        body = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "build_additional_disks"]
        namespace = {}
        exec(compile(ast.Module(body=body, type_ignores=[]), path, "exec"), namespace)
        build = namespace["build_additional_disks"]
        self.assertEqual("/DataStore1", build([{"name": "a", "storage": 1}], "/DataStore1")[0]["disk"])
        self.assertEqual("/X", build([{"name": "a", "storage": 1, "disk": "/X"}], "/DataStore1")[0]["disk"])


class FormDefaultTests(unittest.TestCase):
    def test_no_vm_suggests_a_datastore(self):
        files = [ROOT / "vm/inputs.yaml"] + [ROOT / f"multi-node/vm_{n}_inputs.yaml" for n in range(2, 11)]
        for path in files:
            types = yaml.safe_load(path.read_text())["data_types"]
            name = next(t for t in types if t.endswith("additional_disks"))
            with self.subTest(file=path.name):
                disk = types[name]["properties"]["disk"]
                self.assertEqual("", disk["default"])
                self.assertFalse(disk["required"])


if __name__ == "__main__":
    unittest.main()
