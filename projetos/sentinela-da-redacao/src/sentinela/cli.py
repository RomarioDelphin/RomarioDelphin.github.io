import argparse, json, sys
from .core import audit
from .ledger import Ledger
from .revenue import Funnel, quote, affiliate_math, PRICE_TABLE
def _print(obj): print(json.dumps(obj,ensure_ascii=False,indent=2))
def main(argv=None):
    p=argparse.ArgumentParser(prog="sentinela",description="Sentinela da Redação")
    sub=p.add_subparsers(dest="cmd",required=True)
    c=sub.add_parser("check",help="audita pauta JSON (exit 2 = bloqueada)")
    c.add_argument("file"); c.add_argument("--db",default="sentinela.db"); c.add_argument("--no-save",action="store_true")
    s=sub.add_parser("serve",help="dashboard local"); s.add_argument("--port",type=int,default=8765); s.add_argument("--db",default="sentinela.db")
    k=sub.add_parser("card",help="card 2160x2700, desfoque 60% só no texto")
    k.add_argument("photo"); k.add_argument("headline"); k.add_argument("out")
    m=sub.add_parser("mcp",help="servidor MCP (JSON-RPC/stdio) p/ qualquer cliente de IA")
    m.add_argument("--db",default="sentinela.db")
    q=sub.add_parser("quote",help="proposta comercial dentro da tabela aprovada")
    q.add_argument("product",choices=list(PRICE_TABLE)); q.add_argument("--business",default=""); q.add_argument("--context",default="")
    l=sub.add_parser("lead",help="funil inbound (abordagem fria recusada)")
    l.add_argument("action",choices=["add","move","stats"]); l.add_argument("args",nargs="*")
    l.add_argument("--db",default="sentinela.db"); l.add_argument("--channel",default="direct"); l.add_argument("--product",default="")
    a2=sub.add_parser("affiliate",help="conta fechada de afiliado")
    a2.add_argument("price",type=float); a2.add_argument("commission_pct",type=float)
    a2.add_argument("--target",type=float,default=100); a2.add_argument("--conversion",type=float,default=2)
    au=sub.add_parser("auto",help="auto-programação: monta a fila zero-caixa e rejeita o que quebra as regras")
    au.add_argument("--seed",default="examples/oportunidades.json")
    au.add_argument("--out",default="plano-auto.md"); au.add_argument("--state",default="plano-auto.json")
    fa=sub.add_parser("familia",help="conselho da família de agentes (votos + portão + diário)")
    fa.add_argument("--pauta",default=""); fa.add_argument("--seed",default="examples/oportunidades.json")
    fa.add_argument("--out",default="familia.md")
    a=p.parse_args(argv)
    if a.cmd=="check":
        pauta=json.load(open(a.file,encoding="utf-8")); led=Ledger(a.db)
        report=audit(pauta,led.history())
        if not a.no_save: led.add(pauta,report)
        _print(report.to_dict()); return 0 if report.approved else 2
    if a.cmd=="card":
        from .card import make_card; print(make_card(a.photo,a.headline,a.out)); return 0
    if a.cmd=="serve":
        from .dashboard import serve; serve(a.port,a.db); return 0
    if a.cmd=="mcp":
        from .mcp_server import SentinelaMCP; return SentinelaMCP(a.db).serve_stdio()
    if a.cmd=="quote":
        r=quote(a.product,a.business,a.context); _print(r); return 0 if r["ok"] else 2
    if a.cmd=="affiliate":
        r=affiliate_math(a.price,a.commission_pct,a.target,a.conversion); _print(r); return 0 if r["ok"] else 2
    if a.cmd=="auto":
        from .autopilot import run; plan=run(a.seed,a.out,a.state)
        _print({"ok":True,"tasks":len(plan["tasks"]),"rejected":len(plan["rejected"]),
                "first":plan["tasks"][0]["title"] if plan["tasks"] else None,
                "out":a.out,"state":a.state}); return 0
    if a.cmd=="familia":
        from .family import run as family_run
        r=family_run(a.pauta or None, a.seed or None, a.out)
        _print({"ok":True,"gate":r["gate"],"family_size":r["family_size"],
                "votes":r["votes"],"actions":r["actions"],"out":a.out})
        return 0 if r["gate"]=="LIBERADO" else 2
    if a.cmd=="lead":
        f=Funnel(a.db)
        if a.action=="add": r=f.add(a.args[0],a.channel,a.product)
        elif a.action=="move": r=f.move(int(a.args[0]),a.args[1])
        else: r=f.stats()
        _print(r); return 0 if r.get("ok",True) else 2
if __name__=="__main__": raise SystemExit(main())
