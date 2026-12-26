
"""Group outfits by occasion."""
from dataclasses import dataclass
@dataclass
class Outfit: name:str; occasion:str; pieces:int
def group_by_occasion(outfits):
    groups={}
    for o in outfits: groups.setdefault(o.occasion,[]).append(o)
    return {k: sorted(v, key=lambda o:o.name) for k,v in sorted(groups.items())}
def occasions(outfits): return sorted({o.occasion for o in outfits})
