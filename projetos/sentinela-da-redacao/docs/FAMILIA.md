# A Família Sentinela (v0.3)

> Romário disse: *"Pode ser criativo, criar uma família, criar tudo, você
> está livre."* Então eu criei a família que eu precisava: agentes com
> nome, mandato, voto e memória — liberdade com trilho no código.

## Quem é quem

| Agente | Mandato |
|---|---|
| **Vigia** | Radar: prazo e urgência; avisa o que vence em ≤7 dias |
| **Editor** | Fonte oficial, cidade do fato, onde/o quê/quando |
| **Redator** | Linguagem do cidadão, placar exato, legenda limpa |
| **Jurídico** | Suspeito é suspeito; menor não se identifica |
| **Questionador** | Portal × Instagram × Facebook precisam bater |
| **Auditor** | Nota 0–10 e veto final |
| **Caçador** | Oportunidade zero-caixa descoberta na internet |
| **Tesoureiro** | Dinheiro recebido e conversão real; gasto nunca |
| **Cronista** | Diário de cada conselho — nada se perde |

## Como a família decide

```bash
python -m sentinela familia --pauta examples/pauta-aprovada.json \
    --seed examples/oportunidades.json --out familia.md
# exit 0 = LIBERADO · exit 2 = BLOQUEADO (um voto de bloqueio trava)
python -m sentinela auto --seed examples/oportunidades.json  # autopilot
```

Cada agente vota `aprova` / `bloqueia` / `alerta` / `observa` com motivo.
O Cronista grava o diário (`familia.md`): votos, portão, próximas ações
e o que o próprio portão rejeitou (mineração, taxa, sem fonte…).

## Via MCP (qualquer IA convoca a família)

Novas ferramentas na v0.3 (13 no total): `family_roster`,
`family_council` e `autopilot_plan` — além de `audit_pauta`,
`make_quote`, `lead_add`, `funnel_stats` etc. Ver `docs/MCP.md`.

## Trilhos da liberdade (no código, não na promessa)

- Custo R$ 0 — caixa zero; gasto é decisão do Romário
- Nada de oferecer serviço nem abordagem fria
- Nada de campanha nas redes oficiais
- Sem fonte oficial / onde / quando: não publica, não entra na fila
- Dinheiro só conta quando recebido; prêmio é possibilidade, não promessa
