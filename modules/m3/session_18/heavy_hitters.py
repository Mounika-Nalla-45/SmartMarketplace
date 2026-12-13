"""Session 18: deterministic bounded-memory frequent-item summaries."""
from __future__ import annotations
from collections import Counter

class MisraGries:
    def __init__(self,k:int):
        if k<2:raise ValueError("k must be at least 2")
        self.k=k; self.counters={}; self.n=0
    def update(self,item):
        self.n+=1
        if item in self.counters:self.counters[item]+=1
        elif len(self.counters)<self.k-1:self.counters[item]=1
        else:
            for key in list(self.counters):
                self.counters[key]-=1
                if self.counters[key]==0:del self.counters[key]
    def candidates(self):return dict(self.counters)
    def verified(self,stream):
        exact=Counter(stream); return {x:exact[x] for x in self.counters}
    @property
    def error_bound(self):return self.n//self.k

class SpaceSaving:
    def __init__(self,k:int):
        if k<1:raise ValueError("k must be positive")
        self.k=k; self.counters={}; self.n=0
    def update(self,item):
        self.n+=1
        if item in self.counters:
            self.counters[item][0]+=1
        elif len(self.counters)<self.k:
            self.counters[item]=[1,0]
        else:
            victim=min(self.counters,key=lambda x:(self.counters[x][0],str(x)))
            old,_err=self.counters.pop(victim); self.counters[item]=[old+1,old]
    def candidates(self):return {x:v[0] for x,v in self.counters.items()}
    def error_bounds(self):return {x:(v[0]-v[1],v[0]) for x,v in self.counters.items()}

def exact_top_k(stream,k):return Counter(stream).most_common(k)

def compare_heavy_hitters(stream,k=5):
    mg=MisraGries(k); ss=SpaceSaving(k)
    for item in stream:mg.update(item);ss.update(item)
    exact=Counter(stream); top=exact.most_common(k)
    mg_verified=mg.verified(stream)
    return {"exact_top_k":[{"item":x,"count":c} for x,c in top],
      "misra_gries_candidates":[{"item":x,"candidate_count":c,"exact_count":mg_verified[x]} for x,c in mg.counters.items()],
      "space_saving_candidates":[{"item":x,"estimate":v[0],"lower_bound":v[0]-v[1],"upper_bound":v[0]} for x,v in ss.counters.items()],
      "misra_gries_decrement_bound":mg.error_bound,"stream_length":len(stream),"k":k}
