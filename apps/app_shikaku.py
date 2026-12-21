import random
APP_NAME,ICON_COLOR,IS_GAME="SHIKAKU",0x03DF,True
desc="Divide the grid into rectangles matching each clue number!"
COLS=[0xF800,0x07E0,0x03DF,0xFD20,0x781F,0x07FF,0xFFE0,0xF81F,0x04D2,0x8410]
clues,owner,rects,sx,sy,cx,cy={},[-1]*36,[],-1,-1,-1,-1

def gen_puz():
    global clues,owner,rects
    owner,rects,clues=[-1]*36,[],{}
    unvis=set(range(36));rid=0
    while unvis:
        s=min(unvis);r0,c0=s//6,s%6
        cands=[]
        for h in range(1,7-r0):
            for w in range(1,7-c0):
                if w*h>9:continue
                cells=[(r0+dr)*6+(c0+dc)for dr in range(h)for dc in range(w)]
                if all(k in unvis for k in cells):cands.append(cells)
        pick=random.choice(cands)
        for k in pick:unvis.remove(k)
        clues[random.choice(pick)]=len(pick);rid+=1

def draw_board(dw,txt):
    dw.draw_rect(10,105,300,300,0x2104)
    for r in range(6):
        for c in range(6):
            idx=r*6+c;x,y=13+c*49,108+r*49;oid=owner[idx]
            col=COLS[oid%len(COLS)]if oid>=0 else 0xFFFF
            if sx>=0 and min(sx,cx)<=c<=max(sx,cx)and min(sy,cy)<=r<=max(sy,cy):col=0xDEFB
            dw.draw_rect(x,y,46,46,col)
            if idx in clues:
                v=str(clues[idx]);txt(v,x+16,y+15,2,0x0000)

def check_win(dw,txt):
    if-1 in owner:return
    for r0,c0,r1,c1 in rects:
        cells=[r*6+c for r in range(r0,r1+1)for c in range(c0,c1+1)]
        cs=[clues[k]for k in cells if k in clues]
        if len(cs)!=1 or cs[0]!=len(cells):return
    dw.draw_rect(10,415,300,45,0x1082);txt("PUZZLE SOLVED!",35,428,2,0x07E0)

def load_ui(dw,txt):
    gen_puz();dw.draw_rect(0,55,320,425,0x1082)
    txt("Shikaku",16,66,2,0xFFFF)
    dw.draw_rect(224,62,86,30,0x03DF);txt("NEW",244,69,2,0xFFFF)
    draw_board(dw,txt);txt("DRAG TO MAKE BOXES",16,428,2,0x7BEF)

def handle_touch(x,y,dw,txt):
    global sx,sy,cx,cy,owner,rects
    if 62<=y<=92 and 224<=x<=310:load_ui(dw,txt);return
    if 108<=y<=402 and 13<=x<=307:
        c,r=(x-13)//49,(y-108)//49
        if 0<=r<6 and 0<=c<6:
            oid=owner[r*6+c]
            if oid>=0:
                rects.pop(oid)
                owner=[-1 if v==oid else(v-1 if v>oid else v)for v in owner]
                draw_board(dw,txt);return
            sx=cx=c;sy=cy=r;draw_board(dw,txt)

def handle_drag(x,y,dw,txt):
    global cx,cy
    if sx<0:return
    c=min(5,max(0,(x-13)//49));r=min(5,max(0,(y-108)//49))
    if c!=cx or r!=cy:cx,cy=c,r;draw_board(dw,txt)

def handle_swipe(x1,y1,x2,y2,dw,txt):
    global sx,sy,cx,cy
    if sx<0:return
    r0,r1=min(sy,cy),max(sy,cy);c0,c1=min(sx,cx),max(sx,cx)
    cells=[r*6+c for r in range(r0,r1+1)for c in range(c0,c1+1)]
    if all(owner[k]==-1 for k in cells):
        rid=len(rects);rects.append((r0,c0,r1,c1))
        for k in cells:owner[k]=rid
    sx=sy=cx=cy=-1;draw_board(dw,txt);check_win(dw,txt)
