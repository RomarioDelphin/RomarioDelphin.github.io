import sys, unittest
from datetime import date
sys.path.insert(0, "src")
from sentinela.autopilot import build_plan, evaluate

TODAY = date(2026, 12, 22)
BASE = {"title": "Prêmio", "kind": "prize", "cost_brl": 0, "prize_brl": 15000,
        "effort_hours": 6, "deadline": "2026-12-31", "source_url": "https://gov.br/x"}

class Autopilot(unittest.TestCase):
    def test_approves_zero_cost_with_source(self):
        self.assertTrue(evaluate(BASE, TODAY)["approved"])
    def test_rejects_cost_mining_and_no_source(self):
        self.assertFalse(evaluate({**BASE, "cost_brl": 10}, TODAY)["approved"])
        self.assertFalse(evaluate({**BASE, "kind": "mining"}, TODAY)["approved"])
        self.assertFalse(evaluate({**BASE, "source_url": ""}, TODAY)["approved"])
        self.assertFalse(evaluate({**BASE, "kind": "offer_service"}, TODAY)["approved"])
    def test_plan_orders_by_score_and_lists_rejected(self):
        plan = build_plan([BASE, {**BASE, "title": "Taxa", "cost_brl": 5}], TODAY)
        self.assertEqual(plan["tasks"][0]["title"], "Prêmio")
        self.assertEqual(plan["rejected"][0]["title"], "Taxa")
        self.assertEqual(plan["money_received_brl"], 0)

if __name__ == "__main__":
    unittest.main()
