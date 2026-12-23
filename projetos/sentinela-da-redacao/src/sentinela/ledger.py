"""Ledger SQLite: memória permanente da redação."""
import json, sqlite3, datetime
class Ledger:
    def __init__(self,path="sentinela.db"):
        self.db=sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS pautas(id INTEGER PRIMARY KEY, created TEXT, title TEXT, city TEXT, score REAL, approved INTEGER, payload TEXT)")
    def add(self,pauta,report):
        self.db.execute("INSERT INTO pautas(created,title,city,score,approved,payload) VALUES(?,?,?,?,?,?)",
          (datetime.datetime.now().isoformat(timespec="seconds"),pauta.get("title",""),pauta.get("city",""),report.score,int(report.approved),json.dumps(pauta,ensure_ascii=False)))
        self.db.commit()
    def history(self):
        return [json.loads(r[0]) for r in self.db.execute("SELECT payload FROM pautas ORDER BY id DESC LIMIT 500")]
    def rows(self):
        return list(self.db.execute("SELECT created,title,city,score,approved FROM pautas ORDER BY id DESC LIMIT 100"))
