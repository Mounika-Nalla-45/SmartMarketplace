"""Session 15: Count-Min Sketch for nonnegative frequency streams."""
from __future__ import annotations
import hashlib, math

class CountMinSketch:
    def __init__(self, epsilon: float=0.01, delta: float=0.01):
        if not 0 < epsilon < 1 or not 0 < delta < 1: raise ValueError("epsilon and delta must be in (0,1)")
        self.epsilon,self.delta=epsilon,delta
        self.width=math.ceil(math.e/epsilon); self.depth=math.ceil(math.log(1/delta))
        self.table=[[0]*self.width for _ in range(self.depth)]; self.total=0
    def _index(self, item, row):
        b=f"{row}|{item}".encode(); return int.from_bytes(hashlib.blake2b(b,digest_size=8).digest(),"big")%self.width
    def update(self,item,count=1):
        if count < 0: raise ValueError("Count-Min Sketch requires nonnegative updates")
        for r in range(self.depth): self.table[r][self._index(item,r)] += count
        self.total += count
    def estimate(self,item): return min(self.table[r][self._index(item,r)] for r in range(self.depth))
    @property
    def memory_counters(self): return self.width*self.depth

def compare_cms(stream, queries, epsilon=.05, delta=.01):
    sketch=CountMinSketch(epsilon,delta); exact={}
    for item in stream: sketch.update(item); exact[item]=exact.get(item,0)+1
    return {"width":sketch.width,"depth":sketch.depth,"memory_counters":sketch.memory_counters,
            "rows":[{"query":q,"exact":exact.get(q,0),"estimate":sketch.estimate(q),
                     "overestimate":sketch.estimate(q)-exact.get(q,0)} for q in queries],"sketch":sketch}
