import random,__main__
IS_GAME=True
APP_NAME,ICON_IMAGE="2048","icon_2048.txt"
desc="Swipe in any direction to merge matching tiles and reach 2048!"
DISABLE_HOME_SWIPE=True
DD=__main__.get_data_dir("2048")
TC={0:0x3186,2:0xEF7D,4:0xEEB8,8:0xF58F,16:0xF4A7,32:0xF3C5,64:0xF2E3,128:0xEE6D,256:0xEE4B,512:0xEE29,1024:0xEE07,2048:0xFDE0}
bd,prev,sc,hi=[0]*16,[-1]*16,0,0

def l_hi():
    global hi
    try:
        with open(DD+"/hi.txt")as f:hi=int(f.read().strip())
    except:hi=0

def spawn():
    emp=[i for i,v in enumerate(bd)if v==0]
    if emp:bd[random.choice(emp)]=4 if random.random()<0.1 else 2

def draw_diff(dw,txt):
    for i in range(16):
        if bd[i]!=prev[i]:
            prev[i]=bd[i];r,c=i//4,i%4;x,y=24+c*69,124+r*69;v=bd[i]
            dw.draw_rect(x,y,63,63,TC.get(v,0x07E0))
            if v:
                s=str(v);z=1 if len(s)>=4 else 2
                txt(s,x+(63-len(s)*8*z)//2,y+(63-8*z)//2,z,0x18E3 if v<=4 else 0xFFFF)

def draw_hdr(dw,txt):
    dw.draw_rect(16,62,190,46,0x18E3)
    txt(f"SC:{sc}",22,68,2,0xFFFF);txt(f"HI:{hi}",22,88,2,0xFFE0)

def load_ui(dw,txt):
    global bd,prev,sc
    l_hi();bd,prev,sc=[0]*16,[-1]*16,0;spawn();spawn()
    dw.draw_rect(0,55,320,425,0x18E3);draw_hdr(dw,txt)
    dw.draw_rect(214,68,90,34,0x03DF);txt("NEW",234,77,2,0xFFFF)
    dw.draw_rect(18,118,284,284,0x2104);draw_diff(dw,txt)
    txt("SWIPE TO SLIDE TILES",24,422,2,0x7BEF)

def handle_touch(x,y,dw,txt):
    if 68<=y<=102 and 214<=x<=304:load_ui(dw,txt)

def slide_line(ln):
    global sc
    nz=[v for v in ln if v];out,i=[],0
    while i<len(nz):
        if i+1<len(nz)and nz[i]==nz[i+1]:
            m=nz[i]*2;out.append(m);sc+=m;i+=2
        else:out.append(nz[i]);i+=1
    return out+[0]*(4-len(out))

def handle_swipe(x1,y1,x2,y2,dw,txt):
    global hi
    dx,dy=x2-x1,y2-y1;old=list(bd)
    if abs(dx)>abs(dy):
        for r in range(4):
            row=bd[r*4:r*4+4]
            res=slide_line(row[::-1])[::-1]if dx>0 else slide_line(row)
            bd[r*4:r*4+4]=res
    else:
        for c in range(4):
            col=[bd[r*4+c]for r in range(4)]
            res=slide_line(col[::-1])[::-1]if dy>0 else slide_line(col)
            for r in range(4):bd[r*4+c]=res[r]
    if bd!=old:
        if sc>hi:
            hi=sc
            try:
                with open(DD+"/hi.txt","w")as f:f.write(str(hi))
            except:pass
        spawn();draw_hdr(dw,txt);draw_diff(dw,txt)
