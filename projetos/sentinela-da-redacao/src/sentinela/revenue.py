"""Motor de receita legal do Mídia Querência.

Autonomia com trilhos: vender só dentro da tabela aprovada por Romário
(2026-12-16), só inbound (abordagem fria encerrada em 2026-12-20),
sem inventar preço/desconto/resultado, sem oferta em luto/tragédia/crime,
#publi na primeira tela. Preço fora da tabela, gasto e desconto são
decisão do Romário — este módulo recusa e sinaliza, não improvisa.
"""
from __future__ import annotations
import datetime, json, sqlite3

# Tabela aprovada por Romário em 2026-12-16 (vagas) + Vitrine.
PRICE_TABLE = {
    "essencial": {"name": "Vaga Essencial", "price": 79, "period": "único",
                  "includes": ["arte inclusa", "post no Instagram e Facebook", "nota fiscal MEI"]},
    "destaque": {"name": "Vaga Destaque", "price": 149, "period": "único",
                 "includes": ["arte inclusa", "post + story", "fixado 48h", "nota fiscal MEI"]},
    "premium": {"name": "Vaga Premium", "price": 249, "period": "único",
                "includes": ["arte inclusa", "post + story + matéria no portal", "fixado 7 dias", "nota fiscal MEI"]},
    "empresa": {"name": "Plano Empresa", "price": 499, "period": "mês",
                "includes": ["vagas ilimitadas no mês", "arte inclusa", "nota fiscal MEI"]},
    "vitrine": {"name": "Vitrine Querência", "price": 297, "period": "mês (lançamento; depois R$ 397)",
                "includes": ["4 posts Instagram/Facebook", "8 stories", "1 matéria no portal",
                             "atualização do Google", "vagas inclusas", "nota fiscal MEI"]},
}

GUARDRAILS = [
    "Só inbound: quem chamar no direct/comentário. Abordagem fria encerrada (2026-12-20, 0 fechamentos).",
    "Preço só da tabela aprovada; fora dela ou com desconto = decisão do Romário.",
    "Nunca inventar preço, desconto, escassez, audiência ou resultado.",
    "Sem oferta em matéria de luto, tragédia ou crime. #publi na primeira tela.",
    "Chave Pix só no fechamento, no direct — nunca em arte, legenda ou página pública.",
    "Nota fiscal MEI mencionada em toda proposta.",
    "Reportar só venda fechada, pagamento a confirmar ou decisão do Romário.",
]

FORBIDDEN_CONTEXTS = ("luto", "tragédia", "tragedia", "morte", "crime", "assassinato", "acidente fatal")


def quote(product: str, business: str = "", context: str = "") -> dict:
    """Proposta pronta dentro da tabela. Recusa contexto proibido/produto fora da tabela."""
    key = (product or "").strip().lower()
    if key not in PRICE_TABLE:
        return {"ok": False, "reason": f"produto fora da tabela aprovada: {product!r}",
                "decision_needed": "Romário define preço/produto novo", "table": list(PRICE_TABLE)}
    ctx = (context or "").lower()
    hit = [c for c in FORBIDDEN_CONTEXTS if c in ctx]
    if hit:
        return {"ok": False, "reason": f"sem oferta em contexto de {hit[0]} (regra da casa)",
                "decision_needed": None}
    p = PRICE_TABLE[key]
    who = f" para {business}" if business else ""
    text = (f"Olá! Aqui é o Mídia Querência. A {p['name']}{who} sai por "
            f"R$ {p['price']}/{p['period'] if p['period'] != 'único' else 'pagamento único'}: "
            + ", ".join(p["includes"]) + ". Pagamento via Pix, com nota fiscal MEI. "
            "Quer que eu já monte a arte?")
    return {"ok": True, "product": key, "name": p["name"], "price_brl": p["price"],
            "period": p["period"], "includes": p["includes"], "proposal_text": text,
            "guardrails": GUARDRAILS}


def affiliate_math(price_brl: float, commission_pct: float, target_brl: float = 100.0,
                   conversion_pct: float = 2.0) -> dict:
    """Conta fechada de afiliado: comissão/venda, vendas e cliques p/ meta, matar/escalar."""
    if price_brl <= 0 or commission_pct <= 0 or conversion_pct <= 0:
        return {"ok": False, "reason": "preço, comissão e conversão precisam ser > 0 (sem inventar número)"}
    per_sale = round(price_brl * commission_pct / 100, 2)
    sales = -(-target_brl // per_sale) if per_sale else 0
    clicks = int(-(-sales // (conversion_pct / 100)))
    return {"ok": True, "commission_per_sale_brl": per_sale, "sales_for_target": int(sales),
            "clicks_needed_at_conversion": clicks, "target_brl": target_brl,
            "rule": "testar 14 dias: sem clique/conversão, matar; converteu, escalar. "
                    "Vídeo linkado só com produto físico real em uso. Preço = vitrine do dia."}


class Funnel:
    """Funil inbound no mesmo SQLite do ledger: lead → proposta → fechamento."""

    STAGES = ("lead", "proposta", "fechado", "perdido")

    def __init__(self, path: str = "sentinela.db"):
        self.db = sqlite3.connect(path)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS leads(id INTEGER PRIMARY KEY, created TEXT, business TEXT,"
            " channel TEXT, product TEXT, stage TEXT, value_brl REAL, note TEXT)")

    def add(self, business: str, channel: str = "direct", product: str = "", note: str = "") -> dict:
        if channel not in ("direct", "comentario", "whatsapp", "indicacao"):
            return {"ok": False, "reason": "só inbound (direct/comentario/whatsapp/indicacao); "
                                            "abordagem fria encerrada em 2026-12-20"}
        cur = self.db.execute(
            "INSERT INTO leads(created,business,channel,product,stage,value_brl,note) VALUES(?,?,?,?,?,?,?)",
            (datetime.datetime.now().isoformat(timespec="seconds"), business, channel,
             product, "lead", 0, note))
        self.db.commit()
        return {"ok": True, "lead_id": cur.lastrowid, "stage": "lead"}

    def move(self, lead_id: int, stage: str) -> dict:
        if stage not in self.STAGES:
            return {"ok": False, "reason": f"estágio inválido: {stage}", "stages": list(self.STAGES)}
        row = self.db.execute("SELECT product FROM leads WHERE id=?", (lead_id,)).fetchone()
        if not row:
            return {"ok": False, "reason": f"lead {lead_id} não existe"}
        value = PRICE_TABLE.get((row[0] or "").lower(), {}).get("price", 0) if stage == "fechado" else 0
        self.db.execute("UPDATE leads SET stage=?, value_brl=? WHERE id=?", (stage, value, lead_id))
        self.db.commit()
        out = {"ok": True, "lead_id": lead_id, "stage": stage, "value_brl": value}
        if stage == "fechado":
            out["report_to_romario"] = f"Venda fechada: R$ {value} (tabela aprovada). Confirmar Pix e emitir NF MEI."
        return out

    def stats(self) -> dict:
        rows = self.db.execute(
            "SELECT stage, COUNT(*), COALESCE(SUM(value_brl),0) FROM leads GROUP BY stage").fetchall()
        by = {s: {"count": c, "value_brl": v} for s, c, v in rows}
        total = sum(v["count"] for v in by.values())
        closed = by.get("fechado", {"count": 0, "value_brl": 0})
        return {"total_leads": total, "by_stage": by,
                "closed_value_brl": closed["value_brl"],
                "conversion_pct": round(100 * closed["count"] / total, 1) if total else 0.0}
