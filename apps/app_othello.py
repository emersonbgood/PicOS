import time as T
APP_NAME,ICON_COLOR,IS_GAME="OTHELLO",0x07E0,True
desc="Classic 8x8 Reversi / Othello against a strategic AI opponent!"
DIRS=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
WGT=[25,-5,8,4,4,8,-5,25,-5,-8,-2,-1,-1,-2,-8,-5,8,-2,3,2,2,3,-2,8,4,-1,2,1,1,2,-1,4,4,-1,2,1,1,2,-1,4,8,-2,3,2,2,3,-2,8,-5,-8,-2,-1,-1,-2,-8,-5,25,-5,8,4,4,8,-5,25]
bd,turn,ai_wait=[0]*64,1,0

def flips(b,idx,p):
    if b[idx]!=0:return[]
    r0,c0=idx//8,idx%8;opp=3-p;out=[]
    for dr,dc in DIRS:
        r,c,line=r0+dr,c0+dc,[]
        while 0<=r<8 and 0<=c<8 and b[r*8+c]==opp:
            line.append(r*8+c);r+=dr;c+=dc
        if line and 0<=r<8 and 0<=c<8 and b[r*8+c]==p:out.extend(line)
    return out

def valid_moves(b,p):return{i:flips(b,i,p)for i in range(64)if flips(b,i,p)}

def draw_cell(idx,vm,dw):
    r,c=idx//8,idx%8;x,y=16+c*36,104+r*36
    dw.draw_rect(x,y,34,34,0x04A0)
    v=bd[idx]
    if v==1:dw.draw_rect(x+5,y+5,24,24,0x0000)
    elif v==2:dw.draw_rect(x+5,y+5,24,24,0xFFFF)
    elif idx in vm:dw.draw_rect(x+14,y+14,6,6,0xFFE0)

def draw_status(dw,txt,msg=""):
    dw.draw_rect(10,60,210,36,0x18E3)
    b_cnt,w_cnt=bd.count(1),bd.count(2)
    txt(f"B:{b_cnt} W:{w_cnt}",16,69,2,0xFFFF)
    dw.draw_rect(10,402,300,36,0x18E3)
    txt(msg or("YOUR TURN"if turn==1 else"AI THINKING..."),16,412,2,0x07FF if turn==1 else 0xFFE0)

def load_ui(dw,txt):
    global bd,turn,ai_wait
    bd,turn,ai_wait=[0]*64,1,0
    bd[27]=bd[36]=2;bd[28]=bd[35]=1
    dw.draw_rect(0,55,320,425,0x18E3)
    dw.draw_rect(226,62,84,30,0x03DF);txt("NEW",244,69,2,0xFFFF)
    dw.draw_rect(13,101,294,294,0x0000)
    vm=valid_moves(bd,1)
    for i in range(64):draw_cell(i,vm,dw)
    draw_status(dw,txt)

def handle_touch(x,y,dw,txt):
    global turn,ai_wait
    if 62<=y<=92 and 226<=x<=310:load_ui(dw,txt);return
    if turn!=1:return
    if 104<=y<=392 and 16<=x<=304:
        c,r=(x-16)//36,(y-104)//36
        if 0<=r<8 and 0<=c<8:
            idx=r*8+c;vm=valid_moves(bd,1)
            if idx in vm:
                bd[idx]=1
                for f in vm[idx]:bd[f]=1
                turn=2;ai_wait=T.ticks_ms()
                for i in range(64):draw_cell(i,{},dw)
                draw_status(dw,txt)

def update(dw,txt):
    global turn,ai_wait
    if turn!=2 or T.ticks_diff(T.ticks_ms(),ai_wait)<350:return
    vm=valid_moves(bd,2)
    if vm:
        best=max(vm.keys(),key=lambda k:WGT[k]+len(vm[k])*2)
        bd[best]=2
        for f in vm[best]:bd[f]=2
    p_vm=valid_moves(bd,1)
    if p_vm:
        turn=1
        for i in range(64):draw_cell(i,p_vm,dw)
        draw_status(dw,txt)
    elif valid_moves(bd,2):
        ai_wait=T.ticks_ms()
        for i in range(64):draw_cell(i,{},dw)
        draw_status(dw,txt,"NO MOVES - AI AGAIN")
    else:
        turn=0;b_c,w_c=bd.count(1),bd.count(2)
        for i in range(64):draw_cell(i,{},dw)
        draw_status(dw,txt,"YOU WIN!"if b_c>w_c else("AI WINS!"if w_c>b_c else"TIE GAME!"))
