"""yuheng-access自测入口：python3 tests/test_fence_rule_engine.py 或 python -m unittest discover -s tests"""
import importlib.util
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MOD_DIR = os.path.abspath(os.path.join(HERE, ".."))
if MOD_DIR not in sys.path:
    sys.path.insert(0, MOD_DIR)
MOD_PATH = os.path.join(MOD_DIR, "fence_rule_engine.py")


def _load():
    spec = importlib.util.spec_from_file_location("fence_rule_engine", MOD_PATH)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class SelfTest(unittest.TestCase):
    def test_component_selftest(self):
        # 各组件 selftest 返回约定不一：0/None/True 均视为通过，1/False 为失败
        self.assertIn(_load().selftest(), (0, None, True))


if __name__ == "__main__":
    unittest.main(verbosity=2)
