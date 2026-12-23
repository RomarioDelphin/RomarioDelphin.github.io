"""Dashboard local stdlib."""
from http.server import BaseHTTPRequestHandler,HTTPServer
from .ledger import Ledger
import html
def serve(port=8765,db="sentinela.db"):
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            rows=Ledger(db).rows()
            trs="".join(f"<tr><td>{html.escape(str(r[0]))}</td><td>{html.escape(r[1])}</td><td>{html.escape(r[2])}</td><td>{r[3]}</td><td>{'✅ aprovada' if r[4] else '⛔ bloqueada'}</td></tr>" for r in rows)
            body=f"<!doctype html><meta charset=utf-8><title>Sentinela da Redação</title><style>body{{font-family:system-ui;background:#07130c;color:#eafff1;padding:32px}}table{{width:100%;border-collapse:collapse}}td,th{{padding:10px;border-bottom:1px solid #245}}h1{{color:#ffd23f}}</style><h1>🛡️ Sentinela da Redação</h1><p>Sem fonte, não publica. Divergiu, não publica.</p><table><tr><th>Quando</th><th>Pauta</th><th>Cidade</th><th>Nota</th><th>Portão</th></tr>{trs}</table>".encode()
            self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8"); self.end_headers(); self.wfile.write(body)
        def log_message(self,*a): pass
    print(f"http://127.0.0.1:{port}"); HTTPServer(("127.0.0.1",port),H).serve_forever()
