import io, json, os, sys, tempfile, unittest
sys.path.insert(0, "src")
from sentinela.mcp_server import SentinelaMCP, TOOLS
from sentinela.revenue import quote, affiliate_math, Funnel

OK = {"title": "Querência: obra entregue em 22/12", "city": "Querência", "when": "2026-12-22",
      "body": "Querência — obra entregue.", "caption": "QUERÊNCIA — obra entregue em 22/12.",
      "sources": ["https://fonte"], "photo_credit": "Foto: PM",
      "meta_description": "Querência: obra entregue.",
      "channels": {"instagram": "Querência: obra entregue"}}


class MCPTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.mcp = SentinelaMCP(os.path.join(self.tmp, "t.db"))

    def rpc(self, method, params=None, mid=1):
        return self.mcp.handle({"jsonrpc": "2.0", "id": mid, "method": method, "params": params or {}})

    def test_initialize_negotiates(self):
        r = self.rpc("initialize", {"protocolVersion": "2024-11-05"})
        self.assertEqual(r["result"]["protocolVersion"], "2024-11-05")
        self.assertEqual(r["result"]["serverInfo"]["name"], "sentinela-da-redacao")

    def test_tools_list(self):
        names = [t["name"] for t in self.rpc("tools/list")["result"]["tools"]]
        for expected in ("audit_pauta", "make_quote", "lead_add", "funnel_stats", "affiliate_math"):
            self.assertIn(expected, names)
        self.assertEqual(len(names), len(TOOLS))

    def test_audit_tool_gate(self):
        r = self.rpc("tools/call", {"name": "audit_pauta", "arguments": {"pauta": OK}})
        data = r["result"]["structuredContent"]
        self.assertTrue(data["approved"]); self.assertEqual(data["gate"], "PUBLICA")
        bad = dict(OK, sources=[])
        r2 = self.rpc("tools/call", {"name": "audit_pauta",
                                     "arguments": {"pauta": bad, "save": False}}, mid=2)
        self.assertFalse(r2["result"]["structuredContent"]["approved"])

    def test_notification_no_reply_and_unknown_method(self):
        self.assertIsNone(self.mcp.handle({"jsonrpc": "2.0", "method": "notifications/initialized"}))
        self.assertEqual(self.rpc("nope")["error"]["code"], -32601)

    def test_stdio_roundtrip(self):
        lines = "\n".join(json.dumps(m) for m in [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
             "params": {"name": "price_table", "arguments": {}}}]) + "\n"
        out = io.StringIO()
        self.mcp.serve_stdio(io.StringIO(lines), out)
        replies = [json.loads(l) for l in out.getvalue().splitlines()]
        self.assertEqual([r["id"] for r in replies], [1, 2])
        self.assertIn("destaque", replies[1]["result"]["structuredContent"]["table"])


class RevenueTest(unittest.TestCase):
    def test_quote_inside_table(self):
        q = quote("destaque", "Loja X")
        self.assertTrue(q["ok"]); self.assertEqual(q["price_brl"], 149)
        self.assertIn("nota fiscal MEI", q["proposal_text"])

    def test_quote_refuses_outside_table_and_tragedy(self):
        self.assertFalse(quote("baratinho")["ok"])
        self.assertFalse(quote("vitrine", context="matéria de tragédia na rodovia")["ok"])

    def test_funnel_inbound_only_and_close(self):
        f = Funnel(os.path.join(tempfile.mkdtemp(), "f.db"))
        self.assertFalse(f.add("Loja Fria", channel="cold_dm")["ok"])
        lead = f.add("Loja X", "direct", "vitrine")
        self.assertTrue(lead["ok"])
        closed = f.move(lead["lead_id"], "fechado")
        self.assertEqual(closed["value_brl"], 297)
        stats = f.stats()
        self.assertEqual(stats["closed_value_brl"], 297)
        self.assertEqual(stats["conversion_pct"], 100.0)

    def test_affiliate_math(self):
        m = affiliate_math(100, 10, target_brl=100, conversion_pct=2)
        self.assertEqual(m["commission_per_sale_brl"], 10)
        self.assertEqual(m["sales_for_target"], 10)
        self.assertEqual(m["clicks_needed_at_conversion"], 500)
        self.assertFalse(affiliate_math(0, 10)["ok"])


if __name__ == "__main__":
    unittest.main()
