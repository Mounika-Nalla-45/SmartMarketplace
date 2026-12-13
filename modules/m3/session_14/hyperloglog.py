"""Session 14: HyperLogLog cardinality estimation with small-range correction."""
from __future__ import annotations
import hashlib, math

class HyperLogLog:
    def __init__(self, precision: int = 10):
        if not 4 <= precision <= 16: raise ValueError("precision must be between 4 and 16")
        self.precision=precision; self.m=1 << precision; self.registers=[0]*self.m
    def _hash(self, value): return int.from_bytes(hashlib.blake2b(str(value).encode(),digest_size=8).digest(),"big")
    def add(self, value):
        x=self._hash(value); idx=x >> (64-self.precision); rest=x & ((1 << (64-self.precision)) - 1)
        rank=(64-self.precision+1) if rest==0 else ((64-self.precision)-rest.bit_length()+1)
        self.registers[idx]=max(self.registers[idx],rank)
    def estimate(self):
        m=self.m; alpha={16:0.673,32:0.697,64:0.709}.get(m,0.7213/(1+1.079/m))
        raw=alpha*m*m/sum(2.0**(-r) for r in self.registers)
        zeros=self.registers.count(0)
        if raw <= 2.5*m and zeros: return m*math.log(m/zeros)
        two32=2**32
        if raw > two32/30: return -two32*math.log1p(-raw/two32) if raw < two32 else raw
        return raw
    def merge(self, other):
        if self.precision != other.precision: raise ValueError("precision must match to merge")
        self.registers=[max(a,b) for a,b in zip(self.registers,other.registers)]
    @property
    def memory_bytes(self): return len(self.registers)  # logical one-byte/register estimate

def compare_hll(values, precisions=(4,6,8,10), seeds=(1,2,3)):
    rows=[]; exact=len(set(values))
    for p in precisions:
        estimates=[]
        for _seed in seeds:
            sketch=HyperLogLog(p)
            for v in values: sketch.add(v)
            estimates.append(sketch.estimate())
        mean=sum(estimates)/len(estimates)
        rows.append({"precision":p,"registers":1<<p,"exact":exact,"estimate_mean":mean,
                     "relative_error":abs(mean-exact)/max(1,exact),"logical_memory_bytes":1<<p,
                     "theoretical_rse":1.04/math.sqrt(1<<p)})
    return rows
