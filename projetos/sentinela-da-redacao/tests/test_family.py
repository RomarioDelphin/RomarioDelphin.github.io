import sys, unittest
from datetime import date
sys.path.insert(0, "src")
from sentinela.family import FAMILY, roster, council, render_diary

TODAY = date(2026, 12, 22)
OPP = {"title": "Prêmio", "kind": "prize", "cost_brl": 0, "prize_brl": 15000,
       "effort_hours": 6, "deadline": "2026-12-31", "source_url": "https://gov.br/x",
       "next_action": "publicar reportagem elegível"}
PAUTA_OK = {"title": "QUERÊNCIA — usina deve operar em julho de 2027",
            "city": "Querência", "when": "2026-12-22",
            "body": "QUERÊNCIA — A usina deve operar em julho de 2027, segundo a empresa.",
            "caption": "QUERÊNCIA — usina em julho de 2027. Manda pra quem mora em Querência.",
            "sources": ["https://example.gov.br/fonte"], "photo_credit": "Divulgação",
            "meta_description": "Querência: usina deve operar em julho de 2027."}
PAUTA_BAD = {"title": "Manchete sem cidade", "city": "", "when": "",
             "body": "texto", "caption": "beleza Romário legenda pra colar",
             "sources": []}

class Family(unittest.TestCase):
    def test_roster_has_nine_agents_with_mandates(self):
        r = roster()
        self.assertEqual(r["size"], 9)
        self.assertTrue(all(a["mandate"] for a in FAMILY))
        names = {a["name"] for a in FAMILY}
        self.assertTrue({"Vigia", "Caçador", "Tesoureiro", "Cronista"} <= names)

    def test_council_blocks_bad_pauta(self):
        result = council(pauta=PAUTA_BAD, opportunities=[OPP], today=TODAY)
        self.assertEqual(result["gate"], "BLOQUEADO")
        self.assertTrue(any(v["verdict"] == "bloqueia" for v in result["votes"]))

    def test_council_releases_good_pauta_and_zero_cost_hunt(self):
        result = council(pauta=PAUTA_OK, opportunities=[OPP], today=TODAY)
        self.assertEqual(result["gate"], "LIBERADO")
        self.assertEqual(result["money_received_brl"], 0)
        self.assertTrue(any("Caçador executa" in a for a in result["actions"]))

    def test_hunter_rejects_mining_and_cost(self):
        result = council(opportunities=[{**OPP, "kind": "mining", "title": "Minerar"},
                                        {**OPP, "cost_brl": 50, "title": "Taxa"}],
                         today=TODAY)
        self.assertEqual(len(result["plan"]["tasks"]), 0)
        self.assertEqual(len(result["plan"]["rejected"]), 2)

    def test_diary_renders_votes_and_gate(self):
        diary = render_diary(council(pauta=PAUTA_OK, opportunities=[OPP], today=TODAY))
        self.assertIn("Diário da Família Sentinela", diary)
        self.assertIn("Tesoureiro", diary)
        self.assertIn("R$ 0", diary)

if __name__ == "__main__":
    unittest.main()
