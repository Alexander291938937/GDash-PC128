"""GDash cave readers. See COPYING and gdash-master/src/cave and src/fileops."""
import re
from struct import pack
names="SPACE DIRT STEELWALL BOULDER DIAMOND INBOX OUTBOX OPEN WALL MAGICWALL AMOEBA SLIME HEXPANDINGWALL VOODOO INVISIBLE VOID FIREFLYu FIREFLYr FIREFLYd FIREFLYl BUTTERFLYu BUTTERFLYr BUTTERFLYd BUTTERFLYl".split()
ids={x:i for i,x in enumerate(names)}
ids.update(HIDDENOUTBOX=14,DUMMY=13,VEXPANDINGWALL=15,EXPANDINGWALL=24,STEELWALLDESTRUCTABLE=8,BOULDERf=67,DIAMONDBIRTH5=4,DIAMONDf=68)
plc=[3,4,9,8,2,12,13,1,19,22,10,11,14,6,5,0]
bd=[0,1,8,9,6,7,8,2]+[19,16,17,18]*2+[3,3,67,67,4,4,68,68]+[None]*8+[4]*5+[5]*4+[None,12,12,None,None,None,1]+[22,23,20,21]*2+[5,5,10,10,13,7,11,None]
dirs=[(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1)]
def generate(seed,fill):
    if seed<0: raise ValueError('random seed')
    a,b=divmod(seed,256)
    m=[2]*880
    for i in range(40,840):
        h=b>>1
        b+=(b&1)<<7
        b=(b&255)+(b>>8)+19
        a+=(b>>8)+((a&1)<<7)
        a=((a&255)+(a>>8)+h)&255
        b&=255
        if i%40 in (0,39): continue
        m[i]=1
        for v,p in fill:
            if a<p:m[i]=v
    return m
def draw(m,k,v,x,y,X=0,Y=0,inside=None,dx=1,dy=1):
    def put(i,j,z):m[(40*j+i)%880]=z
    if k=='Point':put(x,y,v)
    elif k=='Add':
        for i in range(880):
            if m[i]==v:put(i+x,y,inside)
    elif k=='Raster':
        for j in range(Y):
            for i in range(X):put(x+i*dx,y+j*dy,v)
    elif k=='Line':
        steep=abs(Y-y)>abs(X-x)
        if steep:x,y,X,Y=y,x,Y,X
        if x>X:x,y,X,Y=X,Y,x,y
        e=0
        for i in range(x,X+1):
            if steep:put(y,i,v)
            else:put(i,y,v)
            if i==x: delta=abs(Y-y);step=1 if y<Y else -1
            e+=delta
            if e*2>=X-x:y+=step;e-=X-x
    elif k in ('Rectangle','FillRect'):
        for j in range(min(y,Y),max(y,Y)+1):
            for i in range(min(x,X),max(x,X)+1):
                if i in (x,X) or j in (y,Y):put(i,j,v)
                elif k=='FillRect':put(i,j,v if inside is None else inside)
    else: raise ValueError(k)
def textset(raw,level):
    chars=dict(zip(" .wMXHWErRdDPxveaFsQoOqCbBc",[0,1,8,9,6,14,2,8,3,67,4,68,5,12,15,24,10,13,11,19,16,17,18,23,20,21,22]))
    for t in raw.decode("utf8").split("[mapcodes]")[1:]:
        for row in t.split("[/mapcodes]")[0].splitlines():
            if len(row)>2 and row[1]=="=":chars[row[0]]=ids.get(row[2:])
    for block in raw.decode('utf8').split('[cave]')[1:]:
        block=block.split('[/cave]')[0]
        data=block.split('[map]')[0].split('[objects]')[0]
        objs=block.partition('[objects]')[2]
        d=dict(l.split('=',1) for l in data.splitlines() if '=' in l)
        def n(k):return int(d[k].split()[level]) if k in d else {'RandSeed':level,'AmoebaTime':255,'MagicWallTime':255,'SlimePermeabilityC64':0}[k]
        w,h=map(int,d.get('Size','40 22').split()[:2])
        if w>40 or h>22:
            yield [],[],'';continue
        if '[map]' in block:
            rows=block.split('[map]')[1].split('[/map]')[0].splitlines()[1:]
            m=[2]*880
            for y,row in enumerate(rows[:h]):
                for x in range(w):m[y*40+x]=chars.get(row[x]) if x<len(row) else None
            yield m,[n('DiamondsRequired'),n('CaveTime'),*map(int,d.get('DiamondValue','10 15').split()),n('MagicWallTime'),n('AmoebaTime'),int(d.get('Intermission')=='true'),n('SlimePermeabilityC64')],d.get('Name','Cave')
            continue
        f=d.get('RandomFill','').split()
        m=generate(n('RandSeed'),[(ids[v],int(p)) for v,p in zip(f[::2],f[1::2])])
        for line in objs.split('[/objects]')[0].strip().splitlines():
            if not line.strip():continue
            k,t=line.split('=')
            a=t.split()
            nums=[int(i) for i in a if i.lstrip('-').isdigit()]
            vals=[ids[i] for i in a if not i.lstrip('-').isdigit()]
            draw(m,k,vals[0],*nums[:4],inside=vals[-1],dx=nums[4] if len(nums)>4 else 1,dy=nums[5] if len(nums)>5 else 1)
        yield m,[n('DiamondsRequired'),n('CaveTime'),*map(int,d['DiamondValue'].split()),n('MagicWallTime'),n('AmoebaTime'),int(d['Intermission']=='true'),n('SlimePermeabilityC64')],d['Name']
def fromplc(z):
    return [plc[v] for c in z for v in (c>>4,c&15)]
def binary(raw,level):
    fmt=raw[5:8]
    d=raw[12:]
    i=0
    while d:
        i+=1
        inter=int(i>16)
        if fmt in (b'1ST',b'CRL'):
            if fmt==b'1ST':
                size=1024
                r=d[:size]
            else:
                size=5 if d.startswith(bytes([0,196])+b'DLP') else 15
                r=bytearray()
                while len(r)<944:
                    if d[size]==191:
                        r.extend([d[size+1]]*d[size+2]);size+=3
                    else:r.append(d[size]);size+=1
            def dec(n):return 100*r[n]+10*r[n+1]+r[n+2]
            tab=bd[:24]+[None]*7+[4]*6+[5]*4+[None,12,12]+[None]*4+[21,22,23,20]*2+[2,11,None,None]+[3]*4+[None]*16+[5,5,None,None,None,None,13,10,10]
            tab[6:8]=[14,7]
            m=[tab[t] if t<len(tab) else None for t in r[:880]]
            info=[dec(883),dec(880),dec(889),dec(886),min(255,int.from_bytes(r[894:896],'big')),min(255,int.from_bytes(r[892:894],'big')),int(bool(r[905])),r[907]]
        elif fmt in (b'PLC',b'PCA'):
            m=fromplc(d[20:440]+d[:20])
            info=[d[444],d[442],d[446],d[448],d[454],d[452],int(bool(d[474])),d[450]]
            size=512
        elif fmt==b'DLB':
            if i>20:break
            sep=d[13];size=14;r=bytearray()
            while len(r)<400:
                c=d[size];size+=1
                if c!=sep:r.append(c);continue
                v=d[size];size+=1
                while d[size]==255:r.extend([v]*254);size+=1
                r.extend([v]*d[size]);size+=1
            m=[2]*40+fromplc(r)+[2]*40
            info=[d[2],d[1],d[3],d[4],d[7],d[6],int(i%5==0),d[5]]
        elif fmt in (b'BD1',b'B1A',b'BD2',b'B2A'):
            second=fmt in (b'BD2',b'B2A')
            if second:
                info=[d[8+level],d[3+level],d[1],d[2],d[0],d[0],inter,0]
                m=generate(d[13+level],[(bd[d[22+j]],d[18+j]) for j in range(4)])
                pos=26
            else:
                info=[d[9+level]%100,d[14+level],d[2],d[3],d[1],d[1],inter,0]
                m=generate(d[4+level],[(bd[d[24+j]],d[28+j]) for j in range(4)])
                pos=32
            while d[pos]!=255:
                a=d[pos:]
                if second:
                    k=a[0]
                    if k==7:info[7]=a[1];pos+=2;continue
                    if k==9:
                        m=[2]*40+fromplc(a[3:403])+[2]*40;pos+=403;continue
                    v=bd[a[1]]
                    x,y=a[3],a[2]
                    if k==5:
                        start=int.from_bytes(a[3:5],'little')-0x850
                        for j in range(a[2]*8):
                            if a[5+j//8]&(1<<(j%8)):m[(start+j)%880]=v
                        pos+=5+a[2];continue
                    if k==6:draw(m,'Add',v,x,0,inside=bd[y]);pos+=4;continue
                    if k==4:draw(m,'Raster',v,x,y,a[5],a[4],dx=a[7],dy=a[6]);pos+=8;continue
                    size=[6,6,7,4][k]
                    k=[1,3,2,0][k]
                    if k: w,h=a[5],a[4]
                    if k==1:direction=h//2
                else:
                    k,v=divmod(a[0],64);v=bd[v]
                    x,y=a[1],a[2]-2
                    size=[3,5,6,5][k]
                    if k:w,h=a[3:5]
                    if k==1:direction=h
                if k==0:draw(m,'Point',v,x,y)
                elif k==1:
                    dx,dy=dirs[direction]
                    draw(m,'Line',v,x,y,x+(w-1)*dx,y+(w-1)*dy)
                else:draw(m,'FillRect' if k==2 else 'Rectangle',v,x,y,x+w-1,y+h-1,bd[a[size-1]] if k==2 else None)
                pos+=size
            size=pos+(7 if fmt==b'B2A' else 5) if second else pos+1
        else: raise ValueError('format '+fmt.decode())
        if fmt in (b'PLC',b'PCA',b'DLB'): info[7]=[0,16,24,56,60,124,126,254,255][min(8,info[7])]
        yield m,info,'Cave '+str(i)
        d=d[size:]
def record(cave):
    m,info,title=cave
    if len(info)!=8:raise ValueError('metadata')
    if len(m)!=880 or None in m:raise ValueError('element')
    if m.count(5)!=1 or not any(e in m for e in (6,7,14)):raise ValueError('start/exit')
    if not 0<info[0]<=255 or not 0<info[1]<=255: raise ValueError('quota/time')
    lut=sorted(set(m))
    if len(lut)>16:raise ValueError('palette')
    idx={v:i for i,v in enumerate(lut)}
    cells=bytes(idx[a]*16+idx[b] for a,b in zip(m[::2],m[1::2]))
    label=re.sub('[^A-Z0-9 ]',' ',title.upper())[:16].ljust(16)
    return bytes(info)+label.encode()+bytes(lut).ljust(16,b'\0')+cells

def brc(raw,l):
    tab=[0,1,8,9,6,7,None,2,12,12,19,19,19,16,17,18,23,23,23,20,21,22,5,5,3,3,67,67,4,4,68,68]+[None]*7+[4]*5+[10,10,11,None,None,None,5,5,5,5,None,None,None,None,15,None,13,None,24,24]
    for j in range(20):
        base=(5*j+l)*24
        w,h=(20,12) if j>=16 else (40,22)
        m=[2]*880
        for y in range(h):
            for x in range(w):
                v=raw[base+y+x*2400]
                m[40*y+x]=tab[v] if v<len(tab) else None
        a=raw[base+22::2400]
        yield m,[a[1],a[0],a[2],a[3],a[4],a[5],int(j>=16),max(0,a[9]-1)],'Cave '+str(j+1)

