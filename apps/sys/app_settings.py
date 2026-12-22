import __main__,network,machine,time,sys
APP_NAME,ICON_IMAGE,ICON_COLOR="CONFIG","icon_settings.txt",0x7BEF
BG,WH,BL,GN,RD,YL,DK,MT=0xF7BE,0xFFFF,0x03DF,0x07E0,0xF800,0xFD20,0x18E3,0x7BEF
RL,RU=["1234567890","qwertyuiop","asdfghjkl","zxcvbnm._-"],["!@#$%^&*()","QWERTYUIOP","ASDFGHJKL","ZXCVBNM+/="]
NUMS=[["1","2","3"],["4","5","6"],["7","8","9"],["CLR","0","OK"]]
pg,nets,ssid,pw,pin_b,caps,msg="MAIN",[],"","","",False,""
def lsec():
    d={"WIFI":{},"PIN":"1234","BL":500,"WP":0,"CB":0,"SV":False,"LK":20,"NGROK":""}
    try:
        if"secrets"in sys.modules:del sys.modules["secrets"]
        import secrets
        for k in d:
            if hasattr(secrets,k):d[k]=getattr(secrets,k)
        if hasattr(secrets,"SSID"):d["WIFI"][secrets.SSID]=secrets.PASS
    except:pass
    return d
def ssec(w=None,p=None,b=None):
    cw,cp,cb=lsec()
    if w is not None:cw=w
    if p is not None:cp=p
    if b is not None:cb=b
    try:
        with open("/secrets.py","w")as f:f.write(f"WIFI={repr(cw)}\nPIN={repr(cp)}\nBL={cb}\n")
    except:pass
def sbl(v):
    try:
        if hasattr(__main__.d,"set_bl_pwm"):__main__.d.set_bl_pwm(v)
        elif hasattr(__main__.d,"bl_ctrl"):__main__.d.bl_ctrl(v)
        else:machine.PWM(machine.Pin(15)).duty_u16(int(v*65.535))
    except:pass
def btn(dw,txt,x,y,w,h,bg,lb,fg=WH,z=2):
    dw.draw_rect(x,y,w,h,bg);txt(lb,x+max(4,(w-len(lb)*8*z)//2),y+(h-8*z)//2,z,fg)
def d_main(dw,txt):
    dw.draw_rect(0,55,320,425,BG);txt("Settings",16,60,3,DK)
    try:w=network.WLAN(network.STA_IF);cn=w.isconnected();ip=w.ifconfig()[0]if cn else"Not Connected"
    except:cn,ip=False,"No Radio"
    dw.draw_rect(16,94,288,48,WH);txt("Wi-Fi",24,100,2,DK);txt(ip[:18],24,122,1,GN if cn else MT);btn(dw,txt,222,103,72,30,BL,"JOIN")
    i24=getattr(__main__,"use_24h",True)
    dw.draw_rect(16,150,288,46,WH);txt("Time",24,165,2,DK)
    btn(dw,txt,100,158,60,30,BL if i24 else GN,"24H"if i24 else"12H");btn(dw,txt,166,158,60,30,0xEF7D,"+1H",BL);btn(dw,txt,232,158,62,30,0xEF7D,"+1M",BL)
    _,_,cbl=lsec();dw.draw_rect(16,204,288,46,WH);txt("Glow",24,219,2,DK)
    for i,(lb,v)in enumerate([("25",250),("50",500),("75",750),("MAX",1000)]):
        ac=abs(cbl-v)<130;btn(dw,txt,98+i*50,212,46,30,BL if ac else 0xEF7D,lb,WH if ac else DK)
    dw.draw_rect(16,258,288,46,WH);txt("Passcode",24,273,2,DK);btn(dw,txt,206,266,88,30,YL,"EDIT")
    dw.draw_rect(16,312,288,46,WH);txt("System",24,327,2,DK);btn(dw,txt,134,320,76,30,BL,"UPD");btn(dw,txt,216,320,78,30,RD,"BOOT")
    if msg:txt(msg[:18],20,372,2,BL)
def d_wifi(dw,txt):
    dw.draw_rect(0,55,320,425,BG);btn(dw,txt,16,60,88,28,0xEF7D,"< BACK",BL);btn(dw,txt,216,60,88,28,BL,"SCAN")
    sv,_,_=lsec()
    if not nets:dw.draw_rect(16,102,288,70,WH);txt("NO 2.4G NETWORKS",30,128,2,MT);return
    for i,s in enumerate(nets[:6]):
        ry=100+i*52;dw.draw_rect(16,ry,288,46,WH);txt(s[:12],24,ry+15,2,DK)
        if s in sv:btn(dw,txt,220,ry+9,76,28,GN,"SAVED",DK,1)
        else:txt(">",282,ry+15,2,BL)
prev_pw = ""

def r_pw(dw, txt, reset=False):
    global prev_pw
    if reset:
        dw.draw_rect(10, 96, 300, 38, WH)
        prev_pw = ""
    cur = pw[-16:] + "_"
    for i in range(17):
        cn = cur[i] if i < len(cur) else ""
        co = prev_pw[i] if i < len(prev_pw) else ""
        if cn != co:
            cx = 18 + i * 16
            dw.draw_rect(cx, 105, 16, 20, WH)
            if cn:
                txt(cn, cx, 107, 2, DK)
    prev_pw = cur
    dw.draw_rect(10, 138, 300, 26, BG)
    if msg:
        txt(msg[:18], 16, 142, 2, RD)

def d_pass(dw,txt):
    dw.draw_rect(0,55,320,425,BG);btn(dw,txt,10,60,82,28,0xEF7D,"< NETS",BL);txt(ssid[:12],102,67,2,DK);r_pw(dw,txt)
    for r,row in enumerate(RU if caps else RL):
        ky,ks=175+r*42,(320-len(row)*31)//2
        for c,ch in enumerate(row):btn(dw,txt,ks+c*31,ky,28,36,WH,ch,DK)
    btn(dw,txt,10,350,72,42,BL if caps else 0xEF7D,"CAPS",WH if caps else DK);btn(dw,txt,88,350,72,42,WH,"SPC",DK)
    btn(dw,txt,166,350,64,42,RD,"DEL");btn(dw,txt,236,350,74,42,GN,"JOIN",DK)
    if ssid in lsec()[0]:btn(dw,txt,90,405,140,34,RD,"FORGET NET")
def r_pin(dw,txt):dw.draw_rect(60,102,200,38,WH);txt("*"*len(pin_b)+"_"*(4-len(pin_b)),128,113,2,DK)
def d_pin(dw,txt):
    dw.draw_rect(0,55,320,425,BG);btn(dw,txt,16,60,88,28,0xEF7D,"< BACK",BL);txt("New 4-Digit PIN",112,67,2,DK);r_pin(dw,txt)
    for r,row in enumerate(NUMS):
        for c,v in enumerate(row):btn(dw,txt,50+c*80,160+r*62,60,50,GN if v=="OK"else(RD if v=="CLR"else WH),v,WH if v in("OK","CLR")else DK)
def conn_w(s,p,dw,txt):
    global pg,msg
    msg="Connecting...";r_pw(dw,txt)
    try:
        w=network.WLAN(network.STA_IF);w.active(True);w.disconnect();w.connect(s,p)
        for _ in range(16):
            if w.isconnected():break
            time.sleep_ms(500)
        if w.isconnected():sv,_,_=lsec();sv[s]=p;ssec(w=sv);__main__.W=True;__main__.bar("CONFIG");pg="MAIN";msg="Connected!";d_main(dw,txt)
        else:msg="Failed / Bad PW";r_pw(dw,txt)
    except:msg="Connect Error";r_pw(dw,txt)
def scan_w(dw,txt):
    global nets
    dw.draw_rect(0,55,320,425,BG);txt("Scanning Wi-Fi...",45,200,2,BL)
    try:
        w=network.WLAN(network.STA_IF);w.active(True);time.sleep_ms(800);sn=[]
        for n in w.scan():
            s=n[0].decode("utf-8","ignore").strip()
            if s and s not in sn:sn.append(s)
        nets=sn
    except:nets=[]
    d_wifi(dw,txt)
def load_ui(dw,txt):
    global pg,msg
    pg,msg="MAIN","";d_main(dw,txt)
def handle_touch(x,y,dw,txt):
    global pg,ssid,pw,pin_b,caps,msg
    rtc=machine.RTC()
    if pg=="MAIN":
        msg=""
        if 94<=y<=142 and x>=215:pg="WIFI";scan_w(dw,txt)
        elif 150<=y<=196:
            if 100<=x<=160:__main__.use_24h=not getattr(__main__,"use_24h",True);__main__.bar("CONFIG");d_main(dw,txt)
            elif 166<=x<=226:dt=list(rtc.datetime());dt[4]=(dt[4]+1)%24;rtc.datetime(tuple(dt));__main__.bar("CONFIG")
            elif 232<=x<=294:dt=list(rtc.datetime());dt[5]=(dt[5]+1)%60;rtc.datetime(tuple(dt));__main__.bar("CONFIG")
        elif 204<=y<=250 and x>=98:
            i=(x-98)//50
            if 0<=i<4:v=[250,500,750,1000][i];sbl(v);ssec(b=v);d_main(dw,txt)
        elif 258<=y<=304 and x>=200:pin_b="";pg="PIN";d_pin(dw,txt)
        elif 312<=y<=358:
            if 134<=x<=210:
                msg="Checking OTA...";d_main(dw,txt)
                try:
                    import ota_updater
                    if ota_updater.check_and_update():msg="Updated! Reboot";d_main(dw,txt);time.sleep_ms(600);machine.reset()
                    else:msg="Up to date!";d_main(dw,txt)
                except:msg="OTA failed";d_main(dw,txt)
            elif 216<=x<=294:machine.reset()
    elif pg=="WIFI":
        if 60<=y<=88:
            if 16<=x<=104:pg="MAIN";d_main(dw,txt)
            elif 216<=x<=304:scan_w(dw,txt)
        elif 100<=y<=412:
            r=(y-100)//52
            if 0<=r<min(6,len(nets)):
                ssid=nets[r];sv,_,_=lsec();pw=sv.get(ssid,"");caps=False;msg="";pg="PASS";d_pass(dw,txt)
                if ssid in sv:conn_w(ssid,pw,dw,txt)
    elif pg=="PASS":
        if 60<=y<=88 and 10<=x<=92:pg="WIFI";d_wifi(dw,txt)
        elif 175<=y<=343:
            r=(y-175)//42;rows=RU if caps else RL
            if 0<=r<len(rows):
                row=rows[r];c=(x-(320-len(row)*31)//2)//31
                if 0<=c<len(row):pw+=row[c];r_pw(dw,txt)
        elif 350<=y<=392:
            if 10<=x<=82:caps=not caps;d_pass(dw,txt)
            elif 88<=x<=160:pw+=" ";r_pw(dw,txt)
            elif 166<=x<=230 and pw:pw=pw[:-1];r_pw(dw,txt)
            elif 236<=x<=310:conn_w(ssid,pw,dw,txt)
        elif 405<=y<=439 and 90<=x<=230:
            sv,_,_=lsec()
            if ssid in sv:del sv[ssid];ssec(w=sv);pw="";msg="Forgotten";d_pass(dw,txt)
    elif pg=="PIN":
        if 60<=y<=88 and 16<=x<=104:pg="MAIN";d_main(dw,txt)
        elif 160<=y<=408 and 50<=x<=270:
            r,c=(y-160)//62,(x-50)//80
            if 0<=r<4 and 0<=c<3:
                v=NUMS[r][c]
                if v=="CLR":pin_b="";r_pin(dw,txt)
                elif v=="OK"and len(pin_b)==4:ssec(p=pin_b);__main__.SYS_PIN=pin_b;pg="MAIN";msg="PIN Updated!";d_main(dw,txt)
                elif len(v)==1 and len(pin_b)<4:pin_b+=v;r_pin(dw,txt)

def d_wp(dw,txt):
    hdr(dw,txt,"Wallpaper");d=lsec();wid=d["WP"]%13
    (r1,g1,b1),(r2,g2,b2)=__main__.WPS[wid]
    dw.draw_rect(60,104,200,210,WH)
    for r in range(0,198,6):
        f=r/198;dw.draw_rect(66,110+r,188,6,((int(r1+(r2-r1)*f)&31)<<11)|((int(g1+(g2-g1)*f)&63)<<5)|(int(b1+(b2-b1)*f)&31))
    txt(f"Style {wid+1} of 13",92,326,2,DK)
    btn(dw,txt,24,366,126,42,BL,"< PREV");btn(dw,txt,170,366,126,42,BL,"NEXT >")

def d_priv(dw,txt):
    hdr(dw,txt,"Privacy");d=lsec()
    dw.draw_rect(16,98,288,54,WH);txt("Passcode",24,116,2,DK);btn(dw,txt,204,109,90,32,YL,"CHANGE")
    dw.draw_rect(16,162,288,68,WH);txt("Sys Files",24,172,2,DK);txt("Read-only in Files",24,198,1,MT)
    btn(dw,txt,204,178,90,34,GN if d["SV"]else 0xEF7D,"ON"if d["SV"]else"OFF",DK)

def d_gen(dw,txt):
    hdr(dw,txt,"General");i24=getattr(__main__,"use_24h",True)
    dw.draw_rect(16,98,288,50,WH);txt("Clock",24,115,2,DK);btn(dw,txt,204,107,90,32,BL if i24 else GN,"24 HR"if i24 else"12 HR")
    dw.draw_rect(16,156,288,50,WH);txt("Set Time",24,173,2,DK);btn(dw,txt,156,165,64,32,0xEF7D,"+1H",BL);btn(dw,txt,228,165,66,32,0xEF7D,"+1M",BL)
    dw.draw_rect(16,214,288,50,WH);txt("Software",24,231,2,DK);btn(dw,txt,194,223,100,32,BL,"UPDATE")
    dw.draw_rect(16,272,288,50,WH);txt("Power",24,289,2,DK);btn(dw,txt,194,281,100,32,RD,"REBOOT")
    if msg:txt(msg[:18],20,340,2,BL)

def d_wifi(dw,txt):
    hdr(dw,txt,"Wi-Fi");btn(dw,txt,218,60,86,28,BL,"SCAN");sv=lsec()["WIFI"]
    if not nets:dw.draw_rect(16,102,288,70,WH);txt("NO 2.4G NETWORKS",30,128,2,MT);return
    for i,s in enumerate(nets[:6]):
        ry=100+i*52;dw.draw_rect(16,ry,288,46,WH);txt(s[:12],24,ry+15,2,DK)
        if s in sv:btn(dw,txt,220,ry+9,76,28,GN,"SAVED",DK,1)
        else:txt(">",282,ry+15,2,BL)

def r_pw(dw,txt):
    dw.draw_rect(10,96,300,38,WH);txt(pw[-16:]+"_",18,107,2,DK);dw.draw_rect(10,138,300,26,BG)
    if msg:txt(msg[:18],16,142,2,RD)

def d_pass(dw,txt):
    dw.draw_rect(0,55,320,425,BG);btn(dw,txt,10,60,82,28,0xEF7D,"< NETS",BL);txt(ssid[:12],102,67,2,DK);r_pw(dw,txt)
    for r,row in enumerate(RU if caps else RL):
        ky,ks=175+r*42,(320-len(row)*31)//2
        for c,ch in enumerate(row):btn(dw,txt,ks+c*31,ky,28,36,WH,ch,DK)
    btn(dw,txt,10,350,72,42,BL if caps else 0xEF7D,"CAPS",WH if caps else DK);btn(dw,txt,88,350,72,42,WH,"SPC",DK)
    btn(dw,txt,166,350,64,42,RD,"DEL");btn(dw,txt,236,350,74,42,GN,"JOIN",DK)
    if ssid in lsec()["WIFI"]:btn(dw,txt,90,405,140,34,RD,"FORGET NET")

def r_pin(dw,txt):dw.draw_rect(60,102,200,38,WH);txt("*"*len(pin_b)+"_"*(4-len(pin_b)),128,113,2,DK)

def d_pin(dw,txt):
    hdr(dw,txt,"Enter PIN"if pin_act=="AUTH"else"New PIN","PRIV");r_pin(dw,txt)
    for r,row in enumerate(NUMS):
        for c,v in enumerate(row):btn(dw,txt,50+c*80,160+r*62,60,50,GN if v=="OK"else(RD if v=="CLR"else WH),v,WH if v in("OK","CLR")else DK)

def conn_w(s,p,dw,txt):
    global pg,msg
    msg="Connecting...";r_pw(dw,txt)
    try:
        w=network.WLAN(network.STA_IF);w.active(True);w.disconnect();w.connect(s,p)
        for _ in range(16):
            if w.isconnected():break
            time.sleep_ms(500)
        if w.isconnected():sv=lsec()["WIFI"];sv[s]=p;ssec(WIFI=sv);__main__.W=True;__main__.bar("CONFIG");pg="MAIN";msg="Connected!";d_main(dw,txt)
        else:msg="Failed / Bad PW";r_pw(dw,txt)
    except:msg="Connect Error";r_pw(dw,txt)

def scan_w(dw,txt):
    global nets
    dw.draw_rect(0,55,320,425,BG);txt("Scanning Wi-Fi...",45,200,2,BL)
    try:
        w=network.WLAN(network.STA_IF);w.active(True);time.sleep_ms(800);sn=[]
        for n in w.scan():
            s=n[0].decode("utf-8","ignore").strip()
            if s and s not in sn:sn.append(s)
        nets=sn
    except:nets=[]
    d_wifi(dw,txt)

def load_ui(dw,txt):
    global pg,msg
    pg,msg="MAIN","";d_main(dw,txt)

def handle_touch(x,y,dw,txt):
    global pg,ssid,pw,pin_b,pin_act,caps,msg
    rtc=machine.RTC()
    if pg=="MAIN":
        msg=""
        if 98<=y<=370 and 16<=x<=304:
            r=(y-98)//56
            if r==0:pg="WIFI";scan_w(dw,txt)
            elif r==1:pg="DISP";d_disp(dw,txt)
            elif r==2:pg="WP";d_wp(dw,txt)
            elif r==3:pg="PRIV";d_priv(dw,txt)
            elif r==4:pg="GEN";d_gen(dw,txt)
        return
    if 60<=y<=88 and 14<=x<=98 and pg not in("PASS","PIN"):pg="MAIN";d_main(dw,txt);return
    if pg=="DISP":
        if 124<=y<=156:i=(x-22)//70;v=[250,500,750,1000][min(3,max(0,i))];sbl(v);ssec(BL=v);d_disp(dw,txt)
        elif 202<=y<=234:i=min(2,max(0,(x-22)//94));__main__.cb_mode=i;ssec(CB=i);d_disp(dw,txt)
        elif 280<=y<=312:i=min(3,max(0,(x-22)//70));v=[10,20,60,9999][i];__main__.lock_sec=v;ssec(LK=v);d_disp(dw,txt)
    elif pg=="WP":
        if 366<=y<=408:
            w=(lsec()["WP"]+(-1 if x<160 else 1))%13
            __main__.wp_id=w;ssec(WP=w);d_wp(dw,txt)
    elif pg=="PRIV":
        if 109<=y<=141 and x>=200:pin_b,pin_act,pg="","SET","PIN";d_pin(dw,txt)
        elif 178<=y<=212 and x>=200:
            if lsec()["SV"]:ssec(SV=False);d_priv(dw,txt)
            else:pin_b,pin_act,pg="","AUTH","PIN";d_pin(dw,txt)
    elif pg=="GEN":
        if 107<=y<=139 and x>=200:__main__.use_24h=not getattr(__main__,"use_24h",True);__main__.bar("CONFIG");d_gen(dw,txt)
        elif 165<=y<=197:
            dt=list(rtc.datetime())
            if 156<=x<=220:dt[4]=(dt[4]+1)%24;rtc.datetime(tuple(dt));__main__.bar("CONFIG")
            elif 228<=x<=294:dt[5]=(dt[5]+1)%60;rtc.datetime(tuple(dt));__main__.bar("CONFIG")
        elif 223<=y<=255 and x>=190:
            msg="Checking OTA...";d_gen(dw,txt)
            try:
                import ota_updater
                if ota_updater.check_and_update(True):msg="Updated! Reboot";d_gen(dw,txt);time.sleep_ms(600);machine.reset()
                else:msg="Up to date!";d_gen(dw,txt)
            except:msg="OTA failed";d_gen(dw,txt)
        elif 281<=y<=313 and x>=190:machine.reset()
    elif pg=="WIFI":
        if 60<=y<=88 and 218<=x<=304:scan_w(dw,txt)
        elif 100<=y<=412:
            r=(y-100)//52
            if 0<=r<min(6,len(nets)):
                ssid=nets[r];sv=lsec()["WIFI"];pw=sv.get(ssid,"");caps=False;msg="";pg="PASS";d_pass(dw,txt)
                if ssid in sv:conn_w(ssid,pw,dw,txt)
    elif pg=="PASS":
        if 60<=y<=88 and 10<=x<=92:pg="WIFI";d_wifi(dw,txt)
        elif 175<=y<=343:
            r=(y-175)//42;rows=RU if caps else RL
            if 0<=r<len(rows):
                row=rows[r];c=(x-(320-len(row)*31)//2)//31
                if 0<=c<len(row):pw+=row[c];r_pw(dw,txt)
        elif 350<=y<=392:
            if 10<=x<=82:caps=not caps;d_pass(dw,txt)
            elif 88<=x<=160:pw+=" ";r_pw(dw,txt)
            elif 166<=x<=230 and pw:pw=pw[:-1];r_pw(dw,txt)
            elif 236<=x<=310:conn_w(ssid,pw,dw,txt)
        elif 405<=y<=439 and 90<=x<=230:
            sv=lsec()["WIFI"]
            if ssid in sv:del sv[ssid];ssec(WIFI=sv);pw="";msg="Forgotten";d_pass(dw,txt)
    elif pg=="PIN":
        if 60<=y<=88 and 14<=x<=98:pg="PRIV";d_priv(dw,txt)
        elif 160<=y<=408 and 50<=x<=270:
            r,c=(y-160)//62,(x-50)//80
            if 0<=r<4 and 0<=c<3:
                v=NUMS[r][c]
                if v=="CLR":pin_b="";r_pin(dw,txt)
                elif v=="OK"and len(pin_b)==4:
                    if pin_act=="AUTH":
                        if pin_b==lsec()["PIN"]:ssec(SV=True);pg="PRIV";d_priv(dw,txt)
                        else:pin_b="";r_pin(dw,txt)
                    else:ssec(PIN=pin_b);__main__.SYS_PIN=pin_b;pg="PRIV";d_priv(dw,txt)
                elif len(v)==1 and len(pin_b)<4:pin_b+=v;r_pin(dw,txt)
import __main__,network,machine,time
APP_NAME,ICON_IMAGE,ICON_COLOR="CONFIG","icon_settings.txt",0x7BEF
BG,WH,GR,BL,GN,RD,YL,DK,MT=0xF7BE,0xFFFF,0xDEFB,0x03DF,0x07E0,0xF800,0xFD20,0x18E3,0x7BEF
RL,RU=["1234567890","qwertyuiop","asdfghjkl","zxcvbnm._-"],["!@#$%^&*()","QWERTYUIOP","ASDFGHJKL","ZXCVBNM+/="]
NUMS=[["1","2","3"],["4","5","6"],["7","8","9"],["CLR","0","OK"]]
pg,nets,ssid,pw,pin_b,pin_act,caps,msg="MAIN",[],"","","","SET",False,""

def lsec():
    d={"WIFI":{},"PIN":"1234","BL":500,"WP":0,"CB":0,"SV":False,"LK":20}
    try:
        import secrets
        for k in d:
            if hasattr(secrets,k):d[k]=getattr(secrets,k)
        if hasattr(secrets,"SSID"):d["WIFI"][secrets.SSID]=secrets.PASS
    except:pass
    return d

def ssec(**kw):
    d=lsec();d.update(kw)
    try:
        with open("/secrets.py","w")as f:
            for k,v in d.items():f.write(f"{k}={repr(v)}\n")
    except:pass

def sbl(v):
    try:
        if hasattr(__main__.d,"set_bl_pwm"):__main__.d.set_bl_pwm(v)
        elif hasattr(__main__.d,"bl_ctrl"):__main__.d.bl_ctrl(v)
        else:machine.PWM(machine.Pin(15)).duty_u16(int(v*65.535))
    except:pass

def btn(dw,txt,x,y,w,h,bg,lb,fg=WH,z=2):
    dw.draw_rect(x,y,w,h,bg);txt(lb,x+max(4,(w-len(lb)*8*z)//2),y+(h-8*z)//2,z,fg)

def hdr(dw,txt,title,back="MAIN"):
    dw.draw_rect(0,55,320,425,BG);btn(dw,txt,14,60,84,28,0xEF7D,"< BACK",BL);txt(title,108,67,2,DK)

def d_main(dw,txt):
    dw.draw_rect(0,55,320,425,BG);txt("Settings",16,60,3,DK)
    try:w=network.WLAN(network.STA_IF);ws=w.ifconfig()[0]if w.isconnected()else"Off"
    except:ws="Off"
    rows=[("Wi-Fi",ws,BL),("Display & Glow","",YL),("Wallpaper","",0x781F),("Privacy & Lock","",RD),("General","",MT)]
    for i,(lb,sub,ic)in enumerate(rows):
        ry=98+i*56;dw.draw_rect(16,ry,288,48,WH);dw.draw_rect(24,ry+10,28,28,ic)
        txt(lb,60,ry+16,2,DK)
        if sub:txt(sub[:9],200,ry+16,1,MT)
        txt(">",286,ry+16,2,MT)
    if msg:txt(msg[:18],20,390,2,BL)

def d_disp(dw,txt):
    hdr(dw,txt,"Display");d=lsec()
    dw.draw_rect(16,98,288,68,WH);txt("BRIGHTNESS",24,104,1,MT)
    for i,(lb,v)in enumerate([("25%",250),("50%",500),("75%",750),("MAX",1000)]):
        ac=abs(d["BL"]-v)<130;btn(dw,txt,22+i*70,124,64,32,BL if ac else 0xEF7D,lb,WH if ac else DK)
    dw.draw_rect(16,176,288,68,WH);txt("COLOR FILTER",24,182,1,MT)
    for i,(lb,v)in enumerate([("NORM",0),("GRAY",1),("CONT",2)]):
        ac=d["CB"]==v;btn(dw,txt,22+i*94,202,88,32,BL if ac else 0xEF7D,lb,WH if ac else DK)
    dw.draw_rect(16,254,288,68,WH);txt("AUTO-LOCK",24,260,1,MT)
    for i,(lb,v)in enumerate([("10S",10),("20S",20),("60S",60),("OFF",9999)]):
        ac=d["LK"]==v;btn(dw,txt,22+i*70,280,64,32,BL if ac else 0xEF7D,lb,WH if ac else DK)
