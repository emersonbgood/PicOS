import socket,ssl,json
APP_NAME,ICON_IMAGE,ICON_COLOR="WEATHER","icon_weather.txt",0x03DF
SKY,CARD,WH,YL,DK,MT=0x03DF,0x02B7,0xFFFF,0xFFE0,0x18E3,0xDEFB
use_f=True
data=None

WMO={0:"Clear Sky",1:"Mostly Clear",2:"Partly Cloudy",3:"Overcast",45:"Foggy",48:"Icy Fog",51:"Light Drizzle",61:"Light Rain",63:"Rain",65:"Heavy Rain",71:"Light Snow",73:"Snow",80:"Rain Showers",95:"Thunderstorm"}

def fetch_wx():
    global data
    try:
        host="api."+"open-meteo.com"
        ai=socket.getaddrinfo(host,443)[0][-1]
        s=socket.socket();s.settimeout(8);s.connect(ai)
        ss=ssl.wrap_socket(s,server_hostname=host)
        path="/v1/forecast?latitude=32.37&longitude=-86.30&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m&daily=temperature_2m_max,temperature_2m_min&temperature_unit=fahrenheit&wind_speed_unit=mph&timezone=America%2FChicago&forecast_days=3"
        ss.write(f"GET {path} HTTP/1.0\r\nHost: {host}\r\nUser-Agent: PicOS\r\nConnection: close\r\n\r\n".encode())
        while True:
            h=ss.readline()
            if not h or h==b"\r\n":break
        cs=[]
        while True:
            d=ss.read(512)
            if not d:break
            cs.append(d)
        ss.close();s.close()
        data=json.loads(b"".join(cs).decode("utf-8","ignore"))
        return True
    except Exception as e:
        print("WX err:",e);return False


def fmt(t_f):
    v=t_f if use_f else(t_f-32)*5/9
    return f"{int(round(v))}{'F'if use_f else'C'}"

def draw_wx(dw,txt):
    dw.draw_rect(0,55,320,425,SKY)
    txt("Montgomery",16,66,2,WH)
    dw.draw_rect(224,62,40,28,CARD);txt("F/C",228,69,1,WH)
    dw.draw_rect(270,62,40,28,CARD);txt("REF",274,69,1,YL)

    if not data:
        txt("OFFLINE / ERR",55,210,2,YL);return

    cur=data["current"];dly=data["daily"]
    code=cur.get("weather_code",0)
    txt(fmt(cur["temperature_2m"]),20,106,4,WH)
    txt(WMO.get(code,"Cloudy"),20,152,2,YL)

    # Details Card (Humidity & Wind)
    dw.draw_rect(16,188,288,68,CARD)
    txt(f"Humidity: {cur['relative_humidity_2m']}%",28,200,2,WH)
    txt(f"Wind: {int(round(cur['wind_speed_10m']))} mph",28,228,2,MT)

    # 3-Day High / Low Forecast
    dw.draw_rect(16,270,288,185,CARD)
    txt("3-DAY FORECAST",28,282,2,YL)
    lbls=["Today","Tomorrow","Day 3"]
    for i in range(3):
        ry=318+i*44
        dw.draw_rect(26,ry-4,268,2,SKY)
        txt(lbls[i],28,ry+8,2,WH)
        hi=fmt(dly["temperature_2m_max"][i])
        lo=fmt(dly["temperature_2m_min"][i])
        txt(f"H:{hi} L:{lo}",165,ry+8,2,MT)

def load_ui(dw,txt):
    dw.draw_rect(0,55,320,425,SKY)
    txt("Montgomery",16,66,2,WH)
    txt("Loading...",85,210,2,MT)
    fetch_wx();draw_wx(dw,txt)

def handle_touch(x,y,dw,txt):
    global use_f
    if 62<=y<=90:
        if 224<=x<=264:use_f=not use_f;draw_wx(dw,txt)
        elif 270<=x<=310:load_ui(dw,txt)
