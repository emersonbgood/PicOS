import socket,ssl,time as T,__main__,sys
APP_NAME,ICON_COLOR="MSGS",0x07E0
BG,WH,BL,GN,RD,DK,MT=0xF7BE,0xFFFF,0x03DF,0x07E0,0xF800,0x18E3,0x7BEF
KEYS=["1234567890","qwertyuiop","asdfghjkl","zxcvbnm.?!"]
msgs,buf,mode,t_poll,host=[],"","CHAT",0,""

def get_host():
    try:
        if"secrets"in sys.modules:del sys.modules["secrets"]
        import secrets;return getattr(secrets,"NGROK","")
    except:return""

def save_host(h):
    try:
        d={}
        if"secrets"in sys.modules:del sys.modules["secrets"]
        import secrets
        for k in dir(secrets):
            if not k.startswith("__"):d[k]=getattr(secrets,k)
    except:pass
    d["NGROK"]=h
    try:
        with open("/secrets.py","w")as f:
            for k,v in d.items():f.write(f"{k}={repr(v)}\n")
    except:pass

def req(path):
    if not host:return""
    try:
        ai=socket.getaddrinfo(host,443)[0][-1];s=socket.socket();s.settimeout(4);s.connect(ai)
        ss=ssl.wrap_socket(s,server_hostname=host)
        ss.write(f"GET {path} HTTP/1.0\r\nHost: {host}\r\nngrok-skip-browser-warning: 1\r\nConnection: close\r\n\r\n".encode())
        while True:
            h=ss.readline()
            if not h or h==b"\r\n":break
        body=ss.read(512).decode("utf-8","ignore");ss.close();s.close();return body.strip()
    except:return""

def r_chat(dw,txt):
    dw.draw_rect(6,92,308,154,WH)
    for i,m in enumerate(msgs[-6:]):
        me=m.startswith("Me:")
        txt(m[:18],12,98+i*24,2,BL if me else 0x03E0)

def r_in(dw,txt):
    dw.draw_rect(6,252,308,32,WH)
    txt((buf[-17:]+"_")if buf else("Set ngrok host..."if mode=="URL"else"Type message..."),12,260,2,DK if buf else MT)

def draw_all(dw,txt):
    dw.draw_rect(0,55,320,425,BG)
    txt("Messages"if mode=="CHAT"else"Ngrok Host",12,62,2,DK)
    dw.draw_rect(236,58,76,28,BL);txt("URL"if mode=="CHAT"else"DONE",246,65,2,WH)
    r_chat(dw,txt);r_in(dw,txt)
    for r,row in enumerate(KEYS):
        ky,ks=290+r*36,(320-len(row)*31)//2
        for c,ch in enumerate(row):kx=ks+c*31;dw.draw_rect(kx,ky,28,32,WH);txt(ch,kx+7,ky+8,2,DK)
    dw.draw_rect(8,436,120,36,WH);txt("SPACE",28,446,2,DK)
    dw.draw_rect(134,436,76,36,RD);txt("DEL",148,446,2,WH)
    dw.draw_rect(216,436,96,36,GN);txt("SAVE"if mode=="URL"else"SEND",232,446,2,DK)

def load_ui(dw,txt):
    global host,buf,mode,t_poll
    host,buf,mode,t_poll=get_host(),"","CHAT",T.ticks_ms()
    draw_all(dw,txt)

def handle_touch(x,y,dw,txt):
    global buf,mode,host
    if 58<=y<=86 and 236<=x<=312:
        if mode=="CHAT":mode,buf="URL",host
        else:mode,buf="CHAT",""
        draw_all(dw,txt);return
    if 290<=y<=432:
        r=(y-290)//36
        if 0<=r<4:
            row=KEYS[r];c=(x-(320-len(row)*31)//2)//31
            if 0<=c<len(row):buf+=row[c];r_in(dw,txt)
        return
    if 436<=y<=472:
        if 8<=x<=128:buf+=" ";r_in(dw,txt)
        elif 134<=x<=210 and buf:buf=buf[:-1];r_in(dw,txt)
        elif 216<=x<=312 and buf:
            if mode=="URL":
                host=buf.replace("https://","").replace("http://","").strip("/")
                save_host(host);mode,buf="CHAT","";draw_all(dw,txt)
            else:
                tx=buf;buf="";msgs.append("Me: "+tx);r_chat(dw,txt);r_in(dw,txt)
                req("/send?m="+tx.replace(" ","%20"))

def update(dw,txt):
    global t_poll
    if mode=="CHAT"and host and T.ticks_diff(T.ticks_ms(),t_poll)>3000:
        t_poll=T.ticks_ms();res=req("/poll")
        if res:
            for ln in res.split("\n"):
                if ln.strip():msgs.append(ln.strip())
            r_chat(dw,txt)
