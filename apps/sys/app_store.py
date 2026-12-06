import socket,ssl,os,gc,network,__main__
APP_NAME,ICON_IMAGE="STORE","icon_store.txt"
HOST,BASE="raw."+"githubusercontent.com","/emersonbgood/PicOS/main/"
SYS={"app_store.py","app_files.py","app_settings.py","app_clock.py","app_notes.py","app_photos.py","app_paint.py","app_tips.py","app_calc.py"}
items,s_idx,inst,det,dsc=[],0,set(),None,""
BG,WH,GR,BL,PL,DK,MT=0xF7BE,0xFFFF,0xDEFB,0x03DF,0xEF7D,0x18E3,0x7BEF
COLS=[0x03DF,0xF800,0x07E0,0xFD20,0x781F,0x07FF]

def wok():
    try:w=network.WLAN(network.STA_IF);return w.active()and w.isconnected()
    except:return False

def hget(p):
    gc.collect();ai=socket.getaddrinfo(HOST,443)[0][-1];s=socket.socket();s.settimeout(8);s.connect(ai)
    ss=ssl.wrap_socket(s,server_hostname=HOST);ss.write(f"GET {p} HTTP/1.0\r\nHost: {HOST}\r\nUser-Agent: PicOS\r\nConnection: close\r\n\r\n".encode())
    f=ss.readline();st=int(f.split(b" ")[1])if f and b" "in f else 500
    while True:
        h=ss.readline()
        if not h or h==b"\r\n":break
    cs=[]
    while True:
        d=ss.read(512)
        if not d:break
        cs.append(d)
    ss.close();s.close();gc.collect();return st,b"".join(cs).decode("utf-8","ignore")

def sinst():
    global inst
    try:inst=set(os.listdir("/apps"))
    except:inst=set()

def pill(dw,txt,x,y,w,lb,bg,fg):dw.draw_rect(x,y,w,28,bg);txt(lb,x+max(4,(w-len(lb)*16)//2),y+7,2,fg)
def toast(dw,txt,m,c):dw.draw_rect(16,428,288,46,DK);txt(m[:16],28,443,2,c)

def meta(cd,k,df=""):
    for l in cd.split("\n")[:25]:
        s=l.strip()
        if s.startswith(k)and"="in s:
            v=s.split("=",1)[1].strip()
            if len(v)>=2 and v[0]in"\"'"and v[-1]==v[0]:return v[1:-1]
    return df

def d_det(dw,txt):
    dw.draw_rect(0,55,320,425,BG);dw.draw_rect(16,62,95,28,PL);txt("< APPS",22,69,2,BL)
    dw.draw_rect(16,98,288,120,WH);dw.draw_rect(28,112,56,56,BL);txt(det["n"][0],48,126,3,WH)
    txt(det["n"][:10],96,114,2,DK);txt("PicOS Store App",96,138,1,MT)
    if det["f"]in inst:pill(dw,txt,96,174,84,"OPEN",BL,WH);pill(dw,txt,190,174,102,"DELETE",0xF800,WH)
    else:pill(dw,txt,96,174,96,"GET",BL,WH)
    dw.draw_rect(16,228,288,190,WH);txt("About this app",28,238,2,DK);dw.draw_rect(28,262,264,2,GR)
    ls,c=[],""
    for w in dsc.split(" "):
        if len(c)+len(w)+1<=16:c=(c+" "+w).strip()
        else:ls.append(c);c=w
    if c:ls.append(c)
    for i,l in enumerate(ls[:6]):txt(l,28,274+i*22,2,MT)

def o_det(it,dw,txt):
    global det,dsc
    det,dsc=it,"Loading info...";d_det(dw,txt)
    if it["f"]in inst:
        try:
            with open("/apps/"+it["f"])as f:dsc=meta(f.read(1024),"desc","No description.")
        except:dsc="Installed app."
    elif wok():
        try:st,cd=hget(it["u"]);dsc=meta(cd[:1024],"desc","No description.")if st==200 else"Error loading."
        except:dsc="Fetch failed."
    d_det(dw,txt)

def run_app(it,dw,txt):
    m=it["f"][:-3]
    try:
        if m not in __main__.active_plugins:__main__.active_plugins[m]=__import__(m)
        mod=__main__.active_plugins[m];__main__.scr=__main__.last_scr=m
        dw.draw_rect(0,0,320,480,0);__main__.bar(getattr(mod,"APP_NAME",it["n"]));__main__.call_app(mod,"load_ui",dw,txt)
    except:toast(dw,txt,"REBOOT TO OPEN",0xFFE0)

def rmt(p):
    try:
        for fn in os.listdir(p):
            fp=p+"/"+fn
            try:os.remove(fp)
            except:rmt(fp)
        os.rmdir(p)
    except:pass

def del_a(it,dw,txt):
    ab=it["f"][4:-3]
    try:
        os.remove("/apps/"+it["f"])
        try:os.remove(f"/icons/icon_{ab}.txt")
        except:pass
        rmt("/apps/data/"+ab);m=it["f"][:-3]
        if m in __main__.active_plugins:del __main__.active_plugins[m]
        sinst();d_det(dw,txt);toast(dw,txt,"UNINSTALLED!",0x07E0)
    except:toast(dw,txt,"DELETE FAILED",0xF800)

def dl_a(it,dw,txt):
    toast(dw,txt,f"GET {it['n'][:10]}...",0xFFE0);ab=it["f"][4:-3]
    try:
        st,cd=hget(it["u"])
        if st==200:
            with open("/apps/"+it["f"],"w")as f:f.write(cd)
            ic=meta(cd[:1024],"ICON_IMAGE",f"icon_{ab}.txt")
            if ic:
                ist,id=hget(BASE+"icons/"+ic)
                if ist==200 and id:
                    with open("/icons/"+ic,"w")as f:f.write(id)
            try:os.mkdir("/apps/data/"+ab)
            except:pass
            sinst();d_det(dw,txt)if det else d_st(dw,txt);toast(dw,txt,"INSTALLED!",0x07E0)
        else:toast(dw,txt,f"ERR {st}",0xF800)
    except:toast(dw,txt,"DOWNLOAD FAILED",0xF800)

def d_st(dw,txt):
    dw.draw_rect(0,55,320,425,BG);txt("Apps",16,62,3,DK);txt("TAP ICON = INFO",180,72,1,MT)
    if not items:dw.draw_rect(16,105,288,120,WH);txt("NO NEW APPS",65,155,2,MT);return
    ft=items[0];dw.draw_rect(16,98,288,108,BL);dw.draw_rect(16,98,288,24,0x02B7);txt("FEATURED APP",26,103,2,0x07FF)
    dw.draw_rect(28,134,56,56,WH);txt(ft["n"][0],48,148,3,BL);txt(ft["n"][:9],96,138,2,WH);txt("Tap for info",96,162,1,GR)
    pill(dw,txt,218,148,76,"OPEN"if ft["f"]in inst else"GET",WH,BL);txt("More Apps",16,218,2,DK)
    rst=items[1:]if len(items)>1 else[]
    for i,it in enumerate(rst[s_idx:s_idx+3]):
        ry=244+i*58;dw.draw_rect(16,ry,288,52,WH);dw.draw_rect(24,ry+6,40,40,COLS[(s_idx+i)%6])
        txt(it["n"][0],37,ry+18,2,WH);txt(it["n"][:9],74,ry+10,2,DK);txt("Tap for info",74,ry+32,1,MT)
        pill(dw,txt,220,ry+12,76,"OPEN"if it["f"]in inst else"GET",PL,BL)
    dw.draw_rect(0,424,320,56,WH);dw.draw_rect(0,424,320,2,GR)
    if s_idx>0:pill(dw,txt,16,436,76,"PREV",PL,BL)
    if s_idx+3<len(rst):pill(dw,txt,228,436,76,"NEXT",PL,BL)

def load_ui(dw,txt):
    global items,s_idx,det
    s_idx,det=0,None;sinst();dw.draw_rect(0,55,320,425,BG);txt("App Store",85,180,2,BL);txt("Loading...",95,215,2,MT)
    if not wok():dw.draw_rect(30,210,260,35,BG);txt("NO WIFI CONNECTED",35,215,2,0xF800);return
    try:
        import re
        gc.collect();ai=socket.getaddrinfo("https://github.com",443)[0][-1];s=socket.socket();s.settimeout(8);s.connect(ai)
        ss=ssl.wrap_socket(s,server_hostname="https://github.com")
        ss.write(b"GET /repos/emersonbgood/PicOS/git/trees/main?recursive=1 HTTP/1.0\r\nHost: https://github.com\r\nUser-Agent: PicOS\r\nConnection: close\r\n\r\n")
        f=ss.readline();st=int(f.split(b" ")[1])if f and b" "in f else 500
        while True:
            h=ss.readline()
            if not h or h==b"\r\n":break
        if st!=200:ss.close();s.close();dw.draw_rect(40,210,240,35,BG);txt(f"HTTP ERR {st}",75,215,2,0xF800);return
        buf,items="",""
        items=[]
        while True:
            d=ss.read(512)
            if not d:break
            buf+=d.decode("utf-8","ignore")
            while"}"in buf:
                obj,buf=buf.split("}",1)
                pm=re.search(r'"path"\s*:\s*"(apps/app_[^/]+\.py)"',obj)
                if pm:
                    fp=pm.group(1);fn=fp.split("/")[-1]
                    if fn not in SYS:
                        nm=fn[4:-3].replace("_"," ").upper()
                        items.append({"n":nm,"f":fn,"u":BASE+fp})
        ss.close();s.close();gc.collect();d_st(dw,txt)
    except Exception as e:
        print("Store err:",e);dw.draw_rect(40,210,240,35,BG);txt("STORE LOAD ERROR",45,215,2,0xF800)

def handle_touch(x,y,dw,txt):
    global s_idx,det
    if det:
        if 16<=x<=115 and 60<=y<=94:det=None;d_st(dw,txt)
        elif 170<=y<=206:
            if det["f"]in inst:
                if 96<=x<=180:run_app(det,dw,txt)
                elif 190<=x<=292:it=det;__main__.confirm_delete(it["n"],lambda:del_a(it,dw,txt),lambda:d_det(dw,txt))
            elif 96<=x<=195:dl_a(det,dw,txt)
        return None
    if not items:return None
    if 98<=y<=206 and 16<=x<=304:
        it=items[0]
        if x>=210:run_app(it,dw,txt)if it["f"]in inst else dl_a(it,dw,txt)
        else:o_det(it,dw,txt)
        return None
    rst=items[1:]if len(items)>1 else[]
    if 244<=y<=418 and 16<=x<=304:
        r=(y-244)//58
        if 0<=r<3 and s_idx+r<len(rst):
            it=rst[s_idx+r]
            if x>=215:run_app(it,dw,txt)if it["f"]in inst else dl_a(it,dw,txt)
            else:o_det(it,dw,txt)
            return None
    if 426<=y<=476:
        if 16<=x<=92 and s_idx>0:s_idx=max(0,s_idx-3);d_st(dw,txt)
        elif 228<=x<=304 and s_idx+3<len(rst):s_idx+=3;d_st(dw,txt)
    return None
