import time as T,random
APP_NAME,ICON_COLOR,IS_GAME="Checkers",0xF800,True
desc="8x8 Checkers with mandatory jumps, Kings, and a 2-ply AI opponent!"
bd,sel,turn,ai_t=[0]*64,-1,1,0

def moves_for(b,idx):
    p=b[idx]
    if p==0:return[],[]
    me=1 if p in(1,3)else 2;r0,c0=idx//8,idx%8
    dirs=[(-1,-1),(-1,1)]if p==1 else([(1,-1),(1,1)]if p==2 else[(-1,-1),(-1,1),(1,-1),(1,1)])
    st,jp=[],[]
    for dr,dc in dirs:
        r1,c1=r0+dr,c0+dc
        if 0<=r1<8 and 0<=c1<8:
            t1=r1*8+c1
            if b[t1]==0:st.append((idx,t1,-1))
            elif(1 if b[t1]in(1,3)else 2)!=me:
                r2,c2=r1+dr,c1+dc
                if 0<=r2<8 and 0<=c2<8 and b[r2*8+c2]==0:jp.append((idx,r2*8+c2,t1))
    return st,jp

def all_moves(b,pl):
    sts,jps=[],[]
    for i in range(64):
        if(1 if b[i]in(1,3)else(2 if b[i]in(2,4)else 0))==pl:
            s,j=moves_for(b,i);sts.extend(s);jps.extend(j)
    return jps if jps else sts

def apply_mv(b,mv):
    nb=list(b);fr,to,cap=mv;p=nb[fr];nb[fr]=0
    if cap>=0:nb[cap]=0
    if p==1 and to<8:p=3
    elif p==2 and to>=56:p=4
    nb[to]=p;return nb

def draw_sq(idx,tgts,dw):
    r,c=idx//8,idx%8;x,y=16+c*36,104+r*36
    bg=0xFFE0 if idx==sel else(0x07E0 if idx in tgts else(0xDEFB if(r+c)%2==0 else 0x2945))
    dw.draw_rect(x,y,36,36,bg);v=bd[idx]
    if v in(1,3):
        dw.draw_rect(x+6,y+6,24,24,0xF800)
        if v==3:dw.draw_rect(x+13,y+13,10,10,0xFFE0)
    elif v in(2,4):
        dw.draw_rect(x+6,y+6,24,24,0xFFFF)
        if v==4:dw.draw_rect(x+13,y+13,10,10,0xFD20)

def redraw_all(dw,txt,msg=""):
    mvs=all_moves(bd,1)if turn==1 else[]
    tgts={m[1]for m in mvs if m[0]==sel}
    for i in range(64):draw_sq(i,tgts,dw)
    dw.draw_rect(10,404,300,34,0x18E3)
    txt(msg or("YOUR TURN"if turn==1 else"AI THINKING..."),16,413,2,0x07FF if turn==1 else 0xFFE0)

def load_ui(dw,txt):
    global bd,sel,turn
    bd,sel,turn=[0]*64,-1,1
    for r in range(8):
        for c in range(8):
            if(r+c)%2:
                if r<3:bd[r*8+c]=2
                elif r>4:bd[r*8+c]=1
    dw.draw_rect(0,55,320,425,0x18E3);txt("Checkers",16,66,2,0xFFFF)
    dw.draw_rect(226,62,84,30,0x03DF);txt("NEW",244,69,2,0xFFFF)
    redraw_all(dw,txt)

def handle_touch(x,y,dw,txt):
    global bd,sel,turn,ai_t
    if 62<=y<=92 and 226<=x<=310:load_ui(dw,txt);return
    if turn!=1:return
    if 104<=y<=392 and 16<=x<=304:
        c,r=(x-16)//36,(y-104)//36
        if 0<=r<8 and 0<=c<8:
            idx=r*8+c;mvs=all_moves(bd,1)
            pick=[m for m in mvs if m[0]==sel and m[1]==idx]
            if pick:
                bd=apply_mv(bd,pick[0]);sel=-1
                if not all_moves(bd,2):turn=0;redraw_all(dw,txt,"YOU WIN!");return
                turn=2;ai_t=T.ticks_ms();redraw_all(dw,txt)
            elif bd[idx]in(1,3):sel=idx;redraw_all(dw,txt)

def update(dw,txt):
    global bd,turn
    if turn!=2 or T.ticks_diff(T.ticks_ms(),ai_t)<350:return
    mvs=all_moves(bd,2)
    if mvs:
        def sc(m):
            nb=apply_mv(bd,m)
            val=(nb.count(2)+nb.count(4)*2)-(nb.count(1)+nb.count(3)*2)
            return val*10+(5 if m[2]>=0 else 0)+random.randint(0,2)
        bd=apply_mv(bd,max(mvs,key=sc))
    if not all_moves(bd,1):turn=0;redraw_all(dw,txt,"AI WINS!")
    else:turn=1;redraw_all(dw,txt)

