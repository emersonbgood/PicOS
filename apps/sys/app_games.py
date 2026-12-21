import __main__
APP_NAME,ICON_IMAGE,ICON_COLOR="GAMES","icon_games.txt",0x781F
BG,WH,BL,PL,DK,MT=0xF7BE,0xFFFF,0x03DF,0xEF7D,0x18E3,0x7BEF
COLS=[0x07E0,0xFD20,0x781F,0x03DF,0xF800,0x07FF]
games,s_idx=[],0

def ref():
    global games,s_idx
    s_idx=0
    games=sorted([(k,v)for k,v in __main__.active_plugins.items()if getattr(v,'IS_GAME',False)])

def d_ui(dw,txt):
    dw.draw_rect(0,55,320,425,BG);txt("Games",16,62,3,DK)
    dw.draw_rect(206,60,98,30,BL);txt("STORE >",212,67,2,WH)
    if not games:
        dw.draw_rect(16,108,288,110,WH);txt("NO GAMES YET",58,140,2,MT)
        txt("Tap STORE > to get!",26,170,1,BL);return
    for i,(mn,mod)in enumerate(games[s_idx:s_idx+5]):
        ry=102+i*60;dw.draw_rect(16,ry,288,52,WH)
        nm=getattr(mod,'APP_NAME',mn[4:].upper())[:9]
        dw.draw_rect(24,ry+6,40,40,getattr(mod,'ICON_COLOR',COLS[(s_idx+i)%6]))
        txt(nm[0],37,ry+18,2,WH);txt(nm,74,ry+18,2,DK)
        dw.draw_rect(220,ry+12,76,28,PL);txt("PLAY",226,ry+19,2,BL)
    if s_idx>0:dw.draw_rect(16,426,84,42,PL);txt("UP",42,439,2,BL)
    if s_idx+5<len(games):dw.draw_rect(220,426,84,42,PL);txt("DOWN",230,439,2,BL)

def load_ui(dw,txt):ref();d_ui(dw,txt)

def launch(mn,mod,dw,txt):
    __main__.scr=__main__.last_scr=mn
    dw.draw_rect(0,0,320,480,0);__main__.bar(getattr(mod,'APP_NAME',"GAME"))
    __main__.call_app(mod,'load_ui',dw,txt)

def handle_touch(x,y,dw,txt):
    global s_idx
    if 60<=y<=90 and 206<=x<=304:
        if"app_store"in __main__.active_plugins:launch("app_store",__main__.active_plugins["app_store"],dw,txt)
        return
    if 426<=y<=468:
        if 16<=x<=100 and s_idx>0:s_idx=max(0,s_idx-5);d_ui(dw,txt)
        elif 220<=x<=304 and s_idx+5<len(games):s_idx+=5;d_ui(dw,txt)
        return
    if 102<=y<=402 and 16<=x<=304:
        r=(y-102)//60
        if 0<=r<5 and s_idx+r<len(games):
            mn,mod=games[s_idx+r];launch(mn,mod,dw,txt)
