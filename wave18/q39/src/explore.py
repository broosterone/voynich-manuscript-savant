import q39lib as L

D = "../data/"
for name, path in [("ZL", D+"ZL3b-n.txt"), ("IT", D+"IT2a-n.txt")]:
    strict = L.ivtff_tokens(path, L.EVA_ALPHABET, drop_flags=True)
    loose = L.ivtff_tokens(path, L.EVA_ALPHABET, drop_flags=False)
    print(name, "strict:", len(strict), "loose(no flag filter):", len(loose))
    for t in ["cth", "ckh", "cph", "cfh", "ch", "sh", "iii", "ii", "eee", "ee"]:
        pass
    unit = [L.merge_units(t) for t in strict]
    print(name, "unit merged token count (same):", len(unit))
GC = L.ivtff_tokens(D+"GC2a-n.txt", L.GC_ALPHABET, drop_flags=True, lowercase=False)
GCl = L.ivtff_tokens(D+"GC2a-n.txt", L.GC_ALPHABET, drop_flags=False, lowercase=False)
print("GC strict:", len(GC), "loose:", len(GCl))
RK = L.reddy_tokens(D+"voy.b.paged.wds")
RKc = L.reddy_tokens(D+"voy.b.paged.wds", drop_uncertain=True)
print("RK raw:", len(RK), "clear:", len(RKc))
