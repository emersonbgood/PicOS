import os,__main__
APP_NAME,ICON_IMAGE,ICON_COLOR,NDIR="NOTES","icon_notes.txt",0xFFE0,"/notes"
BG,WH,GR,YL,DK,MT=0xF7BE,0xFFFF,0xDEFB,0xFD20,0x18E3,0x7BEF
KEYS=["1234567890","QWERTYUIOP","ASDFGHJKL","ZXCVBNM.,!"]
mode,nfs,s_idx,cp,ctxt="LIST",[],0,"",""

def ref():
    global nfs,s_idx
    try:os.mkdir(NDIR)
    except:pass
    s_idx=0
    try:nfs=sorted([f for f in os.listdir(NDIR)if not f.startswith(".")])
    except:nfs=[]

def d_lst(dw,txt):
    dw.draw_rect(0,55,320,425,BG);txt("Notes",16,62,3,DK);dw.draw_rect(210,60,94,30,YL);txt("+ NEW",218,67,2,WH)
    if not nfs:dw.draw_rect(16,105,288,90,WH);txt("NO NOTES YET",60,140,2,MT);return
    for i,fn in enumerate(nfs[s_idx:s_idx+6]):
        ry=102+i*52;dw.draw_rect(16,ry,288,46,WH);dw.draw_rect(16,ry,6,46,YL);txt(fn[:13],30,ry+15,2,DK)
        dw.draw_rect(264,ry+8,32,30,0xF800);txt("X",273,ry+15,2,WH)
    if s_idx>0:dw.draw_rect(16,425,85,42,GR);txt("UP",42,438,2,DK)
    if s_idx+6<len(nfs):dw.draw_rect(219,425,85,42,GR);txt("DOWN",230,438,2,DK)

prev_lines = [""] * 7

def r_box(dw, txt, st="", reset=False):
    global prev_lines
    if reset:
        dw.draw_rect(8, 94, 304, 175, WH)
        prev_lines = [""] * 7
    ls, c = [], ""
    for ch in ctxt:
        if ch == "\n": ls.append(c); c = ""
        elif len(c) >= 18: ls.append(c); c = ch
        else: c += ch
    ls.append(c)
    dp = ls[-7:]
    for row in range(7):
        nl = ((dp[row] + "_") if row == len(dp) - 1 else dp[row])[:18] if row < len(dp) else ""
        ol = prev_lines[row]
        if nl != ol:
            ry = 100 + row * 23
            for col_i in range(18):
                cn = nl[col_i] if col_i < len(nl) else ""
                co = ol[col_i] if col_i < len(ol) else ""
                if cn != co:
                    cx = 14 + col_i * 16
                    dw.draw_rect(cx, ry, 16, 20, WH)
                    if cn:
                        txt(cn, cx, ry, 2, DK)
            prev_lines[row] = nl
    if st:
        dw.draw_rect(105, 248, 110, 14, WH)
        txt(st, 110, 250, 1, 0x03DF)

def d_ed(dw,txt,st=""):
    dw.draw_rect(0,55,320,425,BG);dw.draw_rect(8,60,75,28,GR);txt("< LIST",12,67,2,DK)
    txt(cp.split("/")[-1][:8],92,67,2,DK);dw.draw_rect(232,60,80,28,0x07E0);txt("SAVE",240,67,2,WH)
    r_box(dw,txt,st)
    for r,row in enumerate(KEYS):
        ky,ks=276+r*38,(320-len(row)*31)//2
        for i,ch in enumerate(row):kx=ks+i*31;dw.draw_rect(kx,ky,28,34,WH);txt(ch,kx+7,ky+9,2,DK)
    dw.draw_rect(8,430,130,38,WH);txt("SPACE",34,441,2,DK);dw.draw_rect(144,430,84,38,GR);txt("ENTER",148,441,2,DK)
    dw.draw_rect(234,430,78,38,0xF800);txt("DEL",248,441,2,WH)

def open_external(p,dw,txt):
    global mode,cp,ctxt
    mode,cp="EDIT",p
    try:
        with open(p)as f:ctxt=f.read(1500)
    except:ctxt=""
    d_ed(dw,txt)

def load_ui(dw,txt):
    global mode
    mode="LIST";ref();d_lst(dw,txt)

def handle_touch(x,y,dw,txt):
    global mode,s_idx,cp,ctxt
    if mode=="LIST":
        if 210<=x<=304 and 60<=y<=90:
            ref();n=1
            while f"note_{n}.txt"in nfs:n+=1
            cp,ctxt,mode=f"{NDIR}/note_{n}.txt","","EDIT";d_ed(dw,txt);return None
        if 425<=y<=467:
            if 16<=x<=101 and s_idx>0:s_idx=max(0,s_idx-6);d_lst(dw,txt)
            elif 219<=x<=304 and s_idx+6<len(nfs):s_idx+=6;d_lst(dw,txt)
            return None
        if 102<=y<=414 and 16<=x<=304:
            r=(y-102)//52
            if 0<=r<6 and s_idx+r<len(nfs):
                tg=f"{NDIR}/{nfs[s_idx+r]}"
                if x>=264:
                    def _d(t=tg):
                        try:os.remove(t)
                        except:pass
                        ref()
                    __main__.confirm_delete(nfs[s_idx+r],_d,lambda:d_lst(dw,txt))
                else:open_external(tg,dw,txt)
        return None
    if 60<=y<=88:
        if 8<=x<=83:mode="LIST";ref();d_lst(dw,txt)
        elif 232<=x<=312:
            try:
                with open(cp,"w")as f:f.write(ctxt)
                r_box(dw,txt,"SAVED!")
            except:r_box(dw,txt,"SAVE ERROR")
        return None
    if 276<=y<=426:
        r=(y-276)//38
        if 0<=r<4:
            row=KEYS[r];c=(x-(320-len(row)*31)//2)//31
            if 0<=c<len(row):ctxt+=row[c].lower();r_box(dw,txt)
        return None
    if 430<=y<=468:
        if 8<=x<=138:ctxt+=" ";r_box(dw,txt)
        elif 144<=x<=228:ctxt+="\n";r_box(dw,txt)
        elif 234<=x<=312 and ctxt:ctxt=ctxt[:-1];r_box(dw,txt)
    return None

