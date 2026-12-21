import time as T,random,__main__
IS_GAME=True
APP_NAME,ICON_IMAGE="SNAKE","icon_snake.txt"
desc="Classic Snake with bottom-right D-pad controls and saved high scores."
DD=__main__.get_data_dir("snake")
sn,dr,nd,fd,sc,hi,dead,lt=[(7,7),(6,7),(5,7)],(1,0),(1,0),(11,7),0,0,False,0

def l_hi():
    global hi
    try:
        with open(DD+"/hi.txt")as f:hi=int(f.read().strip())
    except:hi=0

def draw_pad(dw,txt):
    dw.draw_rect(0,335,320,145,0x18E3)
    txt(f"SC:{sc}",12,355,2,0xFFFF);txt(f"HI:{hi}",12,385,2,0xFFE0)
    dw.draw_rect(12,422,95,38,0xF800);txt("RESET",20,433,2,0xFFFF)
    for bx,by,lb in[(225,342,"^"),(225,432,"v"),(180,387,"<"),(270,387,">")]:
        dw.draw_rect(bx,by,42,42,0x03DF);txt(lb,bx+13,by+13,2,0xFFFF)

def load_ui(dw,txt):
    global sn,dr,nd,fd,sc,dead,lt
    l_hi();sn,dr,nd,sc,dead,lt=[(7,7),(6,7),(5,7)],(1,0),(1,0),0,False,T.ticks_ms()
    fd=(random.randint(0,19),random.randint(0,16))
    dw.draw_rect(0,55,320,280,0);draw_pad(dw,txt)
    for x,y in sn:dw.draw_rect(x*16,58+y*16,15,15,0x07E0)
    dw.draw_rect(fd[0]*16,58+fd[1]*16,15,15,0xF800)

def handle_touch(x,y,dw,txt):
    global nd
    if 12<=x<=107 and 422<=y<=460:load_ui(dw,txt);return
    if 225<=x<=267 and 342<=y<=384 and dr!=(0,1):nd=(0,-1)
    elif 225<=x<=267 and 432<=y<=474 and dr!=(0,-1):nd=(0,1)
    elif 180<=x<=222 and 387<=y<=429 and dr!=(1,0):nd=(-1,0)
    elif 270<=x<=312 and 387<=y<=429 and dr!=(-1,0):nd=(1,0)

def update(dw,txt):
    global dr,fd,sc,hi,dead,lt
    if dead or T.ticks_diff(T.ticks_ms(),lt)<150:return
    lt=T.ticks_ms();dr=nd
    hx,hy=sn[0][0]+dr[0],sn[0][1]+dr[1]
    if hx<0 or hx>=20 or hy<0 or hy>=17 or(hx,hy)in sn:
        dead=True;txt("GAME OVER",88,180,2,0xF800);return
    sn.insert(0,(hx,hy));dw.draw_rect(hx*16,58+hy*16,15,15,0x07E0)
    if(hx,hy)==fd:
        sc+=1
        if sc>hi:
            hi=sc
            try:
                with open(DD+"/hi.txt","w")as f:f.write(str(hi))
            except:pass
        draw_pad(dw,txt)
        while fd in sn:fd=(random.randint(0,19),random.randint(0,16))
        dw.draw_rect(fd[0]*16,58+fd[1]*16,15,15,0xF800)
    else:
        tx,ty=sn.pop();dw.draw_rect(tx*16,58+ty*16,15,15,0)
