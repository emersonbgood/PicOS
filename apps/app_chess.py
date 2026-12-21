import time as T,random
APP_NAME,ICON_COLOR,IS_GAME="Chess",0x03DF,True
desc="Full 8x8 Chess with legal piece moves, promotion, and a tactical AI!"
VAL={'P':10,'N':30,'B':32,'R':50,'Q':90,'K':900,'p':-10,'n':-30,'b':-32,'r':-50,'q':-90,'k':-900}
bd,sel,turn,ai_t=['']*64,-1,1,0

def side(p):return 0 if not p else(1 if p.isupper()else 2)

def gen_piece(b,idx):
    p=b[idx];s=side(p)
    if not s:return[]
    r0,c0=idx//8,idx%8;u=p.upper();out=[]
    if u=='P':
        d=-1 if s==1 else 1;sr=6 if s==1 else 1
        r1=r0+d
        if 0<=r1<8 and not b[r1*8+c0]:
            out.append((idx,r1*8+c0))
            if r0==sr and not b[(r0+2*d)*8+c0]:out.append((idx,(r0+2*d)*8+c0))
        for dc in(-1,1):
            c1=c0+dc
            if 0<=r1<8 and 0<=c1<8 and side(b[r1*8+c1])==3-s:out.append((idx,r1*8+c1))
    elif u=='N':
        for dr,dc in[(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]:
            r1,c1=r0+dr,c0+dc
            if 0<=r1<8 and 0<=c1<8 and side(b[r1*8+c1])!=s:out.append((idx,r1*8+c1))
    elif u=='K':
        for dr in(-1,0,1):
            for dc in(-1,0,1):
                if dr or dc:
                    r1,c1=r0+dr,c0+dc
                    if 0<=r1<8 and 0<=c1<8 and side(b[r1*8+c1])!=s:out.append((idx,r1*8+c1))
    else:
        dirs=[]
        if u in('R','Q'):dirs+=[(-1,0),(1,0),(0,-1),(0,1)]
        if u in('B','Q'):dirs+=[(-1,-1),(-1,1),(1,-1),(1,1)]
        for dr,dc in dirs:
            r1,c1=r0+dr,c0+dc
            while 0<=r1<8 and 0<=c1<8:
                t=r1*8+c1;ts=side(b[t])
                if ts==0:out.append((idx,t))
                elif ts!=s:out.append((idx,t));break
                else:break
                r1+=dr;c1+=dc
    return out

def all_mvs(b,s):
    m=[]
    for i in range(64):
        if side(b[i])==s:m.extend(gen_piece(b,i))
    return m

def do_mv(b,mv):
    nb=list(b);fr,to=mv;p=nb[fr];nb[fr]=''
    if p=='P'and to<8:p='Q'
    elif p=='p'and to>=56:p='q'
    nb[to]=p;return nb

def draw_sq(idx,tgts,dw,txt):
    r,c=idx//8,idx%8;x,y=16+c*36,104+r*36
    bg=0xFFE0 if idx==sel else(0x07E0 if idx in tgts else(0xDEFB if(r+c)%2==0 else 0x5AEB))
    dw.draw_rect(x,y,36,36,bg);p=bd[idx]
    if p:txt(p.upper(),x+10,y+10,2,0xFFFF if p.isupper()else 0x0000)

def redraw(dw,txt,msg=""):
    tgts={m[1]for m in gen_piece(bd,sel)}if(turn==1 and sel>=0)else set()
    for i in range(64):draw_sq(i,tgts,dw,txt)
    dw.draw_rect(10,404,300,34,0x18E3)
    txt(msg or("WHITE TURN"if turn==1 else"AI THINKING..."),16,413,2,0x07FF if turn==1 else 0xFFE0)

def load_ui(dw,txt):
    global bd,sel,turn
    bd=list("rnbqkbnr"+"p"*8+"."*32+"P"*8+"RNBQKBNR")
    bd=[''if c=='.'else c for c in bd];sel,turn=-1,1
    dw.draw_rect(0,55,320,425,0x18E3);txt("Chess",16,66,2,0xFFFF)
    dw.draw_rect(226,62,84,30,0x03DF);txt("NEW",244,69,2,0xFFFF)
    redraw(dw,txt)

def handle_touch(x,y,dw,txt):
    global bd,sel,turn,ai_t
    if 62<=y<=92 and 226<=x<=310:load_ui(dw,txt);return
    if turn!=1:return
    if 104<=y<=392 and 16<=x<=304:
        c,r=(x-16)//36,(y-104)//36
        if 0<=r<8 and 0<=c<8:
            idx=r*8+c
            if sel>=0 and(sel,idx)in gen_piece(bd,sel):
                bd=do_mv(bd,(sel,idx));sel=-1
                if'k'not in bd:turn=0;redraw(dw,txt,"CHECKMATE! WIN!");return
                turn=2;ai_t=T.ticks_ms();redraw(dw,txt)
            elif side(bd[idx])==1:sel=idx;redraw(dw,txt)

def update(dw,txt):
    global bd,turn
    if turn!=2 or T.ticks_diff(T.ticks_ms(),ai_t)<350:return
    mvs=all_mvs(bd,2)
    if mvs:
        best_s,best_m=99999,random.choice(mvs)
        for m in mvs:
            nb=do_mv(bd,m)
            sc=sum(VAL.get(p,0)for p in nb)+random.randint(-2,2)
            # 1-ply reply check so AI avoids hanging pieces
            rmvs=all_mvs(nb,1)
            if rmvs:
                worst=max(sum(VAL.get(p,0)for p in do_mv(nb,rm))for rm in rmvs[:16])
                sc=(sc+worst)//2
            if sc<best_s:best_s,best_m=sc,m
        bd=do_mv(bd,best_m)
    if'K'not in bd:turn=0;redraw(dw,txt,"AI WINS!")
    else:turn=1;redraw(dw,txt)
