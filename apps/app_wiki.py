import socket,ssl,json
APP_NAME,ICON_COLOR="WIKI",0x03DF
BG,WH,BL,RD,DK,MT=0xF7BE,0xFFFF,0x03DF,0xF800,0x18E3,0x7BEF
KEYS=["1234567890","qwertyuiop","asdfghjkl","zxcvbnm_- "]
q_buf,res_txt="","Search any topic!"

def fetch_wiki(topic):
    q="%20".join(topic.strip().split())
    if not q:return"Type a topic first."
    try:
        host="en."+"wikipedia.org"
        ai=socket.getaddrinfo(host,443)[0][-1]
        s=socket.socket();s.settimeout(8);s.connect(ai)
        ss=ssl.wrap_socket(s,server_hostname=host)
        path=f"/w/api.php?action=query&prop=extracts&exintro=1&explaintext=1&exchars=160&redirects=1&format=json&titles={q}"
        ss.write(f"GET {path} HTTP/1.0\r\nHost: {host}\r\nUser-Agent: PicOS/1.0\r\nConnection: close\r\n\r\n".encode())
        while True:
            h=ss.readline()
            if not h or h==b"\r\n":break
        cs=[]
        while True:
            d=ss.read(512)
            if not d:break
            cs.append(d)
        ss.close();s.close()
        pages=json.loads(b"".join(cs).decode("utf-8","ignore"))["query"]["pages"]
        for pid,p in pages.items():
            if pid=="-1":return"Article not found."
            return p.get("extract","No summary.")[:140]
        return"Article not found."
    except Exception as e:
        print("Wiki err:",e);return"Lookup failed."

def r_box(dw,txt):
    dw.draw_rect(6,92,308,154,WH)
    ls,c=[],""
    for w in res_txt.split(" "):
        if len(c)+len(w)+1<=18:c=(c+" "+w).strip()
        else:ls.append(c);c=w
    if c:ls.append(c)
    for i,l in enumerate(ls[:6]):txt(l,12,98+i*24,2,DK)

prev_in = ""

def r_in(dw, txt, reset=False):
    global prev_in
    if reset:
        dw.draw_rect(6, 252, 308, 32, WH)
        prev_in = ""
    cur = (q_buf[-17:] + "_") if q_buf else "Search Wikipedia..."
    col = DK if q_buf else MT
    # Only redraw character slots (each 16px wide at scale 2) that changed!
    for i in range(18):
        ch_new = cur[i] if i < len(cur) else ""
        ch_old = prev_in[i] if i < len(prev_in) else ""
        if ch_new != ch_old:
            cx = 12 + i * 16
            dw.draw_rect(cx, 258, 16, 20, WH)
            if ch_new:
                txt(ch_new, cx, 260, 2, col)
    prev_in = cur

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
