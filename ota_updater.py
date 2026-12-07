import socket,ssl,os,gc,re
GH,RAW="github.com","raw."+"githubusercontent.com"
REPO="/emersonbgood/PicOS"

def _req(host,path,stream=False):
    gc.collect();ai=socket.getaddrinfo(host,443)[0][-1];s=socket.socket();s.settimeout(8);s.connect(ai)
    ss=ssl.wrap_socket(s,server_hostname=host)
    ss.write(f"GET {path} HTTP/1.1\r\nHost: {host}\r\nUser-Agent: PicOS-OTA\r\nAccept: application/vnd.github.v3+json\r\nConnection: close\r\n\r\n".encode())
    f=ss.readline();st=int(f.split(b" ")[1])if f and b" "in f else 500
    while True:
        h=ss.readline()
        if not h or h==b"\r\n":break
    if stream:return st,ss,s
    cs=[]
    while True:
        d=ss.read(512)
        if not d:break
        cs.append(d)
    ss.close();s.close();gc.collect();return st,b"".join(cs).decode("utf-8","ignore")

def check_and_update():
    try:
        st,ss,s=_req(GH,REPO+"/commits/main.atom",True)
        if st!=200:ss.close();s.close();return False
        head=ss.read(1500).decode("utf-8","ignore");ss.close();s.close()
        m=re.search(r"Commit/([0-9a-f]{40})",head)
        if not m:return False
        cid=m.group(1)
        try:
            with open("ota_cid.txt")as f:
                if f.read().strip()==cid:return False
        except:pass
        lv={}
        try:
            with open("ota_state.txt")as f:
                for l in f:
                    if"|"in l:k,v=l.strip().split("|",1);lv[k]=v
        except:pass
        st,ss,s=_req("api."+GH,"/repos"+REPO+"/git/trees/main?recursive=1",True)
        if st!=200:ss.close();s.close();return False
        buf,files="",[]
        while True:
            d=ss.read(512)
            if not d:break
            buf+=d.decode("utf-8","ignore")
            while"}"in buf:
                obj,buf=buf.split("}",1)
                pm=re.search(r'"path"\s*:\s*"([^"]+)"',obj)
                sm=re.search(r'"sha"\s*:\s*"([0-9a-f]{40})"',obj)
                tm=re.search(r'"type"\s*:\s*"blob"',obj)
                if pm and sm and tm:files.append((pm.group(1),sm.group(1)))
        ss.close();s.close();gc.collect()
        chg=False
        for fn,sha in files:
            if fn.startswith("apps/")and not fn.startswith("apps/sys/"):continue
            if fn.startswith("icons/icon_")and fn!="icons/icon_store.txt":
                ab=fn[11:-4]
                try:os.stat(f"apps/sys/app_{ab}.py")
                except:continue
            ex=True
            try:os.stat(fn)
            except:ex=False
            if lv.get(fn)!=sha or not ex:
                fst,cd=_req(RAW,REPO+"/main/"+fn)
                if fst==200 and cd:
                    c=""
                    for p in fn.split("/")[:-1]:
                        c=(c+"/"+p)if c else p
                        try:os.mkdir(c)
                        except:pass
                    with open(fn,"w")as f:f.write(cd)
                    lv[fn]=sha;chg=True
        with open("ota_cid.txt","w")as f:f.write(cid)
        if chg:
            with open("ota_state.txt","w")as f:
                for k,v in lv.items():f.write(f"{k}|{v}\n")
        return chg
    except:return False
