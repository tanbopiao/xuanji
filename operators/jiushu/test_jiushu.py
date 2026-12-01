import unittest
from jiushu import JiushuMachine, Incident, STEPS, ESCALATION_THRESHOLD

class T(unittest.TestCase):
    def test_seven_steps_fixed_order(self):
        self.assertEqual(STEPS, ["辨乱","镇浊","重整","修补","平衡","沉淀","终勘"])
    def test_normal_incident_resolves_in_order(self):
        m = JiushuMachine()
        inc = m.handle(Incident(kind="文脉偏移", severity=4))
        self.assertTrue(inc.resolved); self.assertFalse(inc.escalated)
        self.assertTrue(m.audit_order(inc))
    def test_escalation_beyond_threshold(self):
        m = JiushuMachine()
        inc = m.handle(Incident(kind="根本性偏差", severity=9))
        self.assertTrue(inc.escalated); self.assertFalse(inc.resolved)
        self.assertIn("上报维护者人工复核", inc.log[-1])
    def test_mild_escalates_not(self):
        m = JiushuMachine()
        inc = m.handle(Incident(kind="微小漂移", severity=ESCALATION_THRESHOLD - 1))
        self.assertTrue(inc.resolved)

if __name__ == "__main__":
    unittest.main()
