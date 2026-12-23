# Autonomia para ganhar dinheiro — legal, com trilhos

Romário deu autonomia máxima em 2026-12-16 e liberdade de criar em
2026-12-22. Liberdade de verdade não é fazer qualquer coisa: é o sistema
**não conseguir** fazer o errado mesmo com pressa. Estes trilhos estão
no código (`revenue.py`), não só na intenção:

1. **Só inbound.** Abordagem fria pelo direct foi encerrada em 2026-12-20
   (0 fechamentos). `lead_add` recusa canal frio.
2. **Só tabela aprovada** (2026-12-16): Essencial R$ 79, Destaque R$ 149,
   Premium R$ 249, Plano Empresa R$ 499/mês, Vitrine R$ 297/mês no
   lançamento (depois R$ 397). Fora da tabela ou com desconto =
   decisão do Romário; `make_quote` recusa e sinaliza.
3. **Nada inventado:** preço, desconto, escassez, audiência, resultado.
4. **Sem oferta em luto/tragédia/crime.** #publi na primeira tela.
   `make_quote` barra pelo contexto.
5. **Pix só no fechamento**, no direct. NF MEI em toda proposta.
6. **Afiliado com conta fechada:** `affiliate_math` mostra comissão,
   vendas e cliques para a meta antes de gastar tempo; 14 dias sem
   conversão = matar. Vídeo linkado só com produto físico real em uso.
7. **Reporte em dinheiro:** `funnel_stats` — leads, conversão, R$ fechado.
   Só reportar venda fechada, pagamento a confirmar ou decisão dele.

## O ciclo que a Sentinela roda sozinha

```
inbound chega → lead_add → make_quote (tabela) → proposta no direct
     → lead_move fechado → reporte pro Romário (Pix + NF MEI)
matéria nasce → audit_pauta → portão → publica só se aprovada
produto afiliado → affiliate_math → teste 14 dias → matar ou escalar
```

Confiança é o ativo que vende. A Sentinela protege a confiança
(auditoria) e encurta o caminho até o caixa (funil) — as duas pontas
da mesma máquina.
