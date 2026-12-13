from palette import attributes,pal
from pathlib import Path
import csv,zipfile,sys,re,struct,collections
from caves import textset,binary,record,brc
from k7 import block,verify
engine=Path('game.bin').read_bytes()[:-39]
z=zipfile.ZipFile("gdash-master.zip")
out=Path('K7')
out.mkdir(exist_ok=True)
def tape(data):
    if len(data)>0x5f00:raise ValueError('RAM limit')
    bin=struct.pack('>BHH',0,len(data),0x4000)+data+bytes.fromhex('ff00004000')
    return block(0,b'GDASH   BIN\x02\0\0')+b''.join(block(1,bin[i:i+240]) for i in range(0,len(bin),240))+block(255)
def save(file,level,rec,title):
    label=re.sub('[^A-Z0-9 ]',' ',title.replace('_',' ').upper())[:29]+' D'+str(level+1)
    data=engine+bytes([len(rec),level+1,10-level])+label.encode().ljust(36,b'\0')+b''.join(rec)
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_bytes(tape(data))
    verify(file.read_bytes(),data)
def build():
    counts=collections.Counter()
    with open('catalogo.csv','w',encoding='utf-8-sig',newline='') as fp:
        log=csv.writer(fp,delimiter=';')
        log.writerow(['sorgente','formato','difficolta','grotte','file','note'])
        for num,f in enumerate(sorted(n for n in z.namelist() if '/caves/' in n and n.endswith(('.gds','.bd','.brc'))),1):
            p=Path(f)
            standard=p.parent.name=='various' and re.fullmatch('Boulder_Dash_[123](_Atari)?.bd',p.name)
            if not standard and '--all' not in sys.argv:continue
            raw=z.read(f)
            mode='BDCFF' if f.endswith('.bd') else raw[:8].decode('ascii','replace') if f.endswith('.gds') else 'BRC'
            levels=1 if b'Levels=1\r' in raw else 5 if mode in ('BRC','BDCFF','GDashBD1','GDashBD2','GDashB1A','GDashB2A') else 1
            base=out if standard else out/'Extra'/('%04d'%num)
            made=0
            for l in range(levels):
                try:

                    caves=list((textset if mode=='BDCFF' else brc if mode=='BRC' else binary)(raw,l))
                    if not caves:raise ValueError('empty')
                except Exception as e:
                    log.writerow([f,mode,l+1,0,'',str(e)]);break
                if mode in ('BRC','GDashBD1','GDashB1A','GDashBD2','GDashB2A') and len(caves)==20:
                    caves=sum((caves[j*4:j*4+4]+[caves[16+j]] for j in range(4)),[])
                rec=[];bad=[]; hues=list(attributes(raw,mode))
                for j,q in enumerate(caves,1):
                    try:
                        r=record(q)
                        rec.append(r[:40]+pal(hues[j-1] if j<=len(hues) else [])+r[40:])
                    except Exception as e:bad.append('%d %s'%(j,e))
                if bad and standard:raise ValueError((p,l,bad))
                if not rec:
                    log.writerow([f,mode,l+1,0,'',' | '.join(bad)]);continue
                for j in range(0,len(rec),20):
                    batch=rec[j:j+20]
                    dest=base/(p.stem+'_D'+str(l+1)+('_P'+str(1+j//20) if len(rec)>20 else '')+'.k7')
                    save(dest,l,batch,p.stem)
                    log.writerow([f,mode,l+1,len(batch),dest,' | '.join(bad)])
                    counts['k7']+=1
                    counts['caves']+=len(batch)
                    made+=1
            counts['converted' if made else 'excluded']+=1
    print(dict(counts))
if __name__=='__main__':build()

