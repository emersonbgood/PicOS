import random
APP_NAME,ICON_COLOR,IS_GAME="SUDOKU",0x07E0,True
desc="Classic 9x9 Sudoku with instant puzzle shuffler and conflict highlight."
sol,bd,fixed,sel=[0]*81,[0]*81,[False]*81,-1

def gen_sudoku():
    global sol,bd,fixed,sel
    base=[((r*3+r//3+c)%9)+1 for r in range(9)for c in range(9)]
    dg=list(range(1,10))
    for i in range(2,0,-1):j=random.randint(0,i);rows[i],rows[j]=rows[j],rows[i]
    sol=[dg[v-1]for v in base]
    for b in range(3):
        rows=[b*3,b*3+1,b*3+2];random.shuffle(rows)
        ns=list(sol)
        for i,r in enumerate(rows):ns[(b*3+i)*9:(b*3+i+1)*9]=sol[r*9:(r+1)*9]
        sol=ns
    bd=list(sol);fixed=[True]*81;sel=-1
    idxs=list(range(81))
    for i in range(80,0,-1):j=random.randint(0,i);idxs[i],idxs[j]=idxs[j],idxs[i]
    for k in idxs[:44]:bd[k]=0;fixed[k]=False

def draw_cell(idx,dw,txt):
    r,c=idx//9,idx%9
    x=14+c*32+(c//3)*2;y=62+r*32+(r//3)*2
    bg=0x03DF if idx==sel else(0x2104 if(r//3+c//3)%2 else 0x18E3)
    dw.draw_rect(x,y,30,30,bg)
    v=bd[idx]
    if v:
        col=0x07FF if fixed[idx]else(0x07E0 if v==sol[idx]else 0xF800)
        txt(str(v),x+8,y+7,2,col)

def load_ui(dw,txt):
    gen_sudoku();dw.draw_rect(0,55,320,425,0x0000)
    for i in range(81):draw_cell(i,dw,txt)
    for i in range(1,10):
        bx=8+(i-1)*31;dw.draw_rect(bx,370,28,38,0x39E7);txt(str(i),bx+7,381,2,0xFFFF)
    dw.draw_rect(287,370,27,38,0xF800);txt("X",293,381,2,0xFFFF)
    dw.draw_rect(100,420,120,38,0x03DF);txt("NEW",136,431,2,0xFFFF)

def handle_touch(x,y,dw,txt):
    global sel
    if 420<=y<=458 and 100<=x<=220:load_ui(dw,txt);return
    if 62<=y<=354 and 14<=x<=306:
        c=min(8,max(0,(x-14)//32));r=min(8,max(0,(y-62)//32))
        old=sel;sel=r*9+c
        if old>=0:draw_cell(old,dw,txt)
        draw_cell(sel,dw,txt);return
    if 370<=y<=408 and sel>=0 and not fixed[sel]:
        if x>=287:bd[sel]=0;draw_cell(sel,dw,txt)
        elif x>=8:
            n=(x-8)//31+1
            if 1<=n<=9:
                bd[sel]=n;draw_cell(sel,dw,txt)
                if bd==sol:dw.draw_rect(40,418,240,42,0x07E0);txt("SOLVED!",104,431,2,0x0000)
