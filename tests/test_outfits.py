
import unittest,sys; sys.path.insert(0,"tools")
from outfits import Outfit, group_by_occasion, occasions
O=[Outfit("navy suit","work",3),Outfit("blazer","work",2),Outfit("kurta","family",2)]
class T(unittest.TestCase):
 def test_groups(self):
  g=group_by_occasion(O); self.assertEqual([o.name for o in g["work"]],["blazer","navy suit"]); self.assertEqual(occasions(O),["family","work"])
if __name__=="__main__": unittest.main()
