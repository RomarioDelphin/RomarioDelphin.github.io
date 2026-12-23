"""Núcleo do auditor: checklist executável da frente de jornalismo."""
from __future__ import annotations
import math, re, unicodedata
from collections import Counter
from dataclasses import dataclass, field, asdict

CIDADES=["Querência","Canarana","Confresa","Vila Rica","Porto Alegre do Norte","São José do Xingu","Santa Cruz do Xingu","Bom Jesus do Araguaia","Luciara","Novo Santo Antônio","São Félix do Araguaia","Ribeirão Cascalheira","Água Boa","Gaúcha do Norte","Paranatinga","Nova Xavantina","Campinápolis","Barra do Garças","Aragarças"]
INTERNAL=["beleza romário","legenda pra colar","texto interno","TODO","Lorem ipsum","rascunho interno"]
RISKY=[(r"\b(ladrão|assassino|bandido|criminoso)\b","acusação como fato: use suspeito/segundo a PM"),
       (r"\bmenor de idade\b.*\b(nome|foto)\b","possível identificação de menor")]
STOP=set("a o e de da do das dos em no na nos nas um uma para com por que foi foram ser são ao aos à às se como mais".split())

def norm(s): return unicodedata.normalize("NFKD",s or "").encode("ascii","ignore").decode().lower()
def numbers(s): return set(re.findall(r"\d+(?:[.,]\d+)?",s or ""))
def cities(s): return {c for c in CIDADES if norm(c) in norm(s)}
def tokens(s): return [t for t in re.findall(r"[a-z0-9]+",norm(s)) if t not in STOP and len(t)>2]

def similarity(a,b):
    """Cosseno TF-IDF simples entre dois textos."""
    docs=[Counter(tokens(a)),Counter(tokens(b))]
    vocab=set(docs[0])|set(docs[1])
    if not vocab: return 0.0
    vecs=[]
    for d in docs:
        v=[]
        for w in vocab:
            df=sum(w in x for x in docs)
            v.append(d.get(w,0)*(math.log(3/(1+df))+1))
        vecs.append(v)
    dot=sum(x*y for x,y in zip(*vecs)); mag=math.prod(math.sqrt(sum(x*x for x in v)) or 1 for v in vecs)
    return round(dot/mag,4)

@dataclass
class Issue:
    level:str; role:str; message:str
@dataclass
class Report:
    score:float; approved:bool; issues:list=field(default_factory=list)
    def to_dict(self): return {"score":self.score,"approved":self.approved,"issues":[asdict(i) for i in self.issues]}

def audit(pauta:dict, history:list[dict]|None=None)->Report:
    issues=[]; score=10.0
    def fail(role,msg,pts=2.0):
        nonlocal score; score-=pts; issues.append(Issue("bloqueio",role,msg))
    def warn(role,msg,pts=0.5):
        nonlocal score; score-=pts; issues.append(Issue("alerta",role,msg))
    title=pauta.get("title",""); body=pauta.get("body",""); caption=pauta.get("caption","")
    city=pauta.get("city",""); when=pauta.get("when",""); sources=pauta.get("sources") or []
    # Editor
    if not sources: fail("editor","sem fonte: sem fonte, não publica")
    if not city: fail("editor","cidade do fato ausente (onde?)")
    if not when: fail("editor","data/hora do fato ausente (quando?)")
    if city and norm(city) not in norm(title): fail("redator","cidade do fato não está na manchete")
    if not pauta.get("photo_credit"): warn("editor","foto sem crédito")
    if not pauta.get("meta_description"): warn("redator","sem meta description própria",0.5)
    elif len(pauta["meta_description"])>160: warn("redator","meta description longa demais",0.3)
    # Redator / clareza
    first=(caption or body).strip().split("\n")[0]
    if city and norm(city) not in norm(first): warn("redator","primeira linha da legenda não diz onde")
    if len(title)>110: warn("redator","manchete longa demais para capa",0.3)
    # Jurídico
    text=" ".join([title,body,caption])
    for pat,msg in RISKY:
        if re.search(pat,text,re.I): fail("jurídico",msg,1.5)
    for term in INTERNAL:
        if norm(term) in norm(text): fail("auditor",f"texto interno vazado: {term!r}")
    # Questionador: divergência entre canais
    channels=pauta.get("channels") or {}
    base_numbers=numbers(title+" "+body)
    for name,txt in channels.items():
        extra=numbers(txt)-base_numbers
        if extra: fail("questionador",f"{name} traz número que não está na matéria: {sorted(extra)}",1.5)
        cc=cities(txt)
        if city and cc and city not in cc: fail("questionador",f"{name} nomeia outra cidade: {sorted(cc)}",1.5)
    # Duplicidade
    for old in history or []:
        sim=similarity(title+" "+body, old.get("title","")+" "+old.get("body",""))
        if sim>=0.82: fail("questionador",f"duplicada de pauta anterior (similaridade {sim})",2.0)
    score=max(0.0,round(score,1))
    approved=not any(i.level=="bloqueio" for i in issues) and score>=7.0
    return Report(score,approved,issues)
