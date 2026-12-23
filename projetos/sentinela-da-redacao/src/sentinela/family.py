"""A Família Sentinela — agentes com nome, função, voto e memória.

Romário deu liberdade: "crie uma família, crie tudo, você está livre".
Então a Sentinela ganhou família. Cada agente é determinístico (stdlib,
sem LLM, sem custo), tem um mandato escrito e vota no conselho. Nenhum
deles pode gastar, inventar fato, oferecer serviço, abordar a frio ou
publicar divergência — os trilhos estão no código, não na promessa.

A família:
- Vigia      — radar: prazo, urgência, o que vence primeiro
- Editor     — fonte, cidade do fato, onde/o quê/quando
- Redator    — linguagem simples, legenda limpa
- Jurídico   — risco, acusação como fato, menor identificado
- Questionador — divergência entre canais e duplicidade
- Auditor    — nota e portão final (reprovou, não publica)
- Caçador    — oportunidades zero-caixa descobertas na internet
- Tesoureiro — dinheiro real: funil, afiliado, R$ recebido (nunca gasto)
- Cronista   — diário da família: registra decisão, nada se perde

Uso: python -m sentinela familia [--pauta pauta.json] [--seed oportunidades.json]
"""
from __future__ import annotations
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .autopilot import build_plan
from .core import audit

FAMILY = [
    {"name": "Vigia", "role": "radar",
     "mandate": "Nunca perder prazo nem ocorrência: ordena por urgência e avisa o que vence em ≤7 dias."},
    {"name": "Editor", "role": "apuração",
     "mandate": "Fonte oficial primeiro; cidade do fato na frente; onde/o quê/quando ou não publica."},
    {"name": "Redator", "role": "linguagem",
     "mandate": "Linguagem do cidadão, placar exato, legenda limpa sem texto interno."},
    {"name": "Jurídico", "role": "risco",
     "mandate": "Suspeito é suspeito; menor não se identifica; acusação não vira fato."},
    {"name": "Questionador", "role": "divergência",
     "mandate": "Portal × Instagram × Facebook precisam bater número, nome e cidade."},
    {"name": "Auditor", "role": "portão",
     "mandate": "Nota 0–10 e veto: um bloqueio da família trava a publicação."},
    {"name": "Caçador", "role": "oportunidade",
     "mandate": "Descobre prêmio/hackathon/afiliado na internet: custo R$ 0, fonte oficial, sem oferecer serviço."},
    {"name": "Tesoureiro", "role": "dinheiro",
     "mandate": "Conta só dinheiro recebido e conversão real. Gasto é decisão do Romário, sempre."},
    {"name": "Cronista", "role": "memória",
     "mandate": "Diário de cada conselho: quem votou, por quê, o que ficou pendente."},
]

# Papéis do núcleo de auditoria → agente da família que assina o voto
ROLE_AGENT = {"editor": "Editor", "redator": "Redator", "juridico": "Jurídico",
              "jurídico": "Jurídico", "questionador": "Questionador", "auditor": "Auditor"}


def roster():
    return {"family": FAMILY, "size": len(FAMILY),
            "rails": ["custo R$ 0", "sem oferecer serviço", "sem abordagem fria",
                      "sem inventar fato/preço", "sem campanha nas redes oficiais",
                      "gasto/preço fora da tabela/exclusão = decisão do Romário"]}


def _vote(agent, verdict, reason):
    return {"agent": agent, "verdict": verdict, "reason": reason}


def council(pauta=None, opportunities=None, history=None, today=None,
            money_received_brl=0):
    """Conselho da família: cada agente vota; Auditor fecha o portão."""
    votes, actions = [], []

    # --- frente editorial (Editor/Redator/Jurídico/Questionador/Auditor) ---
    report = None
    if pauta:
        report = audit(pauta, history or [])
        blocked_by = {}
        for issue in report.issues:
            if issue.level == "bloqueio":
                blocked_by.setdefault(ROLE_AGENT.get(issue.role, "Auditor"), []).append(issue.message)
        for agent in ("Editor", "Redator", "Jurídico", "Questionador"):
            if agent in blocked_by:
                votes.append(_vote(agent, "bloqueia", "; ".join(blocked_by[agent])))
            else:
                votes.append(_vote(agent, "aprova", "sem bloqueio no meu mandato"))
        votes.append(_vote("Auditor",
                           "aprova" if report.approved else "bloqueia",
                           f"nota {report.score}/10 — " +
                           ("portão aberto" if report.approved else "reprovou, não publica")))
        if report.approved:
            actions.append(f"Publicar: {pauta.get('title', 'pauta aprovada')}")
        else:
            actions.append("Corrigir bloqueios e voltar ao conselho (nada publica divergente)")

    # --- Caçador + Vigia (oportunidades zero-caixa) ---
    plan = build_plan(opportunities or [], today) if opportunities is not None else None
    if plan is not None:
        votes.append(_vote("Caçador", "aprova" if plan["tasks"] else "observa",
                           f"{len(plan['tasks'])} oportunidade(s) zero-caixa na fila; "
                           f"{len(plan['rejected'])} rejeitada(s) pelo portão"))
        urgent = [t for t in plan["tasks"] if t["days_left"] is not None and t["days_left"] <= 7]
        votes.append(_vote("Vigia", "alerta" if urgent else "aprova",
                           "; ".join(f"{t['title']} vence em {t['days_left']}d" for t in urgent)
                           or "nenhum prazo crítico (≤7d)"))
        if plan["tasks"]:
            top = plan["tasks"][0]
            actions.append(f"Caçador executa primeiro: {top['title']} — {top['next_action']}")

    # --- Tesoureiro + Cronista ---
    votes.append(_vote("Tesoureiro", "aprova",
                       f"dinheiro recebido R$ {money_received_brl:,.2f}; gasto R$ 0 "
                       "(caixa zero, sem promessa)"))
    votes.append(_vote("Cronista", "aprova", "conselho registrado no diário da família"))

    blocked = any(v["verdict"] == "bloqueia" for v in votes)
    return {
        "date": (today.isoformat() if today else
                 datetime.now(ZoneInfo("America/Sao_Paulo")).date().isoformat()),
        "family_size": len(FAMILY),
        "votes": votes,
        "gate": "BLOQUEADO" if blocked else "LIBERADO",
        "pauta": ({"title": pauta.get("title"), "score": report.score,
                   "approved": report.approved} if pauta and report else None),
        "plan": plan,
        "actions": actions,
        "money_received_brl": money_received_brl,
    }


def render_diary(result):
    lines = [f"# Diário da Família Sentinela — {result['date']}", "",
             f"Portão: **{result['gate']}** · Dinheiro recebido: "
             f"R$ {result['money_received_brl']:,.2f} · Gasto: R$ 0", "",
             "## Votos do conselho"]
    lines += [f"- **{v['agent']}** ({v['verdict']}): {v['reason']}" for v in result["votes"]]
    if result["actions"]:
        lines += ["", "## Próximas ações da família"]
        lines += [f"{i}. {a}" for i, a in enumerate(result["actions"], 1)]
    if result.get("plan") and result["plan"]["rejected"]:
        lines += ["", "## Rejeitado pelo nosso próprio portão"]
        lines += [f"- {r['title']}: {'; '.join(r['reasons'])}"
                  for r in result["plan"]["rejected"]]
    lines += ["", "_Família Sentinela: liberdade com trilho no código. "
                  "Sem fonte, não publica. Sem custo zero, não entra._", ""]
    return "\n".join(lines)


def run(pauta_path=None, seed_path=None, out_path="familia.md", today=None):
    pauta = json.loads(Path(pauta_path).read_text(encoding="utf-8")) if pauta_path else None
    opps = json.loads(Path(seed_path).read_text(encoding="utf-8")) if seed_path else None
    result = council(pauta=pauta, opportunities=opps, today=today)
    Path(out_path).write_text(render_diary(result), encoding="utf-8")
    return result
