import os, machine, time

APP_NAME = "Files"
ICON_IMAGE = "icon_files.txt"  # Bright Orange folder icon

# --- SD CARD SPI PIN CONFIG ---
# Update these pins if your SD card reader is wired differently!
SD_SPI_ID = 0
SD_SCK = 18
SD_MOSI = 19
SD_MISO = 16
SD_CS = 17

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
        spi = machine.SPI(SD_SPI_ID, baudrate=10_000_000, polarity=0, phase=0,
                          sck=machine.Pin(SD_SCK), mosi=machine.Pin(SD_MOSI), miso=machine.Pin(SD_MISO))
        cs = machine.Pin(SD_CS, machine.Pin.OUT)
        sd = sdcard.SDCard(spi, cs)
        os.mount(sd, "/sd")
        sd_mounted = True
        return True
    except Exception:
        sd_mounted = False
        return False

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
    
    # Show SD Card shortcut at root if mounted
    if cwd == "/" and sd_mounted:
        items.append(("sd (SD CARD)", True))
        
    try:
        raw = os.listdir(cwd)
        dirs = []
        files = []
        for name in sorted(raw):
            if cwd == "/" and name == "sd":
                continue
            full = ("/" + name) if cwd == "/" else (cwd + "/" + name)
            if is_dir(full):
                dirs.append((name, True))
            else:
                files.append((name, False))
        items.extend(dirs)
        items.extend(files)
    except Exception as e:
        status_msg = "READ ERR"

def draw_list(dw, txt):
    dw.draw_rect(0, 55, 320, 425, 0x0000)
    
    # Path Bar & SD Mount Button
    dw.draw_rect(5, 60, 215, 30, 0x2104)
    disp_path = cwd if len(cwd) <= 13 else "..." + cwd[-10:]
    txt(disp_path, 10, 67, 2, 0x07FF)
    
    btn_col = 0x07E0 if sd_mounted else 0x5AEB
    btn_txt = "SD:ON" if sd_mounted else "MOUNT"
    dw.draw_rect(225, 60, 90, 30, btn_col)
    txt(btn_txt, 232, 67, 2, 0x0000 if sd_mounted else 0xFFFF)

    # File/Folder Rows (7 rows max per screen)
    visible = items[scroll_idx:scroll_idx + 7]
    for i, (name, folder) in enumerate(visible):
        y = 100 + (i * 44)
        dw.draw_rect(5, y, 310, 38, 0x18E3)
        
        # Folder or File Badge
        badge_col = 0xFFE0 if folder else 0x07FF
        dw.draw_rect(10, y + 6, 26, 26, badge_col)
        txt("D" if folder else "F", 16, y + 11, 2, 0x0000)
        
        # Item Name
        short_name = name[:14]
        txt(short_name, 45, y + 11, 2, 0xFFFF)
        
        # Delete button (protect root '..' and 'sd' mount point)
        if name not in ["..", "sd (SD CARD)"]:
            dw.draw_rect(275, y + 4, 35, 30, 0xF800)
            txt("X", 285, y + 11, 2, 0xFFFF)

    # Bottom Navigation & Status Bar
    dw.draw_rect(5, 420, 90, 50, 0x5AEB if scroll_idx > 0 else 0x2104)
    txt("UP", 35, 437, 2, 0xFFFF)
    
    if status_msg:
        txt(status_msg[:9], 105, 437, 2, 0xFFE0)
        
    has_more = (scroll_idx + 7) < len(items)
    dw.draw_rect(225, 420, 90, 50, 0x5AEB if has_more else 0x2104)
    txt("DOWN", 238, 437, 2, 0xFFFF)

def draw_viewer(dw, txt):
    dw.draw_rect(0, 55, 320, 425, 0x0000)
    
    # Header
    dw.draw_rect(5, 60, 220, 30, 0x2104)
    txt(viewing_file[:13], 10, 67, 2, 0xFFE0)
    
    dw.draw_rect(230, 60, 85, 30, 0xF800)
    txt("CLOSE", 235, 67, 2, 0xFFFF)
    
    # File Content Area
    dw.draw_rect(5, 95, 310, 315, 0x1082)
    visible = file_lines[file_scroll:file_scroll + 14]
    for i, line in enumerate(visible):
        txt(line[:18], 12, 102 + (i * 21), 2, 0xFFFF)
        
    # Page Controls
    dw.draw_rect(5, 420, 145, 50, 0x5AEB if file_scroll > 0 else 0x2104)
    txt("PREV PG", 25, 437, 2, 0xFFFF)
    
    has_more = (file_scroll + 14) < len(file_lines)
    dw.draw_rect(170, 420, 145, 50, 0x5AEB if has_more else 0x2104)
    txt("NEXT PG", 190, 437, 2, 0xFFFF)

def open_file(path, dw, txt):
    global viewing_file, file_lines, file_scroll
    viewing_file = path.split("/")[-1]
    file_lines = []
    file_scroll = 0
    try:
        # Read first 2KB safely so large files don't crash Pico RAM
        with open(path, "rb") as f:
            raw = f.read(2048)
        text = raw.decode("utf-8", "ignore")
        for line in text.split("\n"):
            line = line.replace("\r", "")
            if not line:
                file_lines.append("")
            else:
                for i in range(0, len(line), 18):
                    file_lines.append(line[i:i+18])
    except Exception:
        file_lines = ["CANNOT READ FILE", "(BINARY OR CORRUPT)"]
    draw_viewer(dw, txt)

def load_ui(dw, txt):
    global cwd, viewing_file, status_msg
    cwd = "/"
    viewing_file = None
    status_msg = ""
    mount_sd()  # Automatically checks if SD is inserted on launch
    refresh_dir()
    draw_list(dw, txt)

def handle_touch(x, y, dw, txt):
    global cwd, scroll_idx, viewing_file, file_scroll, status_msg
    status_msg = ""
    
    # --- FILE VIEWER TOUCHES ---
    if viewing_file is not None:
        if 230 <= x <= 315 and 60 <= y <= 90:
            viewing_file = None
            draw_list(dw, txt)
        elif 5 <= x <= 150 and 420 <= y <= 470 and file_scroll > 0:
            file_scroll = max(0, file_scroll - 14)
            draw_viewer(dw, txt)
        elif 170 <= x <= 315 and 420 <= y <= 470 and (file_scroll + 14) < len(file_lines):
            file_scroll += 14
            draw_viewer(dw, txt)
        time.sleep_ms(150)
        return

    # --- FOLDER BROWSER TOUCHES ---
    # Mount / Unmount SD Button
    if 225 <= x <= 315 and 60 <= y <= 90:
        if sd_mounted:
            unmount_sd()
            if cwd.startswith("/sd"):
                cwd = "/"
            status_msg = "SD EJECT"
        else:
            if mount_sd():
                status_msg = "SD OK!"
            else:
                status_msg = "NO SD!"
        refresh_dir()
        draw_list(dw, txt)
        time.sleep_ms(200)
        return

    # Scroll Up / Down
    if 5 <= x <= 95 and 420 <= y <= 470 and scroll_idx > 0:
        scroll_idx = max(0, scroll_idx - 7)
        draw_list(dw, txt)
        time.sleep_ms(150)
        return
    if 225 <= x <= 315 and 420 <= y <= 470 and (scroll_idx + 7) < len(items):
        scroll_idx += 7
        draw_list(dw, txt)
        time.sleep_ms(150)
        return

    # Tap on File/Folder Row
    if 100 <= y <= 408:
        row = (y - 100) // 44
        idx = scroll_idx + row
        if 0 <= row < 7 and idx < len(items):
            name, folder = items[idx]
            
            # Handle Delete ('X' button on the right)
            if 275 <= x <= 310 and name not in ["..", "sd (SD CARD)"]:
                target = ("/" + name) if cwd == "/" else (cwd + "/" + name)
                try:
                    if folder:
                        os.rmdir(target)
                    else:
                        os.remove(target)
                    status_msg = "DELETED"
                except Exception:
                    status_msg = "NOT EMPTY"
                refresh_dir()
                draw_list(dw, txt)
                time.sleep_ms(200)
                return

            # Handle Opening Folder or File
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
                target = ("/" + name) if cwd == "/" else (cwd + "/" + name)
                open_file(target, dw, txt)
            time.sleep_ms(200)

