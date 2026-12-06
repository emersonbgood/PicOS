import __main__, network, machine, time, gc

APP_NAME = "CONFIG"
ICON_IMAGE = "icon_settings.txt"
ICON_COLOR = 0x7BEF

BG, WH, GR, BL, GN, RD, DK, MT = 0xF7BE, 0xFFFF, 0xDEFB, 0x03DF, 0x07E0, 0xF800, 0x18E3, 0x7BEF
ROWS_L = ["1234567890", "qwertyuiop", "asdfghjkl", "zxcvbnm._-"]
ROWS_U = ["!@#$%^&*()", "QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM+/="]

page = "MAIN"  # "MAIN", "WIFI", "PASS"
nets = []
sel_ssid = ""
pw_buf = ""
caps = False
status_msg = ""

def save_secrets(ssid, pw):
    try:
        with open("/secrets.py", "w") as f:
            f.write(f'SSID = {repr(ssid)}\nPASS = {repr(pw)}\n')
    except Exception:
        pass

def draw_main(dw, txt):
    dw.draw_rect(0, 55, 320, 425, BG)
    txt("Settings", 16, 62, 3, DK)

    # 1. Wi-Fi Status & Picker
    try:
        w = network.WLAN(network.STA_IF)
        conn = w.isconnected()
        ip = w.ifconfig()[0] if conn else "Not Connected"
    except Exception:
        conn, ip = False, "No Radio"
    dw.draw_rect(16, 102, 288, 54, WH)
    txt("Wi-Fi", 26, 110, 2, DK)
    txt(ip[:18], 26, 134, 1, GN if conn else MT)
    dw.draw_rect(218, 113, 76, 32, BL)
    txt("JOIN", 224, 121, 2, WH)

    # 2. 12H / 24H Clock Mode
    is24 = getattr(__main__, "use_24h", True)
    dw.draw_rect(16, 166, 288, 50, WH)
    txt("Clock", 26, 183, 2, DK)
    dw.draw_rect(218, 175, 76, 32, BL if is24 else GN)
    txt("24 HR" if is24 else "12 HR", 222, 183, 2, WH)

    # 3. Time Adjust (+1 HR / +1 MN)
    dw.draw_rect(16, 226, 288, 50, WH)
    txt("Time", 26, 243, 2, DK)
    dw.draw_rect(134, 235, 76, 32, 0xEF7D)
    txt("+1 HR", 138, 243, 2, BL)
    dw.draw_rect(218, 235, 76, 32, 0xEF7D)
    txt("+1 MN", 222, 243, 2, BL)

    # 4. OTA System Update
    dw.draw_rect(16, 286, 288, 50, WH)
    txt("System", 26, 303, 2, DK)
    dw.draw_rect(198, 295, 96, 32, 0xFD20)
    txt("UPDATE", 202, 303, 2, WH)

    # 5. Reboot Device
    dw.draw_rect(16, 346, 288, 50, WH)
    txt("PicOS v1.0", 26, 363, 2, MT)
    dw.draw_rect(198, 355, 96, 32, RD)
    txt("REBOOT", 202, 363, 2, WH)

    if status_msg:
        txt(status_msg[:18], 20, 415, 2, BL)

def draw_wifi(dw, txt):
    dw.draw_rect(0, 55, 320, 425, BG)
    dw.draw_rect(16, 60, 88, 28, 0xEF7D)
    txt("< BACK", 20, 67, 2, BL)
    dw.draw_rect(216, 60, 88, 28, BL)
    txt("SCAN", 228, 67, 2, WH)

    if not nets:
        dw.draw_rect(16, 102, 288, 70, WH)
        txt("NO 2.4G NETWORKS", 30, 128, 2, MT)
        return

    for i, ssid in enumerate(nets[:6]):
        ry = 100 + i * 52
        dw.draw_rect(16, ry, 288, 46, WH)
        txt(ssid[:14], 26, ry + 15, 2, DK)
        txt(">", 282, ry + 15, 2, BL)

def draw_pass(dw, txt):
    dw.draw_rect(0, 55, 320, 425, BG)
    dw.draw_rect(10, 60, 82, 28, 0xEF7D)
    txt("< NETS", 14, 67, 2, BL)
    txt(sel_ssid[:12], 102, 67, 2, DK)

    # Password Input Box
    dw.draw_rect(10, 96, 300, 38, WH)
    show = pw_buf[-16:] + "_"
    txt(show, 18, 107, 2, DK)
    if status_msg:
        txt(status_msg[:18], 16, 142, 2, RD)

    # Keyboard
    rows = ROWS_U if caps else ROWS_L
    for r, row in enumerate(rows):
        ky = 175 + r * 42
        ks = (320 - len(row) * 31) // 2
        for c, ch in enumerate(row):
            kx = ks + c * 31
            dw.draw_rect(kx, ky, 28, 36, WH)
            txt(ch, kx + 7, ky + 10, 2, DK)

    # Bottom Controls: CAPS, SPACE, DEL, JOIN
    dw.draw_rect(10, 350, 72, 42, BL if caps else 0xEF7D)
    txt("CAPS", 14, 363, 2, WH if caps else DK)
    dw.draw_rect(88, 350, 72, 42, WH)
    txt("SPC", 100, 363, 2, DK)
    dw.draw_rect(166, 350, 64, 42, RD)
    txt("DEL", 174, 363, 2, WH)
    dw.draw_rect(236, 350, 74, 42, GN)
    txt("JOIN", 242, 363, 2, DK)

def scan_wifi(dw, txt):
    global nets
    dw.draw_rect(0, 55, 320, 425, BG)
    txt("Scanning Wi-Fi...", 45, 200, 2, BL)
    try:
        w = network.WLAN(network.STA_IF)
        w.active(True)
        time.sleep_ms(800)
        seen = []
        for n in w.scan():
            s = n[0].decode("utf-8", "ignore").strip()
            if s and s not in seen:
                seen.append(s)
        nets = seen
    except Exception:
        nets = []
    draw_wifi(dw, txt)

def load_ui(dw, txt):
    global page, status_msg
    page, status_msg = "MAIN", ""
    draw_main(dw, txt)

def handle_touch(x, y, dw, txt):
    global page, sel_ssid, pw_buf, caps, status_msg
    rtc = machine.RTC()

    if page == "MAIN":
        status_msg = ""
        if 102 <= y <= 156 and x >= 210:
            page = "WIFI"; scan_wifi(dw, txt)
        elif 166 <= y <= 216 and x >= 210:
            __main__.use_24h = not getattr(__main__, "use_24h", True)
            __main__.bar("CONFIG"); draw_main(dw, txt)
        elif 226 <= y <= 276:
            dt = list(rtc.datetime())
            if 134 <= x <= 210: dt[4] = (dt[4] + 1) % 24; rtc.datetime(tuple(dt)); __main__.bar("CONFIG")
            elif 218 <= x <= 294: dt[5] = (dt[5] + 1) % 60; rtc.datetime(tuple(dt)); __main__.bar("CONFIG")
        elif 286 <= y <= 336 and x >= 195:
            status_msg = "Checking OTA..."; draw_main(dw, txt)
            try:
                import ota_updater
                if ota_updater.check_and_update():
                    status_msg = "Updated! Reboot"; draw_main(dw, txt)
                    time.sleep_ms(600); machine.reset()
                else:
                    status_msg = "Up to date!"; draw_main(dw, txt)
            except Exception:
                status_msg = "OTA failed"; draw_main(dw, txt)
        elif 346 <= y <= 396 and x >= 195:
            machine.reset()
        return None

    if page == "WIFI":
        if 60 <= y <= 88:
            if 16 <= x <= 104: page = "MAIN"; draw_main(dw, txt)
            elif 216 <= x <= 304: scan_wifi(dw, txt)
        elif 100 <= y <= 412:
            r = (y - 100) // 52
            if 0 <= r < min(6, len(nets)):
                sel_ssid = nets[r]; pw_buf = ""; caps = False; status_msg = ""
                page = "PASS"; draw_pass(dw, txt)
        return None

    if page == "PASS":
        if 60 <= y <= 88 and 10 <= x <= 92:
            page = "WIFI"; draw_wifi(dw, txt); return None
        if 175 <= y <= 343:
            r = (y - 175) // 42
            rows = ROWS_U if caps else ROWS_L
            if 0 <= r < len(rows):
                row = rows[r]
                c = (x - (320 - len(row) * 31) // 2) // 31
                if 0 <= c < len(row):
                    pw_buf += row[c]; draw_pass(dw, txt)
            return None
        if 350 <= y <= 392:
            if 10 <= x <= 82:
                caps = not caps; draw_pass(dw, txt)
            elif 88 <= x <= 160:
                pw_buf += " "; draw_pass(dw, txt)
            elif 166 <= x <= 230 and pw_buf:
                pw_buf = pw_buf[:-1]; draw_pass(dw, txt)
            elif 236 <= x <= 310:
                status_msg = "Connecting..."; draw_pass(dw, txt)
                try:
                    w = network.WLAN(network.STA_IF)
                    w.active(True)
                    w.disconnect()
                    w.connect(sel_ssid, pw_buf)
                    for _ in range(16):
                        if w.isconnected(): break
                        time.sleep_ms(500)
                    if w.isconnected():
                        save_secrets(sel_ssid, pw_buf)
                        __main__.W = True
                        __main__.bar("CONFIG")
                        page = "MAIN"; status_msg = "Wi-Fi Saved!"; draw_main(dw, txt)
                    else:
                        status_msg = "Wrong Password"; draw_pass(dw, txt)
                except Exception:
                    status_msg = "Connect Error"; draw_pass(dw, txt)
    return None
