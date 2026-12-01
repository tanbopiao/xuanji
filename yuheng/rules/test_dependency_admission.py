#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dependency_admission 规则包自测入口。

用法：
    python3 yuheng/rules/test_dependency_admission.py
    或：python3 -m pytest yuheng/rules -q
"""
import importlib.util
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))

_spec = importlib.util.spec_from_file_location(
    "dependency_admission", os.path.join(HERE, "dependency_admission.py"))
adm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(adm)


def _record(gates=None, questions=None):
    gates = gates if gates is not None else {g: "pass" for g in adm.HARD_GATES}
    questions = questions if questions is not None else {
        "real_problem": True, "verifiable": True, "alignment": True,
        "architectural": True, "cost_aware": True}
    return {"name": "dep-x", "gates": gates, "questions": questions}


class TestEvaluate(unittest.TestCase):
    def test_architectural_aligned_admits_proposal(self):
        r = adm.evaluate(_record())
        self.assertEqual(r["verdict"], "admit_proposal")

    def test_surface_useful_admits_light(self):
        q = {"real_problem": True, "verifiable": True, "alignment": True,
             "architectural": False, "cost_aware": True}
        r = adm.evaluate(_record(questions=q))
        self.assertEqual(r["verdict"], "admit_light")

    def test_failed_gate_holds(self):
        gates = {g: "pass" for g in adm.HARD_GATES}
        gates["license"] = "fail"
        r = adm.evaluate(_record(gates=gates))
        self.assertEqual(r["verdict"], "hold")
        self.assertTrue(any("license" in x for x in r["reasons"]))

    def test_missing_gate_holds_fail_closed(self):
        gates = {g: "pass" for g in adm.HARD_GATES}
        del gates["concentration"]
        r = adm.evaluate(_record(gates=gates))
        self.assertEqual(r["verdict"], "hold")
        self.assertTrue(any("concentration" in x for x in r["reasons"]))

    def test_missing_gates_object_holds(self):
        r = adm.evaluate({"name": "dep-x"})
        self.assertEqual(r["verdict"], "hold")

    def test_missing_questions_holds(self):
        r = adm.evaluate(_record(questions={}))
        self.assertEqual(r["verdict"], "hold")

    def test_nothing_useful_rejects(self):
        q = {"real_problem": False, "verifiable": False, "alignment": False,
             "architectural": False, "cost_aware": False}
        r = adm.evaluate(_record(questions=q))
        self.assertEqual(r["verdict"], "reject")

    def test_verdicts_vocabulary(self):
        for v in ("admit_proposal", "admit_light", "hold", "reject"):
            self.assertIn(v, adm.VERDICTS)


if __name__ == "__main__":
    unittest.main(verbosity=2)
