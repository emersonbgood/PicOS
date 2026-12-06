# Created By: Eli Blackburn Daniels [(i)AI]
APP_NAME = "PICO DASH"
ICON_COLOR = 0x07FF
ICON_IMAGE = "icon_pico_dash.txt"
desc = "[AI usage in creation of this project]"
import time
BLACK = 0x0000
WHITE = 0xFFFF
CYAN = 0x07FF
PINK = 0xF81F
PURPLE = 0x781F
DARK = 0x1082
YELLOW = 0xFFE0

W, H = 320, 480
GROUND = 390
PLAYER_X = 58
PLAYER_SIZE = 22
FRAME_MS = 45  # target ~22 FPS; hardware transfer time determines actual rate
_display = None
_writer = None
_mode = "READY"
_last_frame = 0
_last_touch = 0
_player_y = GROUND - PLAYER_SIZE
_velocity = 0
_jumping = False
_obstacles = []
_speed = 4
_score = 0
_best = 0
_old_player = None
_old_score = -1
def _rect(d, x, y, w, h, color):
    if w <= 0 or h <= 0:
        return
    fn = getattr(d, "draw_rect", None)
    if fn:
        fn(int(x), int(y), int(w), int(h), color)
    else:
        side = min(w, h)
        if w >= h:
            for xx in range(x, x + w, side):
                d.draw_square(xx, y, min(side, x + w - xx), color)
        else:
            for yy in range(y, y + h, side):
                d.draw_square(x, yy, min(side, y + h - yy), color)
def _text(s, x, y, size=2, color=WHITE):
    if _writer:
        _writer(str(s), x, y, size, color)
def _background(d):
    _rect(d, 0, 20, 320, 460, BLACK)
    for x in range(16, 320, 48):
        _rect(d, x, 55, 1, 325, DARK)
    for y in range(70, 390, 48):
        _rect(d, 0, y, 320, 1, DARK)
    _rect(d, 0, GROUND, 320, 4, CYAN)
    _rect(d, 0, GROUND + 4, 320, 86, 0x0861)
    for x in range(0, 320, 32):
        _rect(d, x, GROUND + 15, 14, 2, 0x18C3)
def _load_best():
    global _best
    try:
        with open("/pico_dash_best.txt", "r") as f:
            _best = int(f.read().strip() or "0")
    except:
        _best = 0
def _save_best():
    try:
        with open("/pico_dash_best.txt", "w") as f:
            f.write(str(_best))
    except:
        pass
def _draw_cube(d, x, y):
    _rect(d, x, y, PLAYER_SIZE, PLAYER_SIZE, CYAN)
    _rect(d, x + 4, y + 4, PLAYER_SIZE - 8, PLAYER_SIZE - 8, PURPLE)
    _rect(d, x + 7, y + 7, 4, 4, WHITE)
    _rect(d, x + 15, y + 7, 4, 4, WHITE)
def _draw_spike(d, x, y, color):
    for row in range(0, 20, 4):
        width = 4 + row
        _rect(d, x + 11 - width // 2, y + 16 - row, width, 4, color)
def _draw_obstacle(d, ob):
    x, kind, height = ob
    if kind == "spike":
        _draw_spike(d, x, GROUND - 20, PINK)
    else:
        _rect(d, x, GROUND - height, 22, height, YELLOW)
        _rect(d, x + 4, GROUND - height + 4, 14, max(4, height - 8), PURPLE)
def _draw_score():
    global _old_score
    if _score != _old_score:
        _rect(_display, 8, 28, 150, 22, BLACK)
        _text("SCORE " + str(_score), 12, 32, 2, WHITE)
        _old_score = _score
def _reset():
    global _mode, _player_y, _velocity, _jumping, _obstacles
    global _speed, _score, _old_player, _old_score, _last_frame
    _mode = "PLAY"
    _player_y = GROUND - PLAYER_SIZE
    _velocity = 0
    _jumping = False
    _obstacles = [[320, "spike", 20], [490, "block", 34]]
    _speed = 4
    _score = 0
    _old_player = None
    _old_score = -1
    _last_frame = time.ticks_ms()
    _background(_display)
    _draw_score()
    _draw_cube(_display, PLAYER_X, _player_y)
    _text("BEST " + str(_best), 220, 32, 2, YELLOW)
def load_ui(display, txt):
    global _display, _writer, _mode
    _display, _writer = display, txt
    _load_best()
    _mode = "READY"
    _background(display)
    _text("PICO DASH", 82, 95, 3, CYAN)
    _text("TAP TO JUMP", 92, 175, 2, WHITE)
    _rect(display, 75, 235, 170, 58, PURPLE)
    _rect(display, 79, 239, 162, 50, CYAN)
    _text("START", 130, 257, 2, BLACK)
    _text("BEST " + str(_best), 120, 330, 2, YELLOW)
    _text("AVOID THE SPIKES", 82, 365, 1, WHITE)
def handle_touch(x, y, display, txt):
    global _mode, _velocity, _jumping, _last_touch
    now = time.ticks_ms()
    if time.ticks_diff(now, _last_touch) < 160:
        return None
    _last_touch = now
    if _mode in ("READY", "OVER"):
        _reset()
    elif _mode == "PLAY" and not _jumping:
        _velocity = -11
        _jumping = True
    return None
def update(display, txt):
    global _last_frame, _player_y, _velocity, _jumping
    global _obstacles, _score, _speed, _mode, _old_player, _best
    if _mode != "PLAY":
        return
    now = time.ticks_ms()
    if time.ticks_diff(now, _last_frame) < FRAME_MS:
        return
    _last_frame = now
    if _old_player is not None:
        _rect(display, PLAYER_X - 2, _old_player - 2, PLAYER_SIZE + 4, PLAYER_SIZE + 4, BLACK)
    for ob in _obstacles:
        _rect(display, ob[0] - 2, GROUND - 42, 28, 44, 0x0861)
    for ob in _obstacles:
        _rect(display, ob[0] - 2, GROUND, 28, 4, CYAN)
    _velocity += 1
    _player_y += _velocity
    if _player_y >= GROUND - PLAYER_SIZE:
        _player_y = GROUND - PLAYER_SIZE
        _velocity = 0
        _jumping = False
    if _player_y < 45:
        _player_y = 45
        _velocity = 0
    _speed = min(8, 4 + _score // 8)
    for ob in _obstacles:
        ob[0] -= _speed
    if _obstacles and _obstacles[0][0] < -30:
        _obstacles.pop(0)
        _score += 1
    if not _obstacles or _obstacles[-1][0] < 190:
        kind = "spike" if (_score % 3 != 2) else "block"
        height = 20 if kind == "spike" else 28 + (_score % 3) * 6
        _obstacles.append([320, kind, height])
    px1, px2 = PLAYER_X + 3, PLAYER_X + PLAYER_SIZE - 3
    py1, py2 = _player_y + 3, _player_y + PLAYER_SIZE - 2
    for ob in _obstacles:
        ox = ob[0]
        if ox < px2 and ox + 22 > px1:
            oy = GROUND - (20 if ob[1] == "spike" else ob[2])
            if py2 > oy + (5 if ob[1] == "spike" else 0):
                _mode = "OVER"
                break

    for ob in _obstacles:
        _draw_obstacle(display, ob)
    _draw_cube(display, PLAYER_X, _player_y)
    _old_player = _player_y
    _draw_score()

    if _mode == "OVER":
        if _score > _best:
            _best = _score
            _save_best()
        _rect(display, 35, 175, 250, 105, BLACK)
        _rect(display, 39, 179, 242, 97, PURPLE)
        _text("GAME OVER", 93, 195, 3, WHITE)
        _text("SCORE " + str(_score), 112, 235, 2, CYAN)
        _text("TAP TO RETRY", 98, 305, 2, YELLOW)

