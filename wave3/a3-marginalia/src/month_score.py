#!/usr/bin/env python3
# A3 marginalia: score the zodiac month readings against candidate languages.
# Forms are the voynich.nu readings (abbreviations expanded without final -e).
import csv, unicodedata

forms = [
    ("f70v2", 3, "mars"), ("f70v1", 4, "aberil"), ("f71r", 4, "aberil"),
    ("f71v", 5, "may"), ("f72r1", 5, "may"), ("f72r2", 6, "jong"),
    ("f72r3", 7, "iollet"), ("f72v3", 8, "augst"),
    ("f72v2", 9, "septembr"), ("f72v1", 10, "octembre"),
    ("f73r", 11, "novembr"), ("f73v", 12, "decebre"),
]
refs = {
 "French":  {3:"mars",4:"avril",5:"mai",6:"juin",7:"juillet",8:"aout",9:"septembre",10:"octobre",11:"novembre",12:"decembre"},
 "Occitan": {3:"marc",4:"abril",5:"mai",6:"junh",7:"julhet",8:"agost",9:"setembre",10:"octobre",11:"novembre",12:"decembre"},
 "Catalan": {3:"marc",4:"abril",5:"maig",6:"juny",7:"juliol",8:"agost",9:"setembre",10:"octubre",11:"novembre",12:"desembre"},
 "German":  {3:"marz",4:"april",5:"mai",6:"juni",7:"juli",8:"augst",9:"september",10:"oktober",11:"november",12:"dezember"},
 "Latin":   {3:"martius",4:"aprilis",5:"maius",6:"junius",7:"julius",8:"augustus",9:"september",10:"october",11:"november",12:"december"},
}
def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.replace("y","i")
def lev(a,b):
    m=[[0]*(len(b)+1) for _ in range(len(a)+1)]
    for i in range(len(a)+1): m[i][0]=i
    for j in range(len(b)+1): m[0][j]=j
    for i in range(1,len(a)+1):
        for j in range(1,len(b)+1):
            m[i][j]=min(m[i-1][j]+1,m[i][j-1]+1,m[i-1][j-1]+(a[i-1]!=b[j-1]))
    return m[len(a)][len(b)]

rows=[]
for lang,ref in refs.items():
    ds=[lev(norm(o),norm(ref[m])) for _,m,o in forms]
    diag=[lev(norm(o),norm(ref[m])) for _,m,o in forms if m in (4,6,7,8)]
    rows.append((lang, round(sum(ds)/len(ds),2), round(sum(diag)/len(diag),2), sum(1 for d in ds if d<=1), sum(1 for d in diag if d<=1)))
with open("data/month-score.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["language","mean_edit_distance_all12","mean_edit_distance_diagnostic4","forms_with_dist_le1_all","forms_with_dist_le1_diagnostic"])
    w.writerows(rows)
for r in rows: print(r)
