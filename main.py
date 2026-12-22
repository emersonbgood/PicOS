import sys,machine as M,time as T,os,waveshare as V,gc,framebuf,struct,_thread
W=cc=t_act=ota_ok=ota_ready=False
use_24h=True
scr,last_scr,pin,page,x,y,gx,gy="WALLPAPER","NONE","",0,0,0,0,0
active_plugins,cb_yes,cb_rd={},None,None
t_last,last_min=T.ticks_ms(),""
_ico_cache={}
for _d in("/apps","/apps/sys","/apps/data","/icons","/photos"):
    try:os.mkdir(_d)
    except:pass
for _p in("/apps","/apps/sys"):
    if _p not in sys.path:sys.path.insert(0,_p)

w,SYS_PIN,INIT_BL,wp_id,cb_mode,lock_sec=None,"1234",500,0,0,20
try:
    import network,secrets
    SYS_PIN=str(getattr(secrets,"PIN","1234"))
    INIT_BL=int(getattr(secrets,"BL",500))
    wp_id=int(getattr(secrets,"WP",0))
    cb_mode=int(getattr(secrets,"CB",0))
    lock_sec=int(getattr(secrets,"LK",20))
    w=network.WLAN(network.STA_IF);w.active(True)
    sw=getattr(secrets,"WIFI",{})
    if sw:
        k=next(iter(sw))
        w.connect(k,sw[k])
except:pass

rtc=M.RTC()
try:
    if rtc.datetime()[0]<2026:rtc.datetime((2026,12,6,6,21,0,0,0))
except:pass

hl="--headless"in sys.argv
d,t=V.lcd_st7796(),V.touch_ft6336u()
if not hl:
    d.lcd_init()
    (getattr(d,"set_bl_pwm",None)or getattr(d,"bl_ctrl",lambda v:None))(INIT_BL)

_cap=None

class DW:
    def draw_rect(s,x,y,w,h,c):rect(x,y,w,h,c)
    def draw_square(s,x,y,z,c):rect(x,y,z,z,c)

dw=DW()
_fb=framebuf.FrameBuffer(bytearray(8),8,8,framebuf.MONO_HLSB)
_gbg=[0]*96
def rect(x,y,w,h,c):
    if cb_mode==1:
        g=(((c>>11)&31)*2+((c>>5)&63)+(c&31)*2)//4;c=((g>>1)<<11)|(g<<5)|(g>>1)
    elif cb_mode==2 and c not in(0,0xFFFF):
        c=0xFFFF if(((c>>11)&31)+((c>>5)&63)//2+(c&31))>45 else 0
    if w>=8 and h>=8:
        c0,c1=max(0,x//40),min(7,(x+w-1)//40)
        r0,r1=max(0,y//40),min(11,(y+h-1)//40)
        for r in range(r0,r1+1):
            ro=r*8
            for col in range(c0,c1+1):_gbg[ro+col]=c
    d.draw_rect(x,y,w,h,c)
    if _cap is not None and len(_cap)<280 and(w>1 or h>1):_cap.append((x,y,w,h,c))

_tbuf=bytearray(32*32*2)
def txt(s,x,y,z=2,c=0xFFFF,bg=None):
    if z>4:z=4
    if cb_mode==1:
        g=(((c>>11)&31)*2+((c>>5)&63)+(c&31)*2)//4;c=((g>>1)<<11)|(g<<5)|(g>>1)
    elif cb_mode==2 and c not in(0,0xFFFF):
        c=0xFFFF if(((c>>11)&31)+((c>>5)&63)//2+(c&31))>45 else 0
    w_px=8*z;sz=w_px*w_px*2
    fhi,flo=(c>>8)&0xFF,c&0xFF
    for i,ch in enumerate(str(s)):
        _fb.fill(0);_fb.text(ch,0,0,1);cx=x+i*w_px
        if cx+w_px>320 or y+w_px>480:break
        cb=bg if bg is not None else _gbg[min(11,max(0,(y+4*z)//40))*8+min(7,max(0,(cx+4*z)//40))]
        bhi,blo=(cb>>8)&0xFF,cb&0xFF
        p=0
        for r in range(8):
            for _ in range(z):
                for k in range(8):
                    on=_fb.pixel(k,r)
                    for _ in range(z):
                        _tbuf[p],_tbuf[p+1]=(fhi,flo)if on else(bhi,blo);p+=2
        d.set_windows(cx,y,cx+w_px-1,y+w_px-1)
        d.write_data(memoryview(_tbuf)[:sz])

N=[["1","2","3"],["4","5","6"],["7","8","9"],["CLR","0","OK"]]
WPS=[
    ((0,0,10),(31,15,31)),((0,10,31),(0,63,31)),((31,0,15),(31,45,0)),((0,35,15),(0,63,10)),
    ((18,0,31),(31,10,20)),((31,20,0),(31,55,5)),((2,5,15),(10,25,31)),((25,0,5),(5,0,15)),
    ((0,40,25),(20,63,15)),((15,15,20),(28,28,31)),((31,5,25),(10,20,31)),((5,25,5),(25,55,0)),
    ((20,10,0),(31,40,15))
]

def rrect(x,y,w,h,c):
    rect(x+4,y,w-8,h,c);rect(x,y+4,w,h-8,c);rect(x+2,y+1,w-4,h-2,c);rect(x+1,y+2,w-2,h-4,c)

def get_data_dir(a):
    p="/apps/data/"+a.lower()
    try:os.mkdir(p)
    except:pass
    return p

def call_app(m,fn_n,*a):
    fn=getattr(m,fn_n,None)
    if not fn:return None
    for n in range(len(a)+4):
        try:return fn(*(a[:n]if n<=len(a)else a+(0,)*(n-len(a))))
        except TypeError as e:
            if not(str(e).startswith("function takes")and f"but {n} were given"in str(e)):raise e

def confirm_delete(nm,yes,rd):
    global cb_yes,cb_rd
    cb_yes,cb_rd=yes,rd
    rrect(30,145,260,175,0x2104);rect(34,149,252,167,0xFFFF)
    txt("Delete Item?",64,162,2,0x18E3);lbl=nm[:14];txt(lbl,160-len(lbl)*8,192,2,0x7BEF)
    txt("Cannot be undone",38,216,1,0xF800)
    rrect(44,252,108,42,0xEF7D);txt("CANCEL",50,265,2,0x18E3)
    rrect(168,252,108,42,0xF800);txt("DELETE",174,265,2,0xFFFF)

def scan_apps():
    global active_plugins
    active_plugins={}
    for fd in("/apps/sys","/apps"):
        try:
            for fn in sorted(os.listdir(fd)):
                if fn.startswith("app_")and fn.endswith(".py"):
                    try:active_plugins[fn[:-3]]=__import__(fn[:-3])
                    except Exception as e:print("Err:",fn,e)
        except:pass

def get_time():
    h,m=rtc.datetime()[4:6]
    if not use_24h:h=h%12 or 12
    return f"{h:02d}:{m:02d}"

def bar(tl="PICO OS",clr=True):
    global W
    try:W=w.isconnected()if w else False
    except:W=False
    rect(0,0,320,20,0x5AEB);txt(get_time(),5,2,2,0xFFFF);txt("WIFI"if W else"2W",240,2,2,0x07E0)
    txt("UPD"if ota_ready else("WIFI"if W else"2W"),240,2,2,0xFFE0 if ota_ready else 0x07E0)
    if scr not in("HOME","LOCK","WALLPAPER"):rect(5,25,40,25,0xF800);txt("<",18,30,2,0xFFFF);txt(tl,60,30,2,0x07FF)
    elif tl:
        if clr:rect(0,20,320,32,0)
        txt(f"{tl} P.{page+1}"if scr=="HOME"else tl,15,30,2,0xFFE0)

def draw_wp():
    if last_scr in("HOME","WALLPAPER"):return
    _ico_cache.clear()
    (r1,g1,b1),(r2,g2,b2)=WPS[wp_id%len(WPS)]
    for r in range(0,480,12):
        f=r/480;rect(0,r,320,12,((int(r1+(r2-r1)*f)&31)<<11)|((int(g1+(g2-g1)*f)&63)<<5)|(int(b1+(b2-b1)*f)&31))

_ico_cache={}

def draw_ico(fn,kx,ky):
    try:
        key=(fn,ky,wp_id)
        buf=_ico_cache.get(key)
        if buf is None:
            buf=bytearray(7200)
            bpath="/icons/"+fn[:-4]+f"_{ky}_{wp_id}.bin"
            try:
                with open(bpath,"rb")as bf:bf.readinto(buf)
            except:
                with open("/icons/"+fn,"r")as f:ls=f.readlines()
                if not ls:return False
                h=ls[0].strip().lower();gw=int(h.split("x")[0])if"x"in h else 15;pl=ls[1:]if"x"in h else ls;sc=60//gw
                (r1,g1,b1),(r2,g2,b2)=WPS[wp_id%len(WPS)];f=(ky+30)/480
                bg=((int(r1+(r2-r1)*f)&31)<<11)|((int(g1+(g2-g1)*f)&63)<<5)|(int(b1+(b2-b1)*f)&31)
                bhi,blo=(bg>>8)&0xFF,bg&0xFF
                for i in range(0,7200,2):buf[i],buf[i+1]=bhi,blo
                for r,ln in enumerate(pl[:gw]):
                    ln=ln.strip()
                    for c in range(0,min(len(ln),gw*4),4):
                        hx=ln[c:c+4].upper()
                        if len(hx)<4 or hx=="F000":continue
                        rgb=int(hx,16);rv,gv,bv=(rgb>>8)&15,(rgb>>4)&15,rgb&15
                        col=(((rv<<1)|(rv>>3))<<11)|(((gv<<2)|(gv>>2))<<5)|((bv<<1)|(bv>>3))
                        hi,lo=(col>>8)&0xFF,col&0xFF;x0,y0=(c//4)*sc,r*sc
                        for dy in range(sc):
                            ro=((y0+dy)*60+x0)*2
                            for dx in range(sc):buf[ro+dx*2],buf[ro+dx*2+1]=hi,lo
                try:
                    with open(bpath,"wb")as bf:bf.write(buf)
                except:pass
            if len(_ico_cache)<8:_ico_cache[key]=buf
        d.set_windows(kx,ky,kx+59,ky+59);d.write_data(buf)
        return True
    except:return False

def l_wallpaper():
    global last_scr,last_min
    draw_wp();bar("");last_min=get_time();txt(last_min,80,180,4,0xFFFF);txt("SWIPE UP TO UNLOCK",15,430,2,0x07FF);last_scr="WALLPAPER"

def l_lock():
    global pin,last_scr
    last_scr="NONE";draw_wp();bar("");pin="";txt("ENTER PASSCODE",50,45,2,0xFFFF);rrect(60,78,200,36,0x2104)
    for r,row in enumerate(N):
        for c,v in enumerate(row):kx,ky=50+c*80,130+r*60;rrect(kx,ky,60,48,0x39E7);txt(v,kx+(15 if len(v)>1 else 22),ky+16,2,0xFFFF)
    last_scr="LOCK"

def l_home():
    global last_scr
    draw_wp();bar("HOME",False);apps=sorted([(k,v)for k,v in active_plugins.items()if not getattr(v,'IS_GAME',False)])
    for i in range(min(4,len(apps)-page*4)):
        mn,mod=apps[page*4+i];kx,ky=55+(i%2)*150,90+(i//2)*120;img=getattr(mod,'ICON_IMAGE','')
        if not img or not draw_ico(img,kx,ky):rrect(kx,ky,60,60,getattr(mod,'ICON_COLOR',0x2104))
        lb=getattr(mod,'APP_NAME',"APP")[:8];txt(lb,kx+max(0,(60-len(lb)*16)//2),ky+70,2,0xFFFF)
    last_scr="HOME"

def take_scrot():
    global _cap,last_scr
    _cap=[];last_scr="NONE"
    if scr=="WALLPAPER":l_wallpaper()
    elif scr=="LOCK":l_lock()
    elif scr=="HOME":l_home()
    elif scr in active_plugins:
        mod=active_plugins[scr];d.lcd_fill(0);bar(getattr(mod,'APP_NAME',"APP"));call_app(mod,'load_ui',dw,txt)
    try:
        with open(f"/photos/shot_{T.ticks_ms()}.pic","wb")as f:
            f.write(b"PIC1")
            for op in _cap:f.write(struct.pack("<HHHHH",*op))
    except:pass
    _cap=None;d.lcd_fill(0xFFFF);T.sleep_ms(60);last_scr="NONE"
    if scr=="WALLPAPER":l_wallpaper()
    elif scr=="LOCK":l_lock()
    elif scr=="HOME":l_home()
    elif scr in active_plugins:
        mod=active_plugins[scr];d.lcd_fill(0);bar(getattr(mod,'APP_NAME',"APP"));call_app(mod,'load_ui',dw,txt)

scan_apps();l_wallpaper()
def _bg_ota():
    global ota_ready
    try:
        import ota_updater
        if ota_updater.check_and_update():
            ota_ready=True
    except:
        pass

while True:
    ct=get_time()
    if not ota_ok and w:
        try:
            if w.isconnected():
                ota_ok=W=True
                _thread.start_new_thread(_bg_ota,())
        except:
            ota_ok=True
    if scr=="WALLPAPER"and ct!=last_min:rect(80,180,165,36,0);txt(ct,80,180,4,0xFFFF);last_min=ct
    elif scr=="HOME"and ct!=last_min:bar("HOME",True);last_min=ct
    if T.ticks_diff(T.ticks_ms(),t_last)>20000 and scr!="WALLPAPER":scr,last_scr,cc="WALLPAPER","NONE",False;l_wallpaper()
    t.read_touch_data();cds=t.get_touch_xy()
    if cds:
        t_last=T.ticks_ms();x,y=cds[0]['x'],cds[0]['y']
        if not t_act:
            gx,gy,t_act=x,y,True
            if cb_yes:
                if 252<=y<=294 and(44<=x<=152 or 168<=x<=276):
                    cb,rd,cb_yes,cb_rd=cb_yes,cb_rd,None,None
                    if x>=168:cb()
                    if rd:rd()
            elif cc:
                if 50<=x<=160 and 240<=y<=290:cc,last_scr=False,"NONE";l_home()if scr not in("LOCK","WALLPAPER")else(l_wallpaper()if scr=="WALLPAPER"else l_lock())
                elif 170<=x<=270 and 240<=y<=290:M.reset()
            elif scr not in("HOME","LOCK","WALLPAPER"):
                if(5<=x<=45 and 25<=y<=50)or call_app(active_plugins[scr],'handle_touch',x,y,dw,txt)=="HOME":scr="HOME";l_home()
            elif scr=="LOCK":
                if 130<=y<=370 and 50<=x<=270:
                    r,c=(y-130)//60,(x-50)//80
                    if 0<=r<4 and 0<=c<3:
                        v=N[r][c]
                        if v=="CLR":pin=""
                        elif v=="OK":
                            if pin==SYS_PIN:scr="HOME";l_home()
                            else:pin="";txt("ERROR",110,45,2,0xF800);T.sleep_ms(500);l_lock()
                        elif len(pin)<4:pin+=v
                        if scr=="LOCK":rrect(60,78,200,36,0x2104);txt("*"*len(pin),130,88,2,0xFFFF)
            elif scr=="HOME":
                apps=sorted([(k,v)for k,v in active_plugins.items()if not getattr(v,'IS_GAME',False)])

                for i in range(min(4,len(apps)-page*4)):
                    mn,mod=apps[page*4+i];kx,ky=55+(i%2)*150,90+(i//2)*120
                    if kx<=x<=kx+60 and ky<=y<=ky+60:scr=last_scr=mn;d.lcd_fill(0);bar(getattr(mod,'APP_NAME',"APP"));call_app(mod,'load_ui',dw,txt);break
        elif scr in active_plugins:
            call_app(active_plugins[scr],'handle_drag',x,y,dw,txt)
    elif t_act:
        t_act=False
        if scr=="WALLPAPER"and gy-y>35:scr="LOCK";l_lock()
        elif gx<70 and gy>410 and x-gx>50:take_scrot()
        elif gx>240 and gy<80 and(gx-x>50 or y-gy>50):
            cc=True;rrect(40,40,240,320,0x2104);txt("CONTROL CENTER",75,60,2,0x07FF)
            rrect(50,240,105,50,0xF800);txt("CLOSE",80,255,2,0xFFFF);rrect(165,240,105,50,0xFD20);txt("REBOOT",190,255,2,0xFFFF)
        elif scr=="HOME"and 100<gy<380:
            if gx-x>60 and(page+1)*4<len(active_plugins):page+=1;last_scr="NONE";l_home()
            elif x-gx>60 and page>0:page-=1;last_scr="NONE";l_home()
        elif scr in active_plugins:
            mod=active_plugins[scr]
            if gy>440 and gy-y>55 and not getattr(mod,"DISABLE_HOME_SWIPE",False):
                scr="HOME";l_home()
            elif abs(x-gx)>35 or abs(y-gy)>35:
                call_app(mod,"handle_swipe",gx,gy,x,y,dw,txt)
    if scr in active_plugins:call_app(active_plugins[scr],"update",dw,txt)
    T.sleep_ms(15)
