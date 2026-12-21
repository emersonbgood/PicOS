import socket,ssl,json
APP_NAME,ICON_COLOR="WIKI",0x03DF
BG,WH,BL,RD,DK,MT=0xF7BE,0xFFFF,0x03DF,0xF800,0x18E3,0x7BEF
KEYS=["1234567890","qwertyuiop","asdfghjkl","zxcvbnm_- "]
q_buf,res_txt="","Search any topic!"

def fetch_wiki(topic):
    slug="_".join(w[0].upper()+w[1:]for w in topic.strip().split()if w)
    if not slug:return"Type a topic first."
    try:
        ai=socket.getaddrinfo("en.wikipedia.org",443)[0][-1]
        s=socket.socket();s.settimeout(8);s.connect(ai)
        ss=ssl.wrap_socket(s,server_hostname="en.wikipedia.org")
        ss.write(f"GET /api/rest_v1/page/summary/{slug} HTTP/1.0\r\nHost: en.wikipedia.org\r\nUser-Agent: PicOS/1.0\r\nConnection: close\r\n\r\n".encode())
        while True:
            h=ss.readline()
            if not h or h==b"\r\n":break
        data=json.loads(ss.read(1500).decode("utf-8","ignore"))
        ss.close();s.close()
        return data.get("extract","Article not found.")[:140]
    except:return"Lookup failed."

def r_box(dw,txt):
    dw.draw_rect(6,92,308,154,WH)
    ls,c=[],""
    for w in res_txt.split(" "):
        if len(c)+len(w)+1<=18:c=(c+" "+w).strip()
        else:ls.append(c);c=w
    if c:ls.append(c)
    for i,l in enumerate(ls[:6]):txt(l,12,98+i*24,2,DK)

def r_in(dw,txt):
    dw.draw_rect(6,252,308,32,WH)
    txt((q_buf[-17:]+"_")if q_buf else"Search Wikipedia...",12,260,2,DK if q_buf else MT)

def load_ui(dw,txt):
    global q_buf
    q_buf=""
    dw.draw_rect(0,55,320,425,BG);txt("Wiki Search",12,62,2,DK);r_box(dw,txt);r_in(dw,txt)
    for r,row in enumerate(KEYS):
        ky,ks=290+r*36,(320-len(row)*31)//2
        for c,ch in enumerate(row):kx=ks+c*31;dw.draw_rect(kx,ky,28,32,WH);txt(ch if ch!=" "else"_",kx+7,ky+8,2,DK)
    dw.draw_rect(8,436,120,36,WH);txt("SPACE",28,446,2,DK)
    dw.draw_rect(134,436,76,36,RD);txt("DEL",148,446,2,WH)
    dw.draw_rect(216,436,96,36,BL);txt("GO",252,446,2,WH)

def handle_touch(x,y,dw,txt):
    global q_buf,res_txt
    if 290<=y<=432:
        r=(y-290)//36
        if 0<=r<4:
            row=KEYS[r];c=(x-(320-len(row)*31)//2)//31
            if 0<=c<len(row):q_buf+=row[c];r_in(dw,txt)
    elif 436<=y<=472:
        if 8<=x<=128:q_buf+=" ";r_in(dw,txt)
        elif 134<=x<=210 and q_buf:q_buf=q_buf[:-1];r_in(dw,txt)
        elif 216<=x<=312 and q_buf:
            q=q_buf;q_buf="";res_txt="Searching...";r_box(dw,txt);r_in(dw,txt)
            res_txt=fetch_wiki(q);r_box(dw,txt)
