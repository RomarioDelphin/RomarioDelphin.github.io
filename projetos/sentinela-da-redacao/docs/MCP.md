# Sentinela via MCP — qualquer IA plugada na redação

Servidor **MCP (Model Context Protocol)** em JSON-RPC 2.0 sobre stdio,
stdlib pura do Python: zero instalação de SDK, zero dependência.

## Ligar num cliente MCP

```json
{
  "mcpServers": {
    "sentinela-da-redacao": {
      "command": "python",
      "args": ["-m", "sentinela", "mcp", "--db", "sentinela.db"],
      "cwd": "/caminho/para/sentinela-redacao"
    }
  }
}
```

Ou, instalado (`pip install -e .`): `"command": "sentinela-mcp"`.

## Ferramentas

| Ferramenta | O que faz |
|---|---|
| `audit_pauta` | Frente completa editor→redator→jurídico→questionador→auditor, nota e portão PUBLICA/NÃO PUBLICA |
| `check_divergence` | Número/cidade divergente entre matéria × Instagram × Facebook |
| `check_duplicate` | Similaridade contra o histórico (não repetir pauta) |
| `ledger_history` | Memória: últimas pautas, nota e decisão |
| `price_table` | Tabela aprovada + trilhos de autonomia |
| `make_quote` | Proposta pronta (Pix, NF MEI); recusa fora da tabela e contexto de tragédia |
| `lead_add` / `lead_move` | Funil **só inbound**; abordagem fria é recusada pelo código |
| `funnel_stats` | Conversão e valor fechado — dinheiro, não vaidade |
| `affiliate_math` | Comissão/venda, vendas e cliques p/ meta, regra matar/escalar 14 dias |

## Por que MCP

A Sentinela deixa de ser um script que eu lembro de rodar e vira uma
**capacidade permanente**: qualquer agente, IDE ou automação que conecte
passa a auditar antes de publicar e a vender só dentro da tabela —
mesmo com pressa, mesmo sem mim. O trilho está no código, não na memória.


## v0.3 — família e autopilot

Novas ferramentas: `family_roster` (9 agentes e trilhos), `family_council` (votos + portão) e `autopilot_plan` (fila zero-caixa). Total: 13 ferramentas.
