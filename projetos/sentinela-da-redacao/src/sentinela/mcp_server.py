"""Servidor MCP (Model Context Protocol) da Sentinela — stdlib pura.

JSON-RPC 2.0 sobre stdio, como manda a especificação MCP: qualquer cliente
(Muse, IDE, automação) conecta e ganha as ferramentas da redação:
auditar pauta, conferir divergência entre canais, consultar a memória
(ledger), gerar proposta comercial dentro da tabela aprovada, registrar
lead inbound, medir conversão e fazer a conta de afiliado.

Zero dependências: não precisa instalar SDK. Se um dia quiser o SDK
oficial, as ferramentas aqui são as mesmas funções do núcleo.

Uso:  python -m sentinela mcp [--db sentinela.db]
      sentinela-mcp            (script instalado)
"""
from __future__ import annotations
import json, sys

from . import __version__
from .core import audit, similarity, cities, numbers, norm
from .ledger import Ledger
from .revenue import Funnel, PRICE_TABLE, GUARDRAILS, quote, affiliate_math
from .autopilot import build_plan
from .family import roster, council

PROTOCOL_VERSIONS = ("2025-03-26", "2024-11-05")

PAUTA_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string", "description": "Manchete com a cidade do fato na frente"},
        "city": {"type": "string", "description": "Cidade/local exato do fato (onde)"},
        "when": {"type": "string", "description": "Data/hora do fato (quando), ISO ou texto claro"},
        "body": {"type": "string", "description": "Texto da matéria"},
        "caption": {"type": "string", "description": "Legenda Instagram/Facebook"},
        "sources": {"type": "array", "items": {"type": "string"},
                    "description": "Fontes (oficial primeiro). Sem fonte, não publica."},
        "photo_credit": {"type": "string"},
        "meta_description": {"type": "string", "description": "Descrição própria, até ~155 caracteres"},
        "channels": {"type": "object", "additionalProperties": {"type": "string"},
                     "description": "Texto por canal (instagram/facebook/story) p/ conferir divergência"},
    },
    "required": ["title", "city", "when", "sources"],
}

TOOLS = [
    {"name": "audit_pauta",
     "description": "Frente de jornalismo completa (editor→redator→jurídico→questionador→auditor): "
                    "nota 0–10, bloqueios e portão. Reprovou, não publica. Salva no ledger por padrão.",
     "inputSchema": {"type": "object", "properties": {
         "pauta": PAUTA_SCHEMA,
         "save": {"type": "boolean", "default": True}}, "required": ["pauta"]}},
    {"name": "check_divergence",
     "description": "Questionador isolado: compara matéria × canais e aponta número/cidade divergente.",
     "inputSchema": {"type": "object", "properties": {"pauta": PAUTA_SCHEMA}, "required": ["pauta"]}},
    {"name": "check_duplicate",
     "description": "Similaridade TF-IDF da pauta contra o histórico do ledger (duplicidade).",
     "inputSchema": {"type": "object", "properties": {"pauta": PAUTA_SCHEMA}, "required": ["pauta"]}},
    {"name": "ledger_history",
     "description": "Memória da redação: últimas pautas auditadas com nota e decisão.",
     "inputSchema": {"type": "object", "properties": {
         "limit": {"type": "integer", "default": 20, "minimum": 1, "maximum": 100}}}},
    {"name": "price_table",
     "description": "Tabela comercial aprovada pelo Romário + trilhos de autonomia (só inbound, sem inventar preço).",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "make_quote",
     "description": "Proposta comercial pronta dentro da tabela (Pix, NF MEI). Recusa produto fora da "
                    "tabela e contexto de luto/tragédia/crime.",
     "inputSchema": {"type": "object", "properties": {
         "product": {"type": "string", "enum": list(PRICE_TABLE)},
         "business": {"type": "string", "default": ""},
         "context": {"type": "string", "default": "",
                     "description": "Contexto da conversa/matéria, p/ barrar oferta em tragédia"}},
         "required": ["product"]}},
    {"name": "lead_add",
     "description": "Registra lead INBOUND (direct/comentário/WhatsApp/indicação). Abordagem fria é recusada.",
     "inputSchema": {"type": "object", "properties": {
         "business": {"type": "string"},
         "channel": {"type": "string", "enum": ["direct", "comentario", "whatsapp", "indicacao"],
                     "default": "direct"},
         "product": {"type": "string", "default": ""},
         "note": {"type": "string", "default": ""}}, "required": ["business"]}},
    {"name": "lead_move",
     "description": "Move lead no funil (lead→proposta→fechado/perdido). Fechado calcula valor da tabela "
                    "e gera o reporte pro Romário.",
     "inputSchema": {"type": "object", "properties": {
         "lead_id": {"type": "integer"},
         "stage": {"type": "string", "enum": list(Funnel.STAGES)}}, "required": ["lead_id", "stage"]}},
    {"name": "funnel_stats",
     "description": "Conversão real: leads por estágio, valor fechado e % de conversão. Dinheiro, não vaidade.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "family_roster",
     "description": "A Família Sentinela: 9 agentes (Vigia, Editor, Redator, Jurídico, Questionador, "
                    "Auditor, Caçador, Tesoureiro, Cronista), mandatos e trilhos de liberdade.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "family_council",
     "description": "Conselho da família: cada agente vota na pauta e nas oportunidades zero-caixa; "
                    "um bloqueio trava (gate BLOQUEADO). Diário e próximas ações.",
     "inputSchema": {"type": "object", "properties": {
         "pauta": PAUTA_SCHEMA,
         "opportunities": {"type": "array", "items": {"type": "object"},
                           "description": "Oportunidades descobertas (custo, prazo, fonte oficial)"}}}},
    {"name": "autopilot_plan",
     "description": "Autopilot zero-caixa: fila ordenada de oportunidades, rejeitando custo>0, "
                    "oferecer serviço, abordagem fria, mineração, sem fonte ou prazo vencido.",
     "inputSchema": {"type": "object", "properties": {
         "opportunities": {"type": "array", "items": {"type": "object"}}},
         "required": ["opportunities"]}},
    {"name": "affiliate_math",
     "description": "Conta fechada de afiliado: comissão/venda, vendas e cliques para a meta, regra matar/escalar 14 dias.",
     "inputSchema": {"type": "object", "properties": {
         "price_brl": {"type": "number"}, "commission_pct": {"type": "number"},
         "target_brl": {"type": "number", "default": 100},
         "conversion_pct": {"type": "number", "default": 2}},
         "required": ["price_brl", "commission_pct"]}},
]


class SentinelaMCP:
    """Despachante JSON-RPC testável sem stdio: handle(msg) -> resposta|None."""

    def __init__(self, db_path: str = "sentinela.db"):
        self.db_path = db_path
        self.ledger = Ledger(db_path)
        self.funnel = Funnel(db_path)

    # ---- ferramentas ----
    def call_tool(self, name: str, args: dict) -> dict:
        args = args or {}
        if name == "audit_pauta":
            pauta = args["pauta"]
            report = audit(pauta, self.ledger.history())
            if args.get("save", True):
                self.ledger.add(pauta, report)
            out = report.to_dict()
            out["gate"] = "PUBLICA" if report.approved else "NÃO PUBLICA — corrigir bloqueios"
            return out
        if name == "check_divergence":
            pauta = args["pauta"]; city = pauta.get("city", "")
            base = numbers(pauta.get("title", "") + " " + pauta.get("body", ""))
            problems = []
            for ch, txt in (pauta.get("channels") or {}).items():
                extra = numbers(txt) - base
                if extra:
                    problems.append(f"{ch}: número fora da matéria {sorted(extra)}")
                cc = cities(txt)
                if city and cc and city not in cc:
                    problems.append(f"{ch}: nomeia outra cidade {sorted(cc)}")
            return {"divergent": bool(problems), "problems": problems}
        if name == "check_duplicate":
            pauta = args["pauta"]
            text = pauta.get("title", "") + " " + pauta.get("body", "")
            best = max((similarity(text, h.get("title", "") + " " + h.get("body", ""))
                        for h in self.ledger.history()), default=0.0)
            return {"max_similarity": best, "duplicate": best >= 0.82}
        if name == "ledger_history":
            limit = max(1, min(100, int(args.get("limit", 20))))
            rows = self.ledger.rows()[:limit]
            return {"pautas": [{"created": r[0], "title": r[1], "city": r[2],
                                "score": r[3], "approved": bool(r[4])} for r in rows]}
        if name == "price_table":
            return {"table": PRICE_TABLE, "guardrails": GUARDRAILS}
        if name == "make_quote":
            return quote(args["product"], args.get("business", ""), args.get("context", ""))
        if name == "lead_add":
            return self.funnel.add(args["business"], args.get("channel", "direct"),
                                   args.get("product", ""), args.get("note", ""))
        if name == "lead_move":
            return self.funnel.move(int(args["lead_id"]), args["stage"])
        if name == "funnel_stats":
            return self.funnel.stats()
        if name == "family_roster":
            return roster()
        if name == "family_council":
            return council(pauta=args.get("pauta"), opportunities=args.get("opportunities"),
                           history=self.ledger.history())
        if name == "autopilot_plan":
            return build_plan(args.get("opportunities") or [])
        if name == "affiliate_math":
            return affiliate_math(float(args["price_brl"]), float(args["commission_pct"]),
                                  float(args.get("target_brl", 100)),
                                  float(args.get("conversion_pct", 2)))
        raise KeyError(f"ferramenta desconhecida: {name}")

    # ---- protocolo MCP / JSON-RPC 2.0 ----
    def handle(self, msg: dict):
        method, mid, params = msg.get("method"), msg.get("id"), msg.get("params") or {}
        if mid is None:  # notificação (ex.: notifications/initialized): sem resposta
            return None
        try:
            if method == "initialize":
                asked = params.get("protocolVersion")
                version = asked if asked in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0]
                result = {"protocolVersion": version,
                          "capabilities": {"tools": {}},
                          "serverInfo": {"name": "sentinela-da-redacao", "version": __version__},
                          "instructions": "Auditor de redação regional + motor de receita legal do "
                                          "Mídia Querência. Sem fonte/onde/quando, não publica. "
                                          "Venda só inbound, só na tabela aprovada."}
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": TOOLS}
            elif method == "tools/call":
                data = self.call_tool(params.get("name", ""), params.get("arguments") or {})
                result = {"content": [{"type": "text",
                                       "text": json.dumps(data, ensure_ascii=False, indent=2)}],
                          "structuredContent": data, "isError": False}
            else:
                return {"jsonrpc": "2.0", "id": mid,
                        "error": {"code": -32601, "message": f"método não suportado: {method}"}}
        except Exception as exc:  # erro de ferramenta volta como isError, não derruba o servidor
            if method == "tools/call":
                result = {"content": [{"type": "text", "text": f"erro: {exc}"}], "isError": True}
            else:
                return {"jsonrpc": "2.0", "id": mid,
                        "error": {"code": -32603, "message": str(exc)}}
        return {"jsonrpc": "2.0", "id": mid, "result": result}

    def serve_stdio(self, stdin=None, stdout=None) -> int:
        stdin, stdout = stdin or sys.stdin, stdout or sys.stdout
        for line in stdin:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue
            resp = self.handle(msg)
            if resp is not None:
                stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
                stdout.flush()
        return 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    db = "sentinela.db"
    if "--db" in argv:
        db = argv[argv.index("--db") + 1]
    return SentinelaMCP(db).serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
