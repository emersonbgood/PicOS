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
