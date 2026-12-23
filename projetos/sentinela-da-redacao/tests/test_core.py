import sys,unittest
sys.path.insert(0,"src")
from sentinela.core import audit,similarity
OK={"title":"Querência: obra entregue em 22/12","city":"Querência","when":"2026-12-22","body":"Querência — obra entregue.","caption":"QUERÊNCIA — obra entregue em 22/12.","sources":["https://fonte"],"photo_credit":"Foto: PM","meta_description":"Querência: obra entregue.","channels":{"instagram":"Querência: obra entregue"}}
class T(unittest.TestCase):
    def test_approved(self): self.assertTrue(audit(OK).approved)
    def test_no_source_blocks(self):
        p=dict(OK,sources=[]); self.assertFalse(audit(p).approved)
    def test_channel_divergence(self):
        p=dict(OK,channels={"instagram":"Canarana: 9 mortos"}); r=audit(p)
        self.assertFalse(r.approved)
    def test_internal_leak(self):
        p=dict(OK,caption="Beleza Romário"); self.assertFalse(audit(p).approved)
    def test_duplicate(self):
        self.assertFalse(audit(OK,[OK]).approved)
    def test_similarity(self): self.assertGreater(similarity("obra entregue querencia","obra entregue querencia"),0.9)
if __name__=="__main__": unittest.main()
