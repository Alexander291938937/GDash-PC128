from pathlib import Path
from struct import pack
import sys
sync = b'\x01'*16 + b'<Z'
def block(t,data=b''):
    return sync+bytes([t,len(data)+2])+data+bytes([-sum(data)&255])
def verify(tape,expected):
    parts=[]
    while tape:
        if not tape.startswith(sync): raise ValueError('sync')
        t,n=tape[18:20]
        if n<2 or len(tape)<19+n or sum(tape[20:19+n])%256: raise ValueError('checksum/size')
        parts.append((t,tape[20:18+n]))
        tape=tape[19+n:]
    if parts[0]!=(0,b'GDASH   BIN\x02\0\0') or parts[-1]!=(255,b''): raise ValueError('header/end')
    if any(t!=1 for t,d in parts[1:-1]): raise ValueError('type')
    raw=b''.join(d for t,d in parts[1:-1])
    if raw[:1]!=b'\0' or int.from_bytes(raw[1:3],'big')!=len(expected) or raw[3:5]!=b'\x40\0' or raw[5:-5]!=expected or raw[-5:]!=b'\xff\0\0\x40\0': raise ValueError('BIN')
    return len(parts)
if __name__=='__main__':
    data=Path(sys.argv[1]).read_bytes()
    if not 0<len(data)<=0x5f00: raise ValueError('size')
    raw=pack('>BHH',0,len(data),0x4000)+data+pack('>BHH',255,0,0x4000)
    out=Path(sys.argv[2])
    out.write_bytes(block(0,b'GDASH   BIN\x02\0\0')+b''.join(block(1,raw[i:i+240]) for i in range(0,len(raw),240))+block(255))
    verify(out.read_bytes(),data)


