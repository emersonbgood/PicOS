import os,machine,__main__
APP_NAME,ICON_COLOR="FILES",0xFD20
LOCK={"main.py","waveshare.py","sdcard.py","font.py","boot.py","icons","lib","apps","store.txt","secrets.py","ota_updater.py","ota_state.txt","manifest.txt"}
cwd,items,s_idx,sd_on,vf,vp,fls,fsc,msg="/",[],0,False,None,"",[],0,""

def m_sd():
    global sd_on
    if sd_on:return True
    try:
        import sdcard;machine.Pin(9,machine.Pin.OUT,value=1)
        spi=machine.SPI(1,baudrate=10000000,polarity=0,phase=0,sck=machine.Pin(10),mosi=machine.Pin(11),miso=machine.Pin(12))
        os.mount(sdcard.SDCard(spi,machine.Pin(0,machine.Pin.OUT,value=1)),"/sd");sd_on=True
    except:sd_on=False
    finally:machine.SPI(1,baudrate=20000000,polarity=0,phase=0,sck=machine.Pin(10),mosi=machine.Pin(11),miso=machine.Pin(12))
    return sd_on

def is_d(p):
    try:return(os.stat(p)[0]&0x4000)!=0
    except:return False

def ref():
    global items,s_idx,msg
    items,s_idx=[],0
    if cwd!="/":items.append(("..",True))
    if cwd=="/"and sd_on:items.append(("sd (SD CARD)",True))
    try:
        ds,fs=[],[]
        for n in sorted(os.listdir(cwd)):
            if cwd=="/"and(n=="sd"or n in LOCK or n.startswith("app_")or n.startswith("icon_")):continue
            fp=("/"+n)if cwd=="/"else(cwd+"/"+n)
            (ds if is_d(fp)else fs).append((n,is_d(fp)))
        items.extend(ds);items.extend(fs)
    except:msg="READ ERR"

def d_lst(dw,txt):
    dw.draw_rect(0,55,320,425,0);dw.draw_rect(5,60,215,30,0x2104)
    txt(cwd if len(cwd)<=13 else"..."+cwd[-10:],10,67,2,0x07FF)
    dw.draw_rect(225,60,90,30,0x07E0 if sd_on else 0x5AEB);txt("SD:ON"if sd_on else"MOUNT",232,67,2,0 if sd_on else 0xFFFF)
    for i,(n,fd)in enumerate(items[s_idx:s_idx+7]):
        y=100+i*44;dw.draw_rect(5,y,310,38,0x18E3);dw.draw_rect(10,y+6,26,26,0xFFE0 if fd else 0x07FF)
        txt("D"if fd else"F",16,y+11,2,0);txt(n[:14],45,y+11,2,0xFFFF)
        if n not in("..","sd (SD CARD)"):dw.draw_rect(275,y+4,35,30,0xF800);txt("X",285,y+11,2,0xFFFF)
    dw.draw_rect(5,420,90,50,0x5AEB if s_idx>0 else 0x2104);txt("UP",35,437,2,0xFFFF)
    if msg:txt(msg[:9],105,437,2,0xFFE0)
    dw.draw_rect(225,420,90,50,0x5AEB if s_idx+7<len(items)else 0x2104);txt("DOWN",238,437,2,0xFFFF)

def d_vw(dw,txt):
    dw.draw_rect(0,55,320,425,0);dw.draw_rect(5,60,145,30,0x2104);txt(vf[:9],10,67,2,0xFFE0)
    dw.draw_rect(155,60,75,30,0xFD20);txt("EDIT",161,67,2,0xFFFF);dw.draw_rect(235,60,80,30,0xF800);txt("CLOSE",238,67,2,0xFFFF)
    dw.draw_rect(5,95,310,315,0x1082)
    for i,l in enumerate(fls[fsc:fsc+14]):txt(l[:18],12,102+i*21,2,0xFFFF)
    dw.draw_rect(5,420,145,50,0x5AEB if fsc>0 else 0x2104);txt("PREV PG",25,437,2,0xFFFF)
    dw.draw_rect(170,420,145,50,0x5AEB if fsc+14<len(fls)else 0x2104);txt("NEXT PG",190,437,2,0xFFFF)

def o_fl(p,dw,txt):
    global vf,vp,fls,fsc
    vp,vf,fls,fsc=p,p.split("/")[-1],[],0
    try:
        with open(p,"rb")as f:raw=f.read(2048)
        for l in raw.decode("utf-8","ignore").split("\n"):
            l=l.replace("\r","")
            if not l:fls.append("")
            else:
                for i in range(0,len(l),18):fls.append(l[i:i+18])
    except:fls=["CANNOT READ FILE"]
    d_vw(dw,txt)

def load_ui(dw,txt):
    global cwd,vf,msg
    cwd,vf,msg="/",None,"";m_sd();ref();d_lst(dw,txt)

def handle_touch(x,y,dw,txt):
    global cwd,s_idx,vf,fsc,msg,sd_on
    msg=""
    if vf:
        if 155<=x<=230 and 60<=y<=90:
            try:
                if"app_notes"not in __main__.active_plugins:__main__.active_plugins["app_notes"]=__import__("app_notes")
                m=__main__.active_plugins["app_notes"];__main__.scr=__main__.last_scr="app_notes"
                dw.draw_rect(0,0,320,480,0);__main__.bar("NOTES");m.open_external(vp,dw,txt)
            except:pass
        elif 235<=x<=315 and 60<=y<=90:vf=None;d_lst(dw,txt)
        elif 5<=x<=150 and 420<=y<=470 and fsc>0:fsc=max(0,fsc-14);d_vw(dw,txt)
        elif 170<=x<=315 and 420<=y<=470 and fsc+14<len(fls):fsc+=14;d_vw(dw,txt)
        return None
    if 225<=x<=315 and 60<=y<=90:
        if sd_on:
            try:os.umount("/sd")
            except:pass
            sd_on=False
            if cwd.startswith("/sd"):cwd="/"
            msg="SD EJECT"
        else:msg="SD OK!"if m_sd()else"NO SD!"
        ref();d_lst(dw,txt);return None
    if 5<=x<=95 and 420<=y<=470 and s_idx>0:s_idx=max(0,s_idx-7);d_lst(dw,txt);return None
    if 225<=x<=315 and 420<=y<=470 and s_idx+7<len(items):s_idx+=7;d_lst(dw,txt);return None
    if 100<=y<=408:
        r=(y-100)//44
        if 0<=r<7 and s_idx+r<len(items):
            n,fd=items[s_idx+r]
            if 275<=x<=310 and n not in("..","sd (SD CARD)"):
                tg=("/"+n)if cwd=="/"else(cwd+"/"+n)
                def _d(t=tg,f=fd):
                    global msg
                    try:os.rmdir(t)if f else os.remove(t);msg="DELETED"
                    except:msg="NOT EMPTY"
                    ref()
                __main__.confirm_delete(n,_d,lambda:d_lst(dw,txt));return None
            if n=="..":cwd="/".join(cwd.rstrip("/").split("/")[:-1])or"/";ref();d_lst(dw,txt)
            elif n=="sd (SD CARD)":cwd="/sd";ref();d_lst(dw,txt)
            elif fd:cwd=("/"+n)if cwd=="/"else(cwd+"/"+n);ref();d_lst(dw,txt)
            else:o_fl(("/"+n)if cwd=="/"else(cwd+"/"+n),dw,txt)
    return None
