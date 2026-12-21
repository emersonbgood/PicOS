import time as T,random,__main__
IS_GAME=True
APP_NAME,ICON_IMAGE="PICODASH","icon_pico_dash.txt"
desc="Jump over spikes and beat your high score in this fast arcade runner!"
DD=__main__.get_data_dir("pico_dash")
st,py,vy,sx,sc,hi,lt="MENU",290,0,320,0,0,0

def l_hi():
    global hi
    try:
        with open(DD+"/hi.txt")as f:hi=int(f.read().strip())
    except:hi=0

def s_hi():
    try:
        with open(DD+"/hi.txt","w")as f:f.write(str(hi))
    except:pass

def draw_menu(dw,txt):
    dw.draw_rect(0,55,320,425,0x0010);txt("PICO DASH",68,110,3,0x07E0)
    txt(f"BEST: {hi}",105,165,2,0xFFE0)
    dw.draw_rect(80,230,160,54,0x07E0);txt("START",120,248,2,0)
    txt("TAP ANYWHERE TO JUMP",20,330,2,0x07FF)

def load_ui(dw,txt):
    global st
    st="MENU";l_hi();draw_menu(dw,txt)

def handle_touch(x,y,dw,txt):
    global st,py,vy,sx,sc,lt
    if st=="MENU"and 80<=x<=240 and 230<=y<=284:
        st,py,vy,sx,sc,lt="PLAY",290,0,320,0,T.ticks_ms()
        dw.draw_rect(0,55,320,425,0x0010);dw.draw_rect(0,320,320,160,0x2104)
    elif st=="PLAY"and py>=288:vy=-16
    elif st=="DEAD"and 80<=x<=240 and 270<=y<=320:
        st,py,vy,sx,sc,lt="PLAY",290,0,320,0,T.ticks_ms()
        dw.draw_rect(0,55,320,425,0x0010);dw.draw_rect(0,320,320,160,0x2104)

def update(dw,txt):
    global st,py,vy,sx,sc,hi,lt
    if st!="PLAY"or T.ticks_diff(T.ticks_ms(),lt)<30:return
    lt=T.ticks_ms()
    dw.draw_rect(50,int(py),30,30,0x0010);dw.draw_rect(int(sx),295,24,25,0x0010)
    py+=vy;vy+=2
    if py>=290:py,vy=290,0
    sx-=9
    if sx<-24:
        sx=320+random.randint(0,80);sc+=1
        if sc>hi:hi=sc;s_hi()
        dw.draw_rect(10,65,300,24,0x0010);txt(f"SCORE:{sc}  BEST:{hi}",16,68,2,0xFFFF)
    dw.draw_rect(50,int(py),30,30,0xFFE0);dw.draw_rect(int(sx),295,24,25,0xF800)
    if 50<sx+20 and 76>sx and py+26>295:
        st="DEAD";dw.draw_rect(40,140,240,200,0x2104);txt("GAME OVER",88,165,2,0xF800)
        txt(f"SCORE: {sc}",96,205,2,0xFFFF);dw.draw_rect(80,270,160,50,0x07E0);txt("RETRY",120,287,2,0)
