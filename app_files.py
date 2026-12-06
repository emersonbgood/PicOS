import os, machine, time, __main__

APP_NAME = "FILES"
ICON_COLOR = 0xFD20

SYSTEM_LOCKED = {
    "main.py", "waveshare.py", "sdcard.py", "font.py", "boot.py",
    "icons", "lib", "store.txt", "secrets.py"
}

cwd = "/"
items = []
scroll_idx = 0
sd_mounted = False
viewing_file = None
file_lines = []
file_scroll = 0
status_msg = ""

def mount_sd():
    global sd_mounted
    if sd_mounted:
        return True
    try:
        import sdcard
        machine.Pin(9, machine.Pin.OUT, value=1)  # Deselect LCD
        spi = machine.SPI(1, baudrate=10_000_000, polarity=0, phase=0,
                          sck=machine.Pin(10), mosi=machine.Pin(11), miso=machine.Pin(12))
        sd = sdcard.SDCard(spi, machine.Pin(0, machine.Pin.OUT, value=1))
        os.mount(sd, "/sd")
        sd_mounted = True
        return True
    except Exception as e:
        print("SD mount err:", e)
        sd_mounted = False
        return False
    finally:
        # Restore 20MHz SPI for the ST7796 LCD screen
        machine.SPI(1, baudrate=20_000_000, polarity=0, phase=0,
                    sck=machine.Pin(10), mosi=machine.Pin(11), miso=machine.Pin(12))
def unmount_sd():
    global sd_mounted
    try:
        os.umount("/sd")
    except Exception:
        pass
    sd_mounted = False

def is_dir(path):
    try:
        return (os.stat(path)[0] & 0x4000) != 0
    except Exception:
        return False

def refresh_dir():
    global items, scroll_idx, status_msg
    items = []
    scroll_idx = 0
    if cwd != "/":
        items.append(("..", True))
    if cwd == "/" and sd_mounted:
        items.append(("sd (SD CARD)", True))
    try:
        raw = os.listdir(cwd)
        dirs, files = [], []
        for name in sorted(raw):
            if cwd == "/":
                if name == "sd" or name in SYSTEM_LOCKED or name.startswith("app_") or name.startswith("icon_"):
                    continue
            full = ("/" + name) if cwd == "/" else (cwd + "/" + name)
            if is_dir(full):
                dirs.append((name, True))
            else:
                files.append((name, False))
        items.extend(dirs)
        items.extend(files)
    except Exception:
        status_msg = "READ ERR"

def draw_list(dw, txt):
    dw.draw_rect(0, 55, 320, 425, 0x0000)
    dw.draw_rect(5, 60, 215, 30, 0x2104)
    disp_path = cwd if len(cwd) <= 13 else "..." + cwd[-10:]
    txt(disp_path, 10, 67, 2, 0x07FF)
    
    btn_col = 0x07E0 if sd_mounted else 0x5AEB
    btn_txt = "SD:ON" if sd_mounted else "MOUNT"
    dw.draw_rect(225, 60, 90, 30, btn_col)
    txt(btn_txt, 232, 67, 2, 0x0000 if sd_mounted else 0xFFFF)

    visible = items[scroll_idx:scroll_idx + 7]
    for i, (name, folder) in enumerate(visible):
        y = 100 + (i * 44)
        dw.draw_rect(5, y, 310, 38, 0x18E3)
        dw.draw_rect(10, y + 6, 26, 26, 0xFFE0 if folder else 0x07FF)
        txt("D" if folder else "F", 16, y + 11, 2, 0x0000)
        txt(name[:14], 45, y + 11, 2, 0xFFFF)
        if name not in ["..", "sd (SD CARD)"]:
            dw.draw_rect(275, y + 4, 35, 30, 0xF800)
            txt("X", 285, y + 11, 2, 0xFFFF)

    dw.draw_rect(5, 420, 90, 50, 0x5AEB if scroll_idx > 0 else 0x2104)
    txt("UP", 35, 437, 2, 0xFFFF)
    if status_msg:
        txt(status_msg[:9], 105, 437, 2, 0xFFE0)
    has_more = (scroll_idx + 7) < len(items)
    dw.draw_rect(225, 420, 90, 50, 0x5AEB if has_more else 0x2104)
    txt("DOWN", 238, 437, 2, 0xFFFF)

viewing_path = ""

def draw_viewer(dw, txt):
    dw.draw_rect(0, 55, 320, 425, 0x0000)
    dw.draw_rect(5, 60, 145, 30, 0x2104)
    txt(viewing_file[:9], 10, 67, 2, 0xFFE0)
    
    # Open in Notes ("EDIT") Button
    dw.draw_rect(155, 60, 75, 30, 0xFD20)
    txt("EDIT", 161, 67, 2, 0xFFFF)
    
    # Close Button
    dw.draw_rect(235, 60, 80, 30, 0xF800)
    txt("CLOSE", 238, 67, 2, 0xFFFF)
    
    dw.draw_rect(5, 95, 310, 315, 0x1082)
    for i, line in enumerate(file_lines[file_scroll:file_scroll + 14]):
        txt(line[:18], 12, 102 + (i * 21), 2, 0xFFFF)
    dw.draw_rect(5, 420, 145, 50, 0x5AEB if file_scroll > 0 else 0x2104)
    txt("PREV PG", 25, 437, 2, 0xFFFF)
    dw.draw_rect(170, 420, 145, 50, 0x5AEB if (file_scroll + 14) < len(file_lines) else 0x2104)
    txt("NEXT PG", 190, 437, 2, 0xFFFF)

def open_file(path, dw, txt):
    global viewing_file, viewing_path, file_lines, file_scroll
    viewing_path = path
    viewing_file = path.split("/")[-1]
    file_lines, file_scroll = [], 0
    try:
        with open(path, "rb") as f:
            raw = f.read(2048)
        for line in raw.decode("utf-8", "ignore").split("\n"):
            line = line.replace("\r", "")
            if not line:
                file_lines.append("")
            else:
                for i in range(0, len(line), 18):
                    file_lines.append(line[i:i+18])
    except Exception:
        file_lines = ["CANNOT READ FILE"]
    draw_viewer(dw, txt)
def load_ui(dw, txt):
    global cwd, viewing_file, status_msg
    cwd, viewing_file, status_msg = "/", None, ""
    mount_sd()
    refresh_dir()
    draw_list(dw, txt)

def handle_touch(x, y, dw, txt):
    global cwd, scroll_idx, viewing_file, file_scroll, status_msg
    status_msg = ""
    if viewing_file is not None:
        if 155 <= x <= 230 and 60 <= y <= 90:
            # Hand off file directly to app_notes!
            try:
                if "app_notes" not in __main__.active_plugins:
                    __main__.active_plugins["app_notes"] = __import__("app_notes")
                mod = __main__.active_plugins["app_notes"]
                __main__.scr = __main__.last_scr = "app_notes"
                dw.draw_rect(0, 0, 320, 480, 0)
                __main__.bar("NOTES")
                mod.open_external(viewing_path, dw, txt)
            except Exception as e:
                print("Open in notes err:", e)
        elif 235 <= x <= 315 and 60 <= y <= 90:
            viewing_file = None
            draw_list(dw, txt)
        elif 5 <= x <= 150 and 420 <= y <= 470 and file_scroll > 0:
            file_scroll = max(0, file_scroll - 14)
            draw_viewer(dw, txt)
        elif 170 <= x <= 315 and 420 <= y <= 470 and (file_scroll + 14) < len(file_lines):
            file_scroll += 14
            draw_viewer(dw, txt)
        return None

    if 225 <= x <= 315 and 60 <= y <= 90:
        if sd_mounted:
            unmount_sd()
            if cwd.startswith("/sd"):
                cwd = "/"
            status_msg = "SD EJECT"
        else:
            status_msg = "SD OK!" if mount_sd() else "NO SD!"
        refresh_dir()
        draw_list(dw, txt)
        return None

    if 5 <= x <= 95 and 420 <= y <= 470 and scroll_idx > 0:
        scroll_idx = max(0, scroll_idx - 7)
        draw_list(dw, txt)
        return None
    if 225 <= x <= 315 and 420 <= y <= 470 and (scroll_idx + 7) < len(items):
        scroll_idx += 7
        draw_list(dw, txt)
        return None

    if 100 <= y <= 408:
        row = (y - 100) // 44
        idx = scroll_idx + row
        if 0 <= row < 7 and idx < len(items):
            name, folder = items[idx]
            if 275 <= x <= 310 and name not in ["..", "sd (SD CARD)"]:
                target = ("/" + name) if cwd == "/" else (cwd + "/" + name)
                try:
                    os.rmdir(target) if folder else os.remove(target)
                    status_msg = "DELETED"
                except Exception:
                    status_msg = "NOT EMPTY"
                refresh_dir()
                draw_list(dw, txt)
                return None

            if name == "..":
                parts = cwd.rstrip("/").split("/")
                cwd = "/".join(parts[:-1]) or "/"
                refresh_dir()
                draw_list(dw, txt)
            elif name == "sd (SD CARD)":
                cwd = "/sd"
                refresh_dir()
                draw_list(dw, txt)
            elif folder:
                cwd = ("/" + name) if cwd == "/" else (cwd + "/" + name)
                refresh_dir()
                draw_list(dw, txt)
            else:
                open_file(("/" + name) if cwd == "/" else (cwd + "/" + name), dw, txt)
    return None

