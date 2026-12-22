import random
APP_NAME,ICON_IMAGE,ICON_COLOR,IS_GAME="SHIKAKU","icon_shikaku.txt",0x03DF,True
desc="Divide the grid into rectangles matching each clue number!"
COLS=[0xF800,0x07E0,0x03DF,0xFD20,0x781F,0x07FF,0xFFE0,0xF81F,0x04D2,0x8410]
clues,owner,prev,rects,sx,sy,cx,cy,active_rid={},[-1]*36,[-2]*36,[],-1,-1,-1,-1,-1

def gen_puz():
    global clues,owner,prev,rects
    owner,prev,rects,clues=[-1]*36,[-2]*36,[],{}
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
    # Redraws ONLY the cells whose color changed since last frame!
    for idx in range(36):
        oid=owner[idx]
        if oid!=prev[idx]:
            prev[idx]=oid
            r,c=idx//6,idx%6;x,y=13+c*49,108+r*49
            col=COLS[oid%len(COLS)]if oid>=0 else 0xFFFF
            dw.draw_rect(x,y,46,46,col)
            if idx in clues:txt(str(clues[idx]),x+16,y+15,2,0x0000)

def check_win(dw,txt):
    if-1 in owner:return
    for r0,c0,r1,c1 in rects:
        cells=[r*6+c for r in range(r0,r1+1)for c in range(c0,c1+1)]
        cs=[clues[k]for k in cells if k in clues]
        if len(cs)!=1 or cs[0]!=len(cells):return
    dw.draw_rect(10,415,300,45,0x1082);txt("PUZZLE SOLVED!",35,428,2,0x07E0)

def load_ui(dw,txt):
    global sx,active_rid
    sx=active_rid=-1;gen_puz();dw.draw_rect(0,55,320,425,0x1082)
    txt("Shikaku",16,66,2,0xFFFF)
    dw.draw_rect(224,62,86,30,0x03DF);txt("NEW",244,69,2,0xFFFF)
    dw.draw_rect(10,105,300,300,0x2104)
    draw_diff(dw,txt);txt("TAP OR DRAG BOXES",16,428,2,0x7BEF)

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
