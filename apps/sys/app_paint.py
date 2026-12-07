import __main__
APP_NAME,ICON_IMAGE,ICON_COLOR="MY APP","icon_myapp.txt",0x03DF
desc="Short description shown in the PicOS App Store."
DISABLE_HOME_SWIPE=False  # Set True for full-screen swipe games
DATA_DIR=__main__.get_data_dir("myapp")

def load_ui(dw,txt):
    dw.draw_rect(0,55,320,425,0);txt("Hello PicOS!",20,70,2,0xFFFF)
    dw.draw_rect(20,110,140,44,0x07E0);txt("TAP ME",42,124,2,0)
def handle_touch(x,y,dw,txt):
    if 20<=x<=160 and 110<=y<=154:
        dw.draw_rect(20,170,280,30,0);txt("Button tapped!",20,175,2,0xFFE0)
def handle_drag(x,y,dw,txt):pass
def handle_swipe(x1,y1,x2,y2,dw,txt):
    dx,dy=x2-x1,y2-y1
    d=("RIGHT"if dx>0 else"LEFT")if abs(dx)>abs(dy)else("DOWN"if dy>0 else"UP")
    dw.draw_rect(20,210,280,30,0);txt("Swiped "+d,20,215,2,0x07FF)
def update(dw,txt):pass
