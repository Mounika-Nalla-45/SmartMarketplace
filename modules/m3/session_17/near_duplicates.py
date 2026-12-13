"""Session 17: MinHash/LSH and SimHash candidate generation with exact verification."""
from __future__ import annotations
import hashlib, re

def shingles(text: str, k: int=3):
    tokens=re.findall(r"[a-z0-9]+",text.lower())
    if not tokens:return set()
    if len(tokens)<k:return {" ".join(tokens)}
    return {" ".join(tokens[i:i+k]) for i in range(len(tokens)-k+1)}

def jaccard(a,b): return len(a&b)/len(a|b) if a|b else 1.0

def _stable_hash(value, seed):
    return int.from_bytes(hashlib.blake2b(f"{seed}|{value}".encode(),digest_size=8).digest(),"big")

class MinHashLSH:
    def __init__(self, num_perm=64, bands=16):
        if num_perm<=0 or bands<=0 or num_perm%bands: raise ValueError("num_perm must be divisible by bands")
        self.num_perm,self.bands=num_perm,bands; self.rows=num_perm//bands
    def signature(self, tokens):
        if not tokens:return [2**64-1]*self.num_perm
        return [min(_stable_hash(t,s) for t in tokens) for s in range(self.num_perm)]
    def candidates(self, documents, k=3):
        sigs=[self.signature(shingles(d,k)) for d in documents]; buckets={}; pairs=set()
        for i,sig in enumerate(sigs):
            for band in range(self.bands):
                chunk=tuple(sig[band*self.rows:(band+1)*self.rows]); key=(band,chunk)
                for j in buckets.get(key,[]): pairs.add((j,i))
                buckets.setdefault(key,[]).append(i)
        return sorted(pairs)

def simhash(text: str, bits=64, k=3):
    tokens=shingles(text,k)
    if not tokens:return 0
    weights=[0]*bits
    for token in tokens:
        h=_stable_hash(token,0)
        for i in range(bits): weights[i]+=1 if (h>>i)&1 else -1
    out=0
    for i,w in enumerate(weights):
        if w>=0:out|=1<<i
    return out

def hamming_distance(a,b): return (a^b).bit_count()

def simhash_candidates(documents,max_distance=8):
    hashes=[simhash(d) for d in documents]
    return [(i,j,hamming_distance(hashes[i],hashes[j])) for i in range(len(hashes)) for j in range(i+1,len(hashes)) if hamming_distance(hashes[i],hashes[j])<=max_distance]

def evaluate_duplicate_methods(documents, labels, threshold=.5):
    token_sets=[shingles(d) for d in documents]; truth={(i,j) for i in range(len(documents)) for j in range(i+1,len(documents)) if labels[i]==labels[j] and labels[i] is not None}
    lsh=set(MinHashLSH().candidates(documents)); verified={p for p in lsh if jaccard(token_sets[p[0]],token_sets[p[1]])>=threshold}
    def metrics(found):
        tp=len(found&truth); return {"true_pairs":len(truth),"candidate_pairs":len(found),"true_positives":tp,
          "precision":tp/max(1,len(found)),"recall":tp/max(1,len(truth))}
    return {"lsh_candidates":metrics(lsh),"verified_candidates":metrics(verified),
            "exact_pairs":sorted(truth),"candidate_pairs":sorted(lsh)}
