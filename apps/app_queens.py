import random
APP_NAME,ICON_IMAGE,ICON_COLOR,IS_GAME="QUEENS","icon_queens.txt",0xFD20,True
desc="Place 1 Queen in every row, column, and color region without touching!"
COLS=[0xF999,0x9F99,0x99FF,0xFFE0,0xF81F,0x07FF]
reg,usr,prev,q_cols=[0]*36,[0]*36,[None]*36,[]

def gen_queens():
    global reg,usr,prev,q_cols
    while True:
        cols=[];ok=True
        for r in range(6):
            cands=[c for c in range(6)if c not in cols and(not cols or abs(c-cols[-1])>1)]
            if not cands:ok=False;break
            cols.append(random.choice(cands))
        if ok:q_cols=cols;break
    reg=[-1]*36
    for r,c in enumerate(q_cols):reg[r*6+c]=r
        while-1 in reg:
        un=[i for i,v in enumerate(reg)if v==-1]
        for i in range(len(un)-1,0,-1):
            j=random.randint(0,i);un[i],un[j]=un[j],un[i]
        for idx in un:
            r,c=idx//6,idx%6;nbs=[]
            for dr,dc in[(-1,0),(1,0),(0,-1),(0,1)]:
                nr,nc=r+dr,c+dc
                if 0<=nr<6 and 0<=nc<6 and reg[nr*6+nc]>=0:nbs.append(reg[nr*6+nc])
            if nbs:reg[idx]=random.choice(nbs)

    usr=[0]*36;prev=[None]*36

def conflicts():
    qs=[i for i,v in enumerate(usr)if v==2];bad=set()
    for i in range(len(qs)):
        for j in range(i+1,len(qs)):
            a,b=qs[i],qs[j];ra,ca,rb,cb=a//6,a%6,b//6,b%6
            if ra==rb or ca==cb or reg[a]==reg[b]or(abs(ra-rb)<=1 and abs(ca-cb)<=1):
                bad.add(a);bad.add(b)
    return bad

def draw_diff(dw,txt):
    bad=conflicts()
    for idx in range(36):
        st=(usr[idx],idx in bad)
        if st!=prev[idx]:
            prev[idx]=st
            r,c=idx//6,idx%6;x,y=13+c*49,108+r*49
            dw.draw_rect(x,y,46,46,COLS[reg[idx]%6])
            if st[0]==1:txt("X",x+16,y+15,2,0x39E7)
            elif st[0]==2:txt("Q",x+16,y+15,2,0xF800 if st[1]else 0x0000)

def load_ui(dw,txt):
    gen_queens();dw.draw_rect(0,55,320,425,0x18E3);txt("Queens",16,66,2,0xFFFF)
    dw.draw_rect(224,62,86,30,0x03DF);txt("NEW",244,69,2,0xFFFF)
    dw.draw_rect(10,105,300,300,0x18E3);draw_diff(dw,txt);txt("TAP: X -> Q -> CLR",16,428,2,0xDEFB)

def handle_touch(x,y,dw,txt):
    if 62<=y<=92 and 224<=x<=310:load_ui(dw,txt);return
    if 108<=y<=402 and 13<=x<=307:
        c,r=(x-13)//49,(y-108)//49
        if 0<=r<6 and 0<=c<6:
            idx=r*6+c;usr[idx]=(usr[idx]+1)%3;draw_diff(dw,txt)
            if usr.count(2)==6 and not conflicts():
                dw.draw_rect(10,415,300,45,0x18E3);txt("QUEENS SOLVED!",36,428,2,0x07E0)
