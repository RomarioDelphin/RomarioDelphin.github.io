import argparse, json, sys
from .core import audit
from .ledger import Ledger
def main(argv=None):
    p=argparse.ArgumentParser(prog="sentinela",description="Sentinela da Redação")
    sub=p.add_subparsers(dest="cmd",required=True)
    c=sub.add_parser("check"); c.add_argument("file"); c.add_argument("--db",default="sentinela.db"); c.add_argument("--no-save",action="store_true")
    s=sub.add_parser("serve"); s.add_argument("--port",type=int,default=8765); s.add_argument("--db",default="sentinela.db")
    k=sub.add_parser("card"); k.add_argument("photo"); k.add_argument("headline"); k.add_argument("out")
    a=p.parse_args(argv)
    if a.cmd=="check":
        pauta=json.load(open(a.file,encoding="utf-8")); led=Ledger(a.db)
        report=audit(pauta,led.history())
        if not a.no_save: led.add(pauta,report)
        print(json.dumps(report.to_dict(),ensure_ascii=False,indent=2))
        return 0 if report.approved else 2
    if a.cmd=="card":
        from .card import make_card; print(make_card(a.photo,a.headline,a.out)); return 0
    if a.cmd=="serve":
        from .dashboard import serve; serve(a.port,a.db); return 0
if __name__=="__main__": raise SystemExit(main())
