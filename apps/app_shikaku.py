import random,time as T,__main__
APP_NAME,ICON_IMAGE,ICON_COLOR,IS_GAME="SHIKAKU","icon_shikaku.txt",0x03DF,True
desc="Divide the grid into rectangles matching each clue number!"
DD=__main__.get_data_dir("shikaku")

# (Pastel Fill, Bright Glass Rim, Top Specular Highlight)
GLASS=[
    (0xFDBB,0xF810,0xFFFF),(0x9FF5,0x07E8,0xE7FF),(0x9E7F,0x05BF,0xE7FF),
    (0xFE93,0xFC60,0xFFF9),(0xDF9F,0xB81F,0xF7FF),(0x9FFF,0x07FF,0xEFFF),
    (0xFFF3,0xFFE0,0xFFFF),(0xF6BF,0xF01F,0xFFFF),(0xFED6,0xFB40,0xFFF9),
    (0xC7F6,0x47E8,0xEFFD)
]
clues,owner,prev,rects,sx,sy,cx,cy,active_rid,t0,solved,best,won={},[-1]*36,[-2]*36,[],-1,-1,-1,-1,-1,0,0,999,False

def rrect(dw,x,y,w,h,c):
    dw.draw_rect(x+3,y,w-6,h,c);dw.draw_rect(x,y+3,w,h-6,c)
    dw.draw_rect(x+1,y+1,w-2,h-2,c)

def draw_glass_tile(dw,x,y,w,h,oid):
    if oid<0:
        rrect(dw,x,y,w,h,0xEF7D);rrect(dw,x+1,y+1,w-2,h-2,0xFFFF)
        return
    fill,rim,spec=GLASS[oid%len(GLASS)]
    rrect(dw,x,y,w,h,rim)            # Bright tinted-glass outer border
    rrect(dw,x+2,y+2,w-4,h-4,fill)   # Soft pastel glass interior
    dw.draw_rect(x+5,y+3,w-10,2,spec)# Top glass specular sheen

def l_stats():
    global solved,best
    try:
        with open(DD+"/stats.txt")as f:
            s,b=f.read().strip().split(",");solved,best=int(s),int(b)
    except:solved,best=0,999

def s_stats():
    try:
        with open(DD+"/stats.txt","w")as f:f.write(f"{solved},{best}")
    except:pass

def draw_footer(dw,txt,msg=""):
    dw.draw_rect(10,415,300,45,0x18E3)
    if msg:txt(msg,16,428,2,0x07E0)
    else:
        b_str=f"{best}s"if best<999 else"--"
        txt(f"WINS:{solved} BEST:{b_str}",16,428,2,0xFFE0)

def gen_puz():
    global clues,owner,prev,rects,t0,won
    owner,prev,rects,clues,t0,won=[-1]*36,[-2]*36,[],{},T.ticks_ms(),False
    unvis=set(range(36))
    while unvis:
        s=min(unvis);r0,c0=s//6,s%6;cands=[]
        for h in range(1,7-r0):
            for w in range(1,7-c0):
                if w*h>9:continue
                cells=[(r0+dr)*6+(c0+dc)for dr in range(h)for dc in range(w)]
                if all(k in unvis for k in cells):cands.append(cells)
        pick=random.choice(cands)
        for k in pick:unvis.remove(k)
        clues[random.choice(pick)]=len(pick)

def draw_diff(dw,txt):
    for idx in range(36):
        oid=owner[idx]
        if oid!=prev[idx]:
            prev[idx]=oid
            r,c=idx//6,idx%6;x,y=13+c*49,108+r*49
            dw.draw_rect(x,y,46,46,0x2104)
            draw_glass_tile(dw,x,y,46,46,oid)
            if idx in clues:txt(str(clues[idx]),x+16,y+15,2,0x18E3)

def check_win(dw,txt):
    global solved,best,won
    if won or-1 in owner:return
    for r0,c0,r1,c1 in rects:
        cells=[r*6+c for r in range(r0,r1+1)for c in range(c0,c1+1)]
        cs=[clues[k]for k in cells if k in clues]
        if len(cs)!=1 or cs[0]!=len(cells):return
    won=True;sec=max(1,T.ticks_diff(T.ticks_ms(),t0)//1000)
    solved+=1
    if sec<best:best=sec
    s_stats();draw_footer(dw,txt,f"SOLVED IN {sec}s!")

def load_ui(dw,txt):
    global sx,active_rid
    l_stats();sx=active_rid=-1;gen_puz();dw.draw_rect(0,55,320,425,0x18E3)
    txt("Shikaku",16,66,2,0xFFFF)
    rrect(dw,224,62,86,30,0x03DF);txt("NEW",244,69,2,0xFFFF)
    rrect(dw,10,105,300,300,0x2104)
    draw_diff(dw,txt);draw_footer(dw,txt)

def handle_touch(x,y,dw,txt):
    global sx,sy,cx,cy,owner,rects,active_rid
    if 62<=y<=92 and 224<=x<=310:load_ui(dw,txt);return
    if 108<=y<=402 and 13<=x<=307:
        c,r=(x-13)//49,(y-108)//49
        if 0<=r<6 and 0<=c<6:
            idx=r*6+c;oid=owner[idx]
            if oid>=0:
                rects.pop(oid)
                owner=[-1 if v==oid else(v-1 if v>oid else v)for v in owner]
                sx=active_rid=-1;draw_diff(dw,txt);return
            sx=cx=c;sy=cy=r;active_rid=len(rects)
            rects.append((r,c,r,c));owner[idx]=active_rid
            draw_diff(dw,txt);check_win(dw,txt)

def handle_drag(x,y,dw,txt):
    global cx,cy,owner,rects
    if sx<0 or active_rid<0:return
    c=min(5,max(0,(x-13)//49));r=min(5,max(0,(y-108)//49))
    if c==cx and r==cy:return
    r0,r1=min(sy,r),max(sy,r);c0,c1=min(sx,c),max(sx,c)
    cells=[rr*6+cc for rr in range(r0,r1+1)for cc in range(c0,c1+1)]
    if all(owner[k]in(-1,active_rid)for k in cells):
        cx,cy=c,r
        for k in range(36):
            if owner[k]==active_rid:owner[k]=-1
        rects[active_rid]=(r0,c0,r1,c1)
        for k in cells:owner[k]=active_rid
        draw_diff(dw,txt);check_win(dw,txt)
