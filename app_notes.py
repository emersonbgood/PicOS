import os, __main__

APP_NAME = "NOTES"
ICON_IMAGE = "icon_notes.txt"
ICON_COLOR = 0xFFE0
NOTES_DIR = "/notes"

BG, WHITE, GRAY, YELLOW, DARK, MUTED = 0xF7BE, 0xFFFF, 0xDEFB, 0xFD20, 0x18E3, 0x7BEF
KEYS = ["1234567890", "QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM.,!"]

mode = "LIST"  # "LIST" or "EDIT"
note_files = []
scroll_idx = 0
cur_path = ""
cur_text = ""

def ensure_dir():
    try:
        os.mkdir(NOTES_DIR)
    except Exception:
        pass

def refresh_notes():
    global note_files, scroll_idx
    ensure_dir()
    scroll_idx = 0
    try:
        note_files = sorted([f for f in os.listdir(NOTES_DIR) if not f.startswith(".")])
    except Exception:
        note_files = []

def draw_list(dw, txt):
    dw.draw_rect(0, 55, 320, 425, BG)
    txt("Notes", 16, 62, 3, DARK)
    
    # + NEW Button
    dw.draw_rect(210, 60, 94, 30, YELLOW)
    txt("+ NEW", 218, 67, 2, WHITE)

    if not note_files:
        dw.draw_rect(16, 105, 288, 90, WHITE)
        txt("NO NOTES YET", 60, 140, 2, MUTED)
        return

    visible = note_files[scroll_idx:scroll_idx + 6]
    for i, fname in enumerate(visible):
        ry = 102 + (i * 52)
        dw.draw_rect(16, ry, 288, 46, WHITE)
        dw.draw_rect(16, ry, 6, 46, YELLOW)
        txt(fname[:13], 30, ry + 15, 2, DARK)
        
        # Delete button
        dw.draw_rect(264, ry + 8, 32, 30, 0xF800)
        txt("X", 273, ry + 15, 2, WHITE)

    # Bottom Scroll Buttons
    if scroll_idx > 0:
        dw.draw_rect(16, 425, 85, 42, GRAY)
        txt("UP", 42, 438, 2, DARK)
    if scroll_idx + 6 < len(note_files):
        dw.draw_rect(219, 425, 85, 42, GRAY)
        txt("DOWN", 230, 438, 2, DARK)

def draw_editor(dw, txt, status=""):
    dw.draw_rect(0, 55, 320, 425, BG)
    
    # Top Bar: Back to Notes list, filename, and SAVE
    dw.draw_rect(8, 60, 75, 28, GRAY)
    txt("< LIST", 12, 67, 2, DARK)
    
    fname = cur_path.split("/")[-1][:8]
    txt(fname, 92, 67, 2, DARK)
    
    dw.draw_rect(232, 60, 80, 28, 0x07E0)
    txt("SAVE", 240, 67, 2, WHITE)

    # Text Box Area
    dw.draw_rect(8, 94, 304, 175, WHITE)
    lines, cur = [], ""
    for ch in cur_text:
        if ch == "\n":
            lines.append(cur); cur = ""
        elif len(cur) >= 18:
            lines.append(cur); cur = ch
        else:
            cur += ch
    lines.append(cur)

    # Show last 7 lines with cursor
    disp = lines[-7:]
    for i, ln in enumerate(disp):
        show = (ln + "_") if i == len(disp) - 1 else ln
        txt(show[:18], 14, 100 + (i * 23), 2, DARK)

    if status:
        txt(status, 110, 250, 1, 0x03DF)

    # On-Screen QWERTY Keyboard (y = 276..475)
    for r, row in enumerate(KEYS):
        ky = 276 + (r * 38)
        kx_start = (320 - len(row) * 31) // 2
        for c, ch in enumerate(row):
            kx = kx_start + (c * 31)
            dw.draw_rect(kx, ky, 28, 34, WHITE)
            txt(ch, kx + 7, ky + 9, 2, DARK)

    # Bottom Space / Enter / Backspace Row
    dw.draw_rect(8, 430, 130, 38, WHITE)
    txt("SPACE", 34, 441, 2, DARK)
    dw.draw_rect(144, 430, 84, 38, GRAY)
    txt("ENTER", 148, 441, 2, DARK)
    dw.draw_rect(234, 430, 78, 38, 0xF800)
    txt("DEL", 248, 441, 2, WHITE)

def open_external(path, dw, txt):
    global mode, cur_path, cur_text
    mode = "EDIT"
    cur_path = path
    try:
        with open(path, "r") as f:
            cur_text = f.read(1500)
    except Exception:
        cur_text = ""
    draw_editor(dw, txt)

def load_ui(dw, txt):
    global mode
    mode = "LIST"
    refresh_notes()
    draw_list(dw, txt)

def handle_touch(x, y, dw, txt):
    global mode, scroll_idx, cur_path, cur_text

    if mode == "LIST":
        # + NEW button
        if 210 <= x <= 304 and 60 <= y <= 90:
            ensure_dir()
            n = 1
            while f"note_{n}.txt" in note_files:
                n += 1
            cur_path = f"{NOTES_DIR}/note_{n}.txt"
            cur_text = ""
            mode = "EDIT"
            draw_editor(dw, txt)
            return None

        # Pagination
        if 425 <= y <= 467:
            if 16 <= x <= 101 and scroll_idx > 0:
                scroll_idx = max(0, scroll_idx - 6); draw_list(dw, txt)
            elif 219 <= x <= 304 and scroll_idx + 6 < len(note_files):
                scroll_idx += 6; draw_list(dw, txt)
            return None

        # Tap a Note Row
        if 102 <= y <= 414 and 16 <= x <= 304:
            row = (y - 102) // 52
            idx = scroll_idx + row
            if 0 <= row < 6 and idx < len(note_files):
                target = f"{NOTES_DIR}/{note_files[idx]}"
                if x >= 264:
                    def _do_del(t=target):
                        try: os.remove(t)
                        except Exception: pass
                        refresh_notes()
                    __main__.confirm_delete(note_files[idx], _do_del, lambda: draw_list(dw, txt))

        return None

    # --- EDITOR TOUCHES ---
    if 60 <= y <= 88:
        if 8 <= x <= 83:
            mode = "LIST"; refresh_notes(); draw_list(dw, txt)
        elif 232 <= x <= 312:
            try:
                with open(cur_path, "w") as f:
                    f.write(cur_text)
                draw_editor(dw, txt, "SAVED!")
            except Exception:
                draw_editor(dw, txt, "SAVE ERROR")
        return None

    # Keyboard Letter Rows
    if 276 <= y <= 426:
        r = (y - 276) // 38
        if 0 <= r < len(KEYS):
            row = KEYS[r]
            kx_start = (320 - len(row) * 31) // 2
            c = (x - kx_start) // 31
            if 0 <= c < len(row):
                cur_text += row[c].lower()
                draw_editor(dw, txt)
        return None

    # Space / Enter / Del Row
    if 430 <= y <= 468:
        if 8 <= x <= 138:
            cur_text += " "; draw_editor(dw, txt)
        elif 144 <= x <= 228:
            cur_text += "\n"; draw_editor(dw, txt)
        elif 234 <= x <= 312 and cur_text:
            cur_text = cur_text[:-1]; draw_editor(dw, txt)

    return None

