"""Windows companion editor for the MO6 cave records in this release."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from build import engine,tape
from caves import record
from k7 import verify,sync
from palette import pal

def readgame(f):
    b=Path(f).read_bytes()
    raw=bytearray()
    rem=b
    while rem:
        if not rem.startswith(sync) or len(rem)<21 or rem[19]<2:raise ValueError('K7')
        if rem[18]==1:raw.extend(rem[20:18+rem[19]])
        rem=rem[19+rem[19]:]
    data=bytes(raw[5:-5])
    verify(b,data)
    if not data.startswith(engine):raise ValueError('Versione del motore diversa')
    d=data[len(engine):]
    if len(d)!=39+484*d[0]:raise ValueError('Dimensione')
    return d[:39],[d[i:i+484] for i in range(39,len(d),484)]

def unpack(r):
    return [r[24+i] for c in r[44:] for i in (c>>4,c&15)]
def repack(r,m,params,title):
    raw=record((m,params,title))
    return raw[:40]+r[40:44]+raw[40:]

def main():
    root=tk.Tk()
    root.title('GDash   /   PC 128     -     Editor grotte')
    root.resizable(False,False)
    box=ttk.Frame(root,padding=14);box.pack()
    top=ttk.Frame(box);top.pack(fill='x')
    cv=tk.Canvas(box,width=640,height=352,bg='#11111b',highlightthickness=0)
    cv.pack(pady=10)
    bottom=ttk.Frame(box);bottom.pack(fill='x')
    status=tk.StringVar()
    ttk.Label(box,textvariable=status).pack(anchor='w',pady=6)
    tileids=[0,2,4,1,248,35,4,22,5,184,192,200,5,35,0,5]+[136]*4+[144]*4+[5]
    data=Path('tiles.bin').read_bytes()
    icons=[]
    for i in range(len(tileids)):
        img=tk.PhotoImage(width=16,height=16)
        p=data[i*64:i*64+64]
        cols=['#050506','#a05e34','#fff7f0','#676875']
        if i in (6,14):cols[3]='#42ca83'
        for y in range(16):
            row=[]
            for x in range(16):
                j=y*2+x//8;bit=128>>(x%8)
                row.append(cols[int(bool(p[j]&bit))+2*int(bool(p[j+32]&bit))])
            img.put('{'+' '.join(row)+'}',to=(0,y))
        icons.append(img)
    handles=[cv.create_image(j%40*16,j//40*16,anchor='nw',image=icons[0]) for j in range(880)]
    labels='Vuoto|Terra|Acciaio|Masso|Diamante|Rockford|Uscita|Porta aperta|Mattoni|Muro magico|Ameba|Melma|Espansione H|Voodoo|Porta nascosta|Espansione V|Lucciola N|Lucciola E|Lucciola S|Lucciola O|Farfalla N|Farfalla E|Farfalla S|Farfalla O|Espansione HV'.split('|')
    choice=ttk.Combobox(bottom,values=labels,width=17,state='readonly');choice.current(4);choice.pack(side='left')
    fields=[]
    for label,width in [('Nome',16),('Quota',4),('Tempo',4)]:
        ttk.Label(bottom,text=label).pack(side='left',padx=5)
        t=tk.StringVar();fields.append(t)
        ttk.Entry(bottom,textvariable=t,width=width).pack(side='left')
    st={}
    def refresh():
        i=st['i'];r=st['records'][i]
        st['m']=unpack(r)
        for t,v in zip(fields,[r[8:24].decode().strip(),r[0],r[1]]):t.set(v)
        for node,v in zip(handles,st['m']):cv.itemconfigure(node,image=icons[v&31])
        status.set(f"{st['file']}    {i+1}/{len(st['records'])}    Sinistro disegna, destro cancella. Verde = uscita.")
    def edit(e,delete=False):
        if not(0<=e.x<640 and 0<=e.y<352):return
        j=e.y//16*40+e.x//16
        v=0 if delete else choice.current()
        if v==5 and 5 in st['m']:
            old=st['m'].index(5);st['m'][old]=0;cv.itemconfigure(handles[old],image=icons[0])
        st['m'][j]=v;cv.itemconfigure(handles[j],image=icons[v]);st['dirty']=True
    for ev in ['<Button-1>','<B1-Motion>']:cv.bind(ev,edit)
    for ev in ['<Button-3>','<B3-Motion>']:cv.bind(ev,lambda e:edit(e,True))
    def commit():
        try:
            i=st['i'];r=st['records'][i]
            params=list(r[:8]);params[:2]=[int(t.get()) for t in fields[1:]]
            out=repack(r,st['m'],params,fields[0].get())
            if r!=out:st['dirty']=True
            st['records'][i]=out
            return True
        except ValueError as ex:messagebox.showerror('Controlla grotta','Servono un giocatore, almeno una porta, massimo 16 tessere diverse e quota e tempo da 1 a 255. '+str(ex))
    def step(k):
        if commit():st['i']=(st['i']+k)%len(st['records']);refresh()
    def save():
        if not commit():return
        dest=filedialog.asksaveasfilename(defaultextension='.k7',filetypes=[('Thomson','*.k7')])
        if not dest:return
        try:
            data=engine+st['header']+b''.join(st['records'])
            b=tape(data);verify(b,data)
            Path(dest).write_bytes(b);st['dirty']=False;st['file']=Path(dest).name;refresh()
        except Exception as e:messagebox.showerror('Errore',str(e))
    def discard():
        return not st.get('dirty') or messagebox.askyesno('Editor','Scartare le modifiche non salvate?')
    def load(f=None):
        if not discard():return
        f=f or filedialog.askopenfilename(initialdir='K7',filetypes=[('GDash PC128','*.k7')])
        if not f:return
        try:
            header,recs=readgame(f)
            st.update(file=Path(f).name,header=header,records=recs,i=0)
            refresh();st['dirty']=False
        except Exception as e:messagebox.showerror('Errore',str(e))
    for label,fn in [('Apri K7',load),('Precedente',lambda:step(-1)),('Successiva',lambda:step(1)),('Salva con nome',save)]:
        ttk.Button(top,text=label,command=fn).pack(side='left',padx=4)
    for t in fields:t.trace_add('write',lambda *a:st.update(dirty=True))
    root.protocol('WM_DELETE_WINDOW',lambda:root.destroy() if discard() else None)
    load('K7/Boulder_Dash_1_D1.k7')
    root.mainloop()
if __name__=='__main__':main()
