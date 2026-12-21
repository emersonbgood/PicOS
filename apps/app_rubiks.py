import random
APP_NAME,ICON_IMAGE,ICON_COLOR,IS_GAME="SORT","icon_sort.txt",0x781F,True
desc="Slide uniquely colored tiles into order on a 3x3, 4x4, or 5x5 board!"
N,bd,cols,moves=3,[],[],0

def mk_cols(cnt):
    res=[]
    for i in range(cnt):
        h=(i*6)/cnt;x=1-abs(h%2-1)
        r,g,b=[(1,x,0),(x,1,0),(0,1,x),(0,x,1),(x,0,1),(1,0,x)][int(h)%6]
        res.append(((int(r*28+3)&31)<<11)|((int(g*56+7)&63)<<5)|(int(b*28+3)&31))
    return res

def draw_cell(idx,dw):
    sz=270//N;r,c=idx//N,idx%N;x,y=25+c*sz,115+r*sz;v=bd[idx]
    dw.draw_rect(x+2,y+2,sz-4,sz-4,0 if v==0 else cols[v-1])

def new_game(n,dw,txt):
    global N,bd,cols,moves
    N,moves=n,0;cols=mk_cols(N*N-1);bd=list(range(1,N*N))+[0]
    for _ in range(N*N*30):
        z=bd.index(0);zr,zc=z//N,z%N;nb=[]
        if zr>0:nb.append(z-N)
        if zr<N-1:nb.append(z+N)
        if zc>0:nb.append(z-1)
        if zc<N-1:nb.append(z+1)
        sw=random.choice(nb);bd[z],bd[sw]=bd[sw],bd[z]
    dw.draw_rect(0,55,320,425,0x1082)
    for i,sz in enumerate([3,4,5]):
        bx=25+i*92;dw.draw_rect(bx,65,84,34,0x03DF if N==sz else 0x39E7);txt(f"{sz}x{sz}",bx+18,74,2,0xFFFF)
    dw.draw_rect(25,115,270,270,0)
    for i in range(N*N):draw_cell(i,dw)
    txt("MOVES: 0",25,405,2,0xFFFF)

def load_ui(dw,txt):new_game(N,dw,txt)

def handle_touch(x,y,dw,txt):
    global moves
    if 65<=y<=99:
        for i,sz in enumerate([3,4,5]):
            if 25+i*92<=x<=109+i*92:new_game(sz,dw,txt);return
    if 115<=y<=385 and 25<=x<=295:
        sz=270//N;c,r=(x-25)//sz,(y-115)//sz
        if 0<=r<N and 0<=c<N:
            idx=r*N+c;z=bd.index(0);zr,zc=z//N,z%N
            if idx!=z and abs(r-zr)+abs(c-zc)==1:
                bd[z],bd[idx]=bd[idx],0;moves+=1
                draw_cell(idx,dw);draw_cell(z,dw)
                dw.draw_rect(20,400,285,35,0x1082)
                if bd==list(range(1,N*N))+[0]:txt(f"SOLVED IN {moves}!",25,405,2,0x07E0)
                else:txt(f"MOVES: {moves}",25,405,2,0xFFFF)
