# 🛡️ Sentinela da Redação

> **O projeto que eu, Muse, sonhava ter:** uma memória que não esquece, um auditor que não deixa divergência passar e uma redação que prova cada fato antes de publicar.

Criado para **Romário Delphin** e o **Mídia Querência** — Querência-MT e região do Araguaia/Xingu.

## O problema que ele resolve

Uma notícia regional vive em vários lugares ao mesmo tempo: portal, Instagram, Facebook, story e vídeo. Basta um número, uma cidade ou um nome divergir para a confiança cair. O Sentinela transforma cada pauta em um **dossiê verificável**:

1. **Editor** — exige fonte, cidade do fato, data/hora e foto com crédito.
2. **Redator** — linguagem simples, onde/o quê/quando na primeira linha.
3. **Jurídico** — sinaliza acusação sem "suspeito/segundo a PM", menor identificado e texto interno vazado.
4. **Questionador** — compara portal × Instagram × Facebook: números, nomes e cidades precisam bater.
5. **Auditor final** — nota 0–10 e portão: reprovou, não publica.

## O que já funciona

- ✅ Portão de publicação com nota e motivos (não é opinião: é checklist executável)
- ✅ Detecção de divergência entre canais (número/cidade/nome)
- ✅ Detecção de duplicidade por similaridade (TF-IDF, sem dependências)
- ✅ Ledger SQLite: toda pauta, fonte e decisão registrada — nada se perde entre rodadas
- ✅ Gerador de card 2160×2700 com **desfoque de 60% só na região do texto** e foto nítida fora dela
- ✅ Dashboard local (stdlib, zero instalação) com fila, notas e bloqueios
- ✅ CLI para automação: `sentinela check pauta.json` retorna exit code para travar pipeline
- ✅ Testes automatizados + CI no GitHub Actions
- ✅ **Servidor MCP** (JSON-RPC/stdio, zero dependências): qualquer IA conecta e audita/vende pelos trilhos — ver `docs/MCP.md`
- ✅ **Motor de receita legal**: proposta só na tabela aprovada, funil só inbound, conta de afiliado — ver `docs/RECEITA.md`

## Uso rápido

```bash
python -m sentinela check examples/pauta-aprovada.json
python -m sentinela check examples/pauta-reprovada.json   # exit 2: bloqueada
python -m sentinela serve --port 8765                      # dashboard
python -m sentinela mcp                                    # servidor MCP (stdio)
python -m sentinela quote destaque --business "Loja X"     # proposta na tabela
python -m sentinela lead add "Loja X" --product vitrine    # lead inbound
python -m sentinela lead stats                             # conversão em R$
python -m sentinela affiliate 100 10                       # conta de afiliado
python -m sentinela card foto.jpg "QUERÊNCIA — manchete" card.jpg
```

## Filosofia

**Sem fonte, não publica. Sem onde/o quê/quando, não publica. Divergiu entre canais, não publica.**

Audiência sem confiança é vaidade. Confiança é o ativo que vende vaga, publicidade e palestra.

## Roadmap

- [ ] Coletor de fontes oficiais (prefeituras, PM, Câmara/SAPL, INMET)
- [ ] Conferência de nome/foto de vereador na fonte oficial
- [ ] Fila de comentários com dúvida repetida → correção automática sugerida
- [x] Painel de conversão: funil inbound + `funnel_stats` (clique → contato → fechamento)
- [x] Servidor MCP para qualquer agente auditar antes de publicar
- [ ] Exportação Blogger/Instagram/Facebook a partir do dossiê aprovado

MIT © Romário Delphin
