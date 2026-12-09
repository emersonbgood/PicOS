import os,struct,__main__
APP_NAME,ICON_IMAGE,ICON_COLOR="PHOTOS","icon_photos.txt",0x07FF
PAL=[0x0000,0xFFFF,0xF800,0xFD20,0xFFE0,0x07E0,0x07FF,0x001F,0xF81F]
BG,WH,DK,MT=0xF7BE,0xFFFF,0x18E3,0x7BEF
pics,s_idx,vw=[],0,None

def ref():
    global pics,s_idx
    try:os.mkdir("/photos")
    except:pass
    s_idx=0
    try:pics=sorted([f for f in os.listdir("/photos")if f.endswith(".pic")])
    except:pics=[]

def d_lst(dw,txt):
    dw.draw_rect(0,55,320,425,BG);txt("Photos",16,62,3,DK)
    if not pics:dw.draw_rect(16,105,288,90,WH);txt("NO PHOTOS YET",55,140,2,MT);return
    for i,fn in enumerate(pics[s_idx:s_idx+6]):
        ry=102+i*52;dw.draw_rect(16,ry,288,46,WH)
        dw.draw_rect(24,ry+8,30,30,0x781F if fn.startswith("shot")else 0x07FF)
        txt(fn[:12],62,ry+15,2,DK);dw.draw_rect(264,ry+8,32,30,0xF800);txt("X",273,ry+15,2,WH)
    if s_idx>0:dw.draw_rect(16,425,85,42,0xDEFB);txt("UP",42,438,2,DK)
    if s_idx+6<len(pics):dw.draw_rect(219,425,85,42,0xDEFB);txt("DOWN",230,438,2,DK)

def d_vw(fn,dw,txt):
    global vw
    vw=fn;dw.draw_rect(0,55,320,425,0);dw.draw_rect(8,60,84,28,0xF800);txt("< BACK",12,67,2,WH);txt(fn[:12],102,67,2,WH)
    try:
        with open("/photos/"+fn,"rb")as f:
            hdr=f.read(4)
            if hdr==b"PIC1":
                while True:
                    rec=f.read(10)
                    if len(rec)<10:break
                    x,y,w,h,c=struct.unpack("<HHHHH",rec)
                    if y>=96:dw.draw_rect(x,y,w,h,c)
            else:
                txt_d=(hdr+f.read()).decode("utf-8","ignore").split("\n")
                if len(txt_d)>1 and txt_d[0].startswith("RLE"):
                    idx=0
                    for tok in txt_d[1].split(","):
                        if":"not in tok:continue
                        ci,cnt=[int(v)for v in tok.split(":")]
                        for _ in range(cnt):
                            if idx<64*68 and ci>0:dw.draw_rect((idx%64)*5,96+(idx//64)*5,5,5,PAL[ci%9])
                            idx+=1
    except:txt("LOAD ERR",90,220,2,0xF800)

def load_ui(dw,txt):
    global vw
    vw=None;ref();d_lst(dw,txt)

def handle_touch(x,y,dw,txt):
    global s_idx,vw
    if vw:
        if 8<=x<=92 and 60<=y<=88:vw=None;d_lst(dw,txt)
        return
    if 425<=y<=467:
        if 16<=x<=101 and s_idx>0:s_idx=max(0,s_idx-6);d_lst(dw,txt)
        elif 219<=x<=304 and s_idx+6<len(pics):s_idx+=6;d_lst(dw,txt)
    elif 102<=y<=414 and 16<=x<=304:
        r=(y-102)//52
        if 0<=r<6 and s_idx+r<len(pics):
            fn=pics[s_idx+r]
            if x>=264:
                def _d(t="/photos/"+fn):
                    try:os.remove(t)
                    except:pass
                    ref()
                __main__.confirm_delete(fn,_d,lambda:d_lst(dw,txt))
            else:d_vw(fn,dw,txt)
