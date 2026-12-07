import socket,ssl,os,gc,re
GH,RAW="github.com","raw."+"githubusercontent.com"
REPO="/emersonbgood/PicOS"

def _req(host,path,stream=False):
    gc.collect();ai=socket.getaddrinfo(host,443)[0][-1];s=socket.socket();s.settimeout(6);s.connect(ai)
    ss=ssl.wrap_socket(s,server_hostname=host)
    ss.write(f"GET {path} HTTP/1.0\r\nHost: {host}\r\nUser-Agent: Mozilla/5.0\r\nConnection: close\r\n\r\n".encode())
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
    ss.close();s.close();gc.collect()
    return st,b"".join(cs).decode("utf-8","ignore")

def _walk(folder,found):
    st,ss,s=_req(GH,REPO+"/tree/main"+(f"/{folder}"if folder else""),True)
    if st!=200:ss.close();s.close();return
    buf=""
    while True:
        d=ss.read(512)
        if not d:break
        buf+=d.decode("utf-8","ignore")
        while True:
            m=re.search(r'/(?:blob|tree)/main/([a-zA-Z0-9_./-]+)',buf)
            if not m:break
            p=m.group(1)
            if p not in found:found.append(p)
            buf=buf[m.end():]
        buf=buf[-120:]
    ss.close();s.close();gc.collect()

def check_and_update(force=False):
    try:
        found=[]
        _walk("",found)
        if not found:print("[OTA] Repo unreachable");return False
        # Extract latest commit hash from the repo page or check files directly
        st,ss,s=_req(GH,REPO+"/commits/main",True)
        head=""
        if st==200:
            for _ in range(16):
                d=ss.read(512)
                if not d:break
                head+=d.decode("utf-8","ignore")
                m=re.search(r"/commit/([0-9a-f]{40})",head)
                if m:break
        ss.close();s.close()
        cid=m.group(1)if(st==200 and m)else""
        if cid and not force:
            try:
                with open("ota_cid.txt")as f:
                    if f.read().strip()==cid:print("[OTA] Up to date");return False
            except:pass
        for sub in("apps/sys","lib","icons"):_walk(sub,found)
        print("[OTA] Scanning:",found)
        chg=False
        for fn in found:
            if "."not in fn.split("/")[-1]:continue
            if fn.startswith("apps/")and not fn.startswith("apps/sys/"):continue
            if fn.startswith("icons/icon_")and fn!="icons/icon_store.txt":
                ab=fn[11:-4]
                try:os.stat(f"apps/sys/app_{ab}.py")
                except:continue
            print("[OTA] Syncing:",fn)
            fst,cd=_req(RAW,REPO+"/main/"+fn)
            if fst==200 and cd:
                old=""
                try:
                    with open(fn)as f:old=f.read()
                except:pass
                if old!=cd:
                    c=""
                    for p in fn.split("/")[:-1]:
                        c=(c+"/"+p)if c else p
                        try:os.mkdir(c)
                        except:pass
                    with open(fn,"w")as f:f.write(cd)
                    chg=True
        if cid:
            with open("ota_cid.txt","w")as f:f.write(cid)
        print("[OTA] Done! Changed:",chg)
        return chg
    except Exception as e:
        print("[OTA] Err:",e);return False
