"""Session 16: compact centroid quantile digest; empirical, not a strict-bound sketch."""
from __future__ import annotations
import bisect, math

class TDigest:
    def __init__(self, compression: int=100):
        if compression < 10: raise ValueError("compression must be >= 10")
        self.compression=int(compression); self.centroids=[]; self.count=0
    def update(self, value: float):
        x=float(value)
        if not math.isfinite(x): raise ValueError("values must be finite")
        means=[c[0] for c in self.centroids]; i=bisect.bisect_left(means,x)
        candidates=[j for j in (i-1,i) if 0<=j<len(self.centroids)]
        if candidates:
            j=min(candidates,key=lambda k:abs(self.centroids[k][0]-x))
            mean,weight=self.centroids[j]
            if weight < max(1, self.count/self.compression):
                self.centroids[j]=((mean*weight+x)/(weight+1),weight+1)
            else: self.centroids.insert(i,(x,1))
        else: self.centroids.insert(i,(x,1))
        self.count+=1
        if len(self.centroids)>self.compression*8: self.compress()
    def compress(self):
        if len(self.centroids)<=self.compression: return
        ordered=sorted(self.centroids); out=[]; cumulative=0
        for mean,weight in ordered:
            if out:
                q=(cumulative + out[-1][1] / 2) / max(1,self.count)
                # t-digest scale intuition: smaller allowable clusters near distribution tails.
                max_weight=max(1.0,4*self.count*q*(1-q)/self.compression)
                previous_mean,previous_weight=out[-1]
                if previous_weight + weight <= max_weight:
                    combined=previous_weight+weight
                    out[-1]=((previous_mean*previous_weight+mean*weight)/combined,combined)
                    cumulative += weight
                    continue
            out.append((mean,weight)); cumulative += weight
        self.centroids=out
    def quantile(self,q:float):
        if not 0<=q<=1: raise ValueError("q must be in [0,1]")
        if not self.count: return None
        self.compress(); rank=q*(self.count-1); cumulative=0
        for mean,weight in self.centroids:
            if cumulative+weight>rank: return mean
            cumulative+=weight
        return self.centroids[-1][0]
    @property
    def memory_centroids(self): return len(self.centroids)

def exact_quantile(values,q):
    if not values:return None
    data=sorted(float(x) for x in values); pos=(len(data)-1)*q; lo=math.floor(pos); hi=math.ceil(pos)
    return data[lo]+(data[hi]-data[lo])*(pos-lo)

def compare_tdigest(values, compressions=(20,50,100)):
    rows=[]
    for c in compressions:
        d=TDigest(c)
        for v in values:d.update(v)
        for q in (.5,.95,.99):
            exact=exact_quantile(values,q); estimate=d.quantile(q)
            rows.append({"compression":c,"quantile":f"p{int(q*100)}","exact":exact,"estimate":estimate,
                         "absolute_value_error":abs(estimate-exact) if exact is not None else 0,
                         "centroids":d.memory_centroids,"input_values":len(values)})
    return rows
