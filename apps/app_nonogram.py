import random
APP_NAME,ICON_IMAGE,ICON_COLOR,IS_GAME="NONOGRAM","icon_nonogram.txt",0x03DF,True
desc="Use row and column number clues to reveal the hidden 6x6 picture!"
sol,usr,prev=[0]*36,[0]*36,[-1]*36

def clues_for(line):
    out,c=[],0
    for v in line:
        if v:c+=1
        elif c:out.append(c);c=0
    if c:out.append(c)
    return out or[0]

def new_puz():
    global sol,usr,prev
    sol=[1 if random.random()<0.55 else 0 for _ in range(36)]
    if sum(sol)<8:sol[0]=sol[7]=sol[14]=sol[21]=sol[28]=sol[35]=1
    usr=[0]*36;prev=[-1]*36

def draw_diff(dw,txt):
    for idx in range(36):
        v=usr[idx]
        if v!=prev[idx]:
            prev[idx]=v
            r,c=idx//6,idx%6;x,y=96+c*35,140+r*35
            dw.draw_rect(x,y,32,32,0x03DF if v==1 else 0xFFFF)
            if v==2:txt("X",x+9,y+8,2,0xF800)

def load_ui(dw,txt):
    new_puz();dw.draw_rect(0,55,320,425,0x18E3);txt("Nonogram",16,62,2,0xFFFF)
    dw.draw_rect(224,58,86,28,0x03DF);txt("NEW",244,65,2,0xFFFF)
    for c in range(6):
        cl=clues_for([sol[r*6+c]for r in range(6)])
        for k,n in enumerate(cl[-3:]):txt(str(n),104+c*35,92+k*15,1,0xFFE0)
    for r in range(6):
        cl=clues_for(sol[r*6:r*6+6])
        txt(" ".join(str(n)for n in cl[-3:]),14,150+r*35,1,0x07FF)
    draw_diff(dw,txt);txt("TAP: FILL / X / CLR",16,372,2,0xDEFB)

def handle_touch(x,y,dw,txt):
    if 58<=y<=86 and 224<=x<=310:load_ui(dw,txt);return
    if 140<=y<=350 and 96<=x<=306:
        c,r=(x-96)//35,(y-140)//35
        if 0<=r<6 and 0<=c<6:
            idx=r*6+c;usr[idx]=(usr[idx]+1)%3;draw_diff(dw,txt)
            if[1 if v==1 else 0 for v in usr]==sol:
                dw.draw_rect(16,405,288,44,0x07E0);txt("PICTURE SOLVED!",36,419,2,0x0000)
