import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"services"))
from skill_matcher import coverage,match_skills
SKILLS=["python","c++","c#","node.js","sql"]
class T(unittest.TestCase):
    def test_symbol(self):
        self.assertEqual(match_skills("C++ and C#, Node.js, SQL.",SKILLS),["c#","c++","node.js","sql"])
    def test_no_partial(self): self.assertEqual(match_skills("pythonic sqlserver",SKILLS),[])
    def test_order(self):
        self.assertEqual(match_skills("sql python c++",SKILLS),match_skills("sql python c++",list(reversed(SKILLS))))
    def test_coverage(self):
        self.assertAlmostEqual(coverage("python sql",SKILLS),0.4); self.assertEqual(coverage("x",[]),0.0)
if __name__=="__main__": unittest.main()
