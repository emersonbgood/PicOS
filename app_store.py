import socket, ssl, os, gc, network, __main__

APP_NAME = "STORE"
ICON_IMAGE = "icon_store.txt"
HOST = "raw." + "githubusercontent.com"
BASE_PATH = "/emersonbgood/PicOS/main/"

SYS_APPS = {
    "app_store.py", "app_files.py", "app_settings.py", "app_clock.py",
    "app_notes.py", "app_photos.py", "app_paint.py", "app_tips.py", "app_calc.py"
}

items, scroll_idx, installed, detail, desc_txt = [], 0, set(), None, ""
BG, WHITE, GRAY, BLUE, PILL, DARK, MUTED = 0xF7BE, 0xFFFF, 0xDEFB, 0x03DF, 0xEF7D, 0x18E3, 0x7BEF
COLS = [0x03DF, 0xF800, 0x07E0, 0xFD20, 0x781F, 0x07FF]

def wifi_ok():
    try:
        w = network.WLAN(network.STA_IF)
        return w.active() and w.isconnected()
    except Exception:
        return False

def https_get(path):
    gc.collect()
    ai = socket.getaddrinfo(HOST, 443)[0][-1]
    s = socket.socket()
    s.settimeout(8)
    s.connect(ai)
    ss = ssl.wrap_socket(s, server_hostname=HOST)
    ss.write(f"GET {path} HTTP/1.0\r\nHost: {HOST}\r\nUser-Agent: PicOS\r\nConnection: close\r\n\r\n".encode())
    first = ss.readline()
    st = int(first.split(b" ")[1]) if first and b" " in first else 500
    while True:
        h = ss.readline()
        if not h or h == b"\r\n": break
    chunks = []
    while True:
        d = ss.read(512)
        if not d: break
        chunks.append(d)
    ss.close(); s.close(); gc.collect()
    return st, b"".join(chunks).decode("utf-8", "ignore")

def sync_inst():
    global installed
    try: installed = set(os.listdir())
    except Exception: installed = set()

def pill(dw, txt, x, y, w, lbl, bg, fg):
    dw.draw_rect(x, y, w, 28, bg)
    txt(lbl, x + max(4, (w - len(lbl) * 16) // 2), y + 7, 2, fg)

def toast(dw, txt, msg, col):
    dw.draw_rect(16, 428, 288, 46, DARK)
    txt(msg[:16], 28, 443, 2, col)

def get_desc(code):
    for ln in code.split("\n")[:20]:
        s = ln.strip()
        if s.startswith("desc") and "=" in s:
            v = s.split("=", 1)[1].strip()
            if len(v) >= 2 and v[0] in "\"'" and v[-1] == v[0]:
                return v[1:-1]
    return "No description provided."
def draw_details(dw, txt):
    dw.draw_rect(0, 55, 320, 425, BG)
    dw.draw_rect(16, 62, 95, 28, PILL)
    txt("< APPS", 22, 69, 2, BLUE)
    dw.draw_rect(16, 98, 288, 120, WHITE)
    dw.draw_rect(28, 112, 56, 56, BLUE)
    txt(detail["name"][0], 48, 126, 3, WHITE)
    txt(detail["name"][:10], 96, 114, 2, DARK)
    txt("PicOS Store App", 96, 138, 1, MUTED)

    if detail["fname"] in installed:
        pill(dw, txt, 96, 174, 84, "OPEN", BLUE, WHITE)
        pill(dw, txt, 190, 174, 102, "DELETE", 0xF800, WHITE)
    else:
        pill(dw, txt, 96, 174, 96, "GET", BLUE, WHITE)

    dw.draw_rect(16, 228, 288, 190, WHITE)
    txt("About this app", 28, 238, 2, DARK)
    dw.draw_rect(28, 262, 264, 2, GRAY)
    lines, cur = [], ""
    for w in desc_txt.split(" "):
        if len(cur) + len(w) + 1 <= 16: cur = (cur + " " + w).strip()
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    for i, ln in enumerate(lines[:6]):
        txt(ln, 28, 274 + (i * 22), 2, MUTED)

def open_details(it, dw, txt):
    global detail, desc_txt
    detail, desc_txt = it, "Loading info..."
    draw_details(dw, txt)
    if it["fname"] in installed:
        try:
            with open(it["fname"], "r") as f: desc_txt = get_desc(f.read(1024))
        except Exception: desc_txt = "Installed app."
    elif wifi_ok():
        try:
            st, code = https_get(it["url"])
            desc_txt = get_desc(code[:1024]) if st == 200 else "Error loading info."
        except Exception: desc_txt = "Could not fetch info."
    draw_details(dw, txt)

def launch_app(it, dw, txt):
    m_name = it["fname"][:-3]
    try:
        if m_name not in __main__.active_plugins:
            __main__.active_plugins[m_name] = __import__(m_name)
        mod = __main__.active_plugins[m_name]
        __main__.scr = __main__.last_scr = m_name
        dw.draw_rect(0, 0, 320, 480, 0)
        __main__.bar(getattr(mod, "APP_NAME", it["name"]))
        __main__.call_app(mod, "load_ui", dw, txt)
    except Exception:
        toast(dw, txt, "REBOOT TO OPEN", 0xFFE0)

def del_app(it, dw, txt):
    try:
        os.remove(it["fname"])
        m_name = it["fname"][:-3]
        if m_name in __main__.active_plugins: del __main__.active_plugins[m_name]
        sync_inst(); draw_details(dw, txt); toast(dw, txt, "UNINSTALLED!", 0x07E0)
    except Exception:
        toast(dw, txt, "DELETE FAILED", 0xF800)

def draw_store(dw, txt):
    dw.draw_rect(0, 55, 320, 425, BG)
    txt("Apps", 16, 62, 3, DARK)
    txt("TAP ICON = INFO", 180, 72, 1, MUTED)
    if not items:
        dw.draw_rect(16, 105, 288, 120, WHITE)
        txt("NO NEW APPS", 65, 155, 2, MUTED)
        return

    feat = items[0]
    dw.draw_rect(16, 98, 288, 108, BLUE)
    dw.draw_rect(16, 98, 288, 24, 0x02B7)
    txt("FEATURED GAME", 26, 103, 2, 0x07FF)
    dw.draw_rect(28, 134, 56, 56, WHITE)
    txt(feat["name"][0], 48, 148, 3, BLUE)
    txt(feat["name"][:9], 96, 138, 2, WHITE)
    txt("Tap for info", 96, 162, 1, GRAY)
    pill(dw, txt, 218, 148, 76, "OPEN" if feat["fname"] in installed else "GET", WHITE, BLUE)

    txt("More Apps", 16, 218, 2, DARK)
    rest = items[1:] if len(items) > 1 else []
    for i, it in enumerate(rest[scroll_idx:scroll_idx + 3]):
        ry = 244 + (i * 58)
        dw.draw_rect(16, ry, 288, 52, WHITE)
        dw.draw_rect(24, ry + 6, 40, 40, COLS[(scroll_idx + i) % len(COLS)])
        txt(it["name"][0], 37, ry + 18, 2, WHITE)
        txt(it["name"][:9], 74, ry + 10, 2, DARK)
        txt("Tap for info", 74, ry + 32, 1, MUTED)
        pill(dw, txt, 220, ry + 12, 76, "OPEN" if it["fname"] in installed else "GET", PILL, BLUE)

    dw.draw_rect(0, 424, 320, 56, WHITE)
    dw.draw_rect(0, 424, 320, 2, GRAY)
    if scroll_idx > 0: pill(dw, txt, 16, 436, 76, "PREV", PILL, BLUE)
    if scroll_idx + 3 < len(rest): pill(dw, txt, 228, 436, 76, "NEXT", PILL, BLUE)

def dl_app(it, dw, txt):
    toast(dw, txt, f"GET {it['name'][:10]}...", 0xFFE0)
    try:
        st, code = https_get(it["url"])
        if st == 200:
            with open(it["fname"], "w") as f: f.write(code)
            sync_inst()
            draw_details(dw, txt) if detail else draw_store(dw, txt)
            toast(dw, txt, "INSTALLED!", 0x07E0)
        else: toast(dw, txt, f"ERR {st}", 0xF800)
    except Exception: toast(dw, txt, "DOWNLOAD FAILED", 0xF800)

def load_ui(dw, txt):
    global items, scroll_idx, detail
    scroll_idx, detail = 0, None
    sync_inst()
    dw.draw_rect(0, 55, 320, 425, BG)
    txt("App Store", 85, 180, 2, BLUE)
    txt("Loading...", 95, 215, 2, MUTED)
    if not wifi_ok():
        dw.draw_rect(30, 210, 260, 35, BG); txt("NO WIFI CONNECTED", 35, 215, 2, 0xF800); return
    try:
        st, raw = https_get(BASE_PATH + "store.txt")
        if st == 200:
            items = []
            for ln in raw.split("\n"):
                ln = ln.strip()
                if not ln: continue
                nm, fn = ln.split("|", 1) if "|" in ln else (ln.replace("app_","").replace(".py",""), ln)
                fn = fn.strip()
                if fn not in SYS_APPS:
                    items.append({"name": nm.strip().upper(), "fname": fn, "url": BASE_PATH + fn})
            draw_store(dw, txt)
        else:
            dw.draw_rect(40, 210, 240, 35, BG); txt(f"HTTP ERR {st}", 75, 215, 2, 0xF800)
    except Exception:
        dw.draw_rect(40, 210, 240, 35, BG); txt("STORE LOAD ERROR", 45, 215, 2, 0xF800)

def handle_touch(x, y, dw, txt):
    global scroll_idx, detail
    if detail:
        if 16 <= x <= 115 and 60 <= y <= 94:
            detail = None; draw_store(dw, txt)
        elif 170 <= y <= 206:
            if detail["fname"] in installed:
                if 96 <= x <= 180: launch_app(detail, dw, txt)
                elif 190 <= x <= 292:
                    it = detail
                    __main__.confirm_delete(it["name"],lambda: del_app(it, dw, txt),lambda: draw_details(dw, txt))
            elif 96 <= x <= 195: dl_app(detail, dw, txt)
        return None
    if not items: return None
    if 98 <= y <= 206 and 16 <= x <= 304:
        it = items[0]
        if x >= 210: launch_app(it, dw, txt) if it["fname"] in installed else dl_app(it, dw, txt)
        else: open_details(it, dw, txt)
        return None
    rest = items[1:] if len(items) > 1 else []
    if 244 <= y <= 418 and 16 <= x <= 304:
        row = (y - 244) // 58
        if 0 <= row < 3 and scroll_idx + row < len(rest):
            it = rest[scroll_idx + row]
            if x >= 215: launch_app(it, dw, txt) if it["fname"] in installed else dl_app(it, dw, txt)
            else: open_details(it, dw, txt)
            return None
    if 426 <= y <= 476:
        if 16 <= x <= 92 and scroll_idx > 0: scroll_idx = max(0, scroll_idx - 3); draw_store(dw, txt)
        elif 228 <= x <= 304 and scroll_idx + 3 < len(rest): scroll_idx += 3; draw_store(dw, txt)
    return None

