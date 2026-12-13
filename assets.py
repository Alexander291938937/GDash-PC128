"""Compile user-provided reference and GDash gfx ROM for Thomson planar VRAM."""
from PIL import Image
from pathlib import Path
from collections import defaultdict
def encode(data):
    # Literal packets of up to 127 bytes or (length-3)|128, absolute source word.
    ix=defaultdict(list)
    out=bytearray()
    buf=bytearray()
    def flush():
        if buf:out.append(len(buf));out.extend(buf);buf.clear()
    i=0
    while i<len(data):
        best=3
        for j in reversed(ix[data[i:i+4]][-96:]):
            n=4
            while n<130 and i+n<len(data) and data[i+n]==data[j+n]:n+=1
            if n>best:best=n;src=j
            if best==130:break
        if best>3:
            flush();out.append(128+best-3);out.extend(src.to_bytes(2,'big'))
        else:
            buf.append(data[i]);best=1
            if len(buf)==127:flush()
        for h in range(i,i+best):ix[data[h:h+4]].append(h)
        i+=best
    flush()
    return out+b'\0'
image=Image.open('title.png').convert('RGB')
assert image.size==(300,188)
def index(x,y):
    if y>=188:return 0
    r,g,b=image.getpixel((min(299,max(0,x-10)),y))
    if r>200:return 3
    if b<90:return 0
    return 1 if r<96 else 2
data=bytearray()
for n in (1,2):
    bank=bytes(sum((1<<(7-j)) for j in range(8) if index(x+j,y)&n) for y in range(200) for x in range(0,320,8))
    data+=encode(bank)
print('title',len(data))
Path('title.bin').write_bytes(data)
sheet=Image.open('c64_gfx.png').convert('RGB')
def tile(i):
    def bit(x,y):
        c=[sheet.getpixel(((i%8)*16+x*2+j%2,(i//8)*16+y*2+j//2)) for j in range(4)]
        return sum(max(p)>0 for p in c)>=2
    return bytes(sum(bit(x,y)<<(7-x) for x in range(8)) for y in range(8))
for i in [1,2,4,5,136,144,184,192,200,248,251,32,33,34,35]:
    print(i,tile(i).hex())
Path('anim.bin').write_bytes(b''.join(tile(i+j) for i in [136,144,248,192,200,184] for j in range(8)))
# GDash C64 gfx. Red=soil, yellow=highlight, magenta=rock.
def planar(num):
    codes={(0,0,0):0,(255,0,0):1,(255,255,0):2,(255,0,255):3}
    return bytes(sum((128>>j) for j in range(8) if codes.get(sheet.getpixel((num%8*16+x+j,num//8*16+y)),2)&plane)
                 for plane in (1,2) for y in range(16) for x in (0,8))
atlas=[0,2,4,1,248,35,4,22,5,184,192,200,5,35,0,5]+[136]*4+[144]*4+[5]
atlas+=[base+j for base in (136,144,248,192,200,184,232,240) for j in (0,2,4,6)]
Path('tiles.bin').write_bytes(b''.join(planar(i) for i in atlas))
font=Image.open('c64_font.png').convert('RGB')
numbers=bytearray()
for n in range(10):
    for y in range(8,16):
        bits=''.join('11' if max(font.getpixel((128+n*8+x,y))) else '00' for x in range(8))
        numbers.extend(int(bits,2).to_bytes(2,'big'))
numbers.extend(bytes.fromhex('018007e01ff87ffe1ff807e001800000'))
Path('numbers.bin').write_bytes(numbers)
