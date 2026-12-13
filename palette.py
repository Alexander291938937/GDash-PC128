# GDash C64 colour names to MO6 BGR 12-bit palette (GB packing by register).
import re
colors={'black':0,'white':0xfff,'red':0x002,'cyan':0xaa3,'purple':0x413,
        'green':0x041,'blue':0x400,'yellow':0x2ad,'orange':0x014,'brown':0x013,
        'lightred':0x228,'gray1':0x111,'gray2':0x333,'lightgreen':0x284,
        'lightblue':0xa33,'gray3':0x555}
def attributes(raw,mode):
    if mode=='BDCFF':
        for c in raw.decode('utf8').split('[cave]')[1:]:
            m=re.search(r'^Colors=(.*)',c,re.M)
            yield (m.group(1).lower().split()[2:4] if m else [])
    elif mode=='GDashPLC':
        for pos in range(12,len(raw)-511,512):
            yield [list(colors)[raw[pos+i]&15] for i in [479,481]]
def pal(names):
    a,b=(names if len(names)==2 else ['orange','gray1'])
    return b''.join(v.to_bytes(2,'little') for v in (colors.get(a,0x014),colors.get(b,0x111)))
