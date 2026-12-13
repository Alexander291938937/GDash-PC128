from pathlib import Path
from editor import readgame,unpack,repack
import csv
rows=list(csv.DictReader(open('catalogo.csv',encoding='utf-8-sig'),delimiter=';'))
games={r['sorgente'] for r in rows if r['file']}
print(len(games),'sets with tapes;',len({r['sorgente'] for r in rows if r['note']} & games),'partial')
n=k=0
for row in rows:
    if not row['file']:continue
    p=Path(row['file'])
    header,records=readgame(p)
    assert len(records)==int(row['grotte'])
    for r in records:
        m=unpack(r)
        assert len(m)==880 and m.count(5)==1
        assert r==repack(r,m,list(r[:8]),r[8:24].decode())
        n+=1
    k+=1
print(k,'K7 and',n,'cave records verified')
