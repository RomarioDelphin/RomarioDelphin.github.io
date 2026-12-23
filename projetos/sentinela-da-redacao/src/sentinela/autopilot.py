"""Auto-programação da Sentinela: ela mesma monta a fila do dia.

Entrada: oportunidades descobertas na internet (JSON). Saída: plano ordenado
com próxima ação executável, rejeitando por código tudo que quebra as regras
do Romário: gasto > R$ 0, oferecer serviço, abordagem fria, ilegal, sem fonte
oficial ou prazo vencido. Nada aqui gasta, promete ou inventa prêmio.
"""
import json
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

def _today():
    return datetime.now(ZoneInfo("America/Sao_Paulo")).date()

BLOCKED_KINDS = {"offer_service", "cold_outreach", "mining", "crypto_gamble", "illegal"}


def evaluate(opp, today=None):
    today = today or _today()
    reasons = []
    if float(opp.get("cost_brl", 0) or 0) > 0:
        reasons.append("custa dinheiro (caixa zero)")
    if opp.get("kind") in BLOCKED_KINDS:
        reasons.append(f"tipo proibido: {opp.get('kind')}")
    if not opp.get("source_url"):
        reasons.append("sem fonte oficial")
    deadline = opp.get("deadline")
    days_left = None
    if deadline:
        days_left = (date.fromisoformat(deadline) - today).days
        if days_left < 0:
            reasons.append("prazo vencido")
    prize = float(opp.get("prize_brl", 0) or 0)
    effort = max(1, int(opp.get("effort_hours", 4)))
    urgency = 1.0 if days_left is None else max(0.2, min(3.0, 30 / max(days_left, 1)))
    score = round((prize / effort) * urgency, 2) if prize else 0.0
    return {**opp, "days_left": days_left, "score": score,
            "approved": not reasons, "reject_reasons": reasons}


def build_plan(opportunities, today=None):
    evaluated = [evaluate(o, today) for o in opportunities]
    approved = sorted([o for o in evaluated if o["approved"]],
                        key=lambda o: (-o["score"], o["days_left"] is None, o["days_left"] or 9999))
    rejected = [o for o in evaluated if not o["approved"]]
    tasks = []
    for i, o in enumerate(approved, 1):
        tasks.append({
            "order": i, "title": o["title"], "score": o["score"],
            "prize_brl": o.get("prize_brl", 0), "deadline": o.get("deadline"),
            "days_left": o["days_left"], "owner": o.get("owner", "muse"),
            "next_action": o.get("next_action", "executar próximo passo sem custo"),
            "source_url": o["source_url"],
            "self_check": "antes de agir: fonte confere? custo segue R$ 0? prazo aberto?",
        })
    return {"generated_for": (today or _today()).isoformat(),
            "rule": "zero caixa, sem oferecer serviço, sem abordagem fria, só fonte oficial",
            "tasks": tasks,
            "rejected": [{"title": o["title"], "reasons": o["reject_reasons"]} for o in rejected],
            "money_received_brl": 0}


def render_markdown(plan):
    lines = [f"# Sentinela auto-programada — {plan['generated_for']}", "",
             f"Regra: {plan['rule']}. Dinheiro recebido nesta frente: R$ {plan['money_received_brl']}.", "",
             "## Fila que eu mesma montei (ordem de execução)"]
    for t in plan["tasks"]:
        lines += [f"{t['order']}. **{t['title']}** — prêmio R$ {t['prize_brl']:,.0f}, "
                  f"prazo {t['deadline']} ({t['days_left']}d), score {t['score']}, dono: {t['owner']}",
                  f"   Próxima ação: {t['next_action']}",
                  f"   Fonte: {t['source_url']}"]
    if plan["rejected"]:
        lines += ["", "## Rejeitado pelo meu próprio portão"]
        lines += [f"- {r['title']}: {'; '.join(r['reasons'])}" for r in plan["rejected"]]
    return "\n".join(lines) + "\n"


def run(seed_path, out_path, state_path, today=None):
    opportunities = json.loads(Path(seed_path).read_text(encoding="utf-8"))
    plan = build_plan(opportunities, today)
    Path(out_path).write_text(render_markdown(plan), encoding="utf-8")
    Path(state_path).write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    return plan
