from machine import Pin, SPI, I2C
import time

LCD_WIDTH = 320
LCD_HEIGHT = 480
I2C_SDA = 6
I2C_SDL = 7
I2C_IRQ = 8
I2C_RST = 5
LCD_DC = 14
LCD_CS = 9
SCK = 10
MOSI = 11
MISO = 12
LCD_RST = 13
LCD_BL = 15

class lcd_st7796:
    def __init__(self, spi_bus=None, headless=False):
        self.width = LCD_WIDTH
        self.height = LCD_HEIGHT
        self.headless = headless
        if self.headless:
            print("[HW] Display not detected -> Console UI logging enabled.")
            return
        self.cs = Pin(LCD_CS, Pin.OUT, value=1)
        self.rst = Pin(LCD_RST, Pin.OUT, value=1)
        self.dc = Pin(LCD_DC, Pin.OUT, value=1)
        self.bl = Pin(LCD_BL, Pin.OUT, value=1)
        self.bus = spi_bus if spi_bus else SPI(1, 20_000_000, polarity=0, phase=0, sck=Pin(SCK), mosi=Pin(MOSI), miso=Pin(MISO))
        self.lcd_init()

    def write_cmd(self, cmd):
        if self.headless: return
        self.dc(0); self.cs(0); self.bus.write(bytearray([cmd])); self.cs(1)

    def write_data(self, buf):
        if self.headless: return
        self.dc(1); self.cs(0)
        self.bus.write(bytearray([buf]) if isinstance(buf, int) else buf)
        self.cs(1)

    def lcd_init(self):
        if self.headless: return
        self.rst(0); time.sleep_ms(100); self.rst(1); time.sleep_ms(10)
        for cmd, data in (
            (0x11, None), (0x36, 0x48), (0x3A, 0x05), (0xF0, 0xC3), (0xF0, 0x96),
            (0xB4, 0x01), (0xB7, 0xC6), (0xC0, b'\x80\x45'), (0xC1, 0x13), (0xC2, 0xA7),
            (0xC5, 0x0A), (0xE8, b'\x40\x8A\x00\x00\x29\x19\xA5\x33'),
            (0xE0, b'\xD0\x08\x0F\x06\x06\x33\x30\x33\x47\x17\x13\x13\x2B\x31'),
            (0xE1, b'\xD0\x0A\x11\x0B\x09\x07\x2F\x33\x47\x38\x15\x16\x2C\x32'),
            (0xF0, 0x3C), (0xF0, 0x69),
        ):
            self.write_cmd(cmd)
            if cmd == 0x11: time.sleep_ms(120)
            elif data is not None: self.write_data(data)
        time.sleep_ms(120); self.write_cmd(0x21); self.write_cmd(0x29)

    def set_windows(self, x0, y0, x1, y1):
        if self.headless: return
        self.write_cmd(0x2A); self.write_data(bytearray([x0 >> 8, x0 & 0xFF, x1 >> 8, x1 & 0xFF]))
        self.write_cmd(0x2B); self.write_data(bytearray([y0 >> 8, y0 & 0xFF, y1 >> 8, y1 & 0xFF]))
        self.write_cmd(0x2C)

    def draw_point(self, x, y, color):
        if self.headless: return
        self.set_windows(x, y, x, y)
        self.write_data(bytearray([color >> 8, color & 0xFF]))

    def draw_square(self, x, y, s, color):
        if self.headless:
            # Only log UI-sized boxes (skip tiny 4px font/brush dots)
            if s >= 15:
                print(f"[BOX] ({x},{y}) {s}x{s} color={hex(color)}")
            return
        x_end, y_end = min(LCD_WIDTH - 1, x + s), min(LCD_HEIGHT - 1, y + s)
        w, h = x_end - x + 1, y_end - y + 1
        if w <= 0 or h <= 0: return
        self.set_windows(x, y, x_end, y_end)
        row_buf = bytes([color >> 8, color & 0xFF]) * w
        self.dc(1); self.cs(0)
        for _ in range(h): self.bus.write(row_buf)
        self.cs(1)

    def lcd_fill(self, color):
        if self.headless:
            print(f"\n--- [SCREEN CLEAR color={hex(color)}] ---")
            return
        self.draw_square(0, 0, max(LCD_WIDTH, LCD_HEIGHT), color)
    def draw_rect(self, x, y, w, h, color):
        if self.headless or w <= 0 or h <= 0:
            return
        x0 = max(0, int(x))
        y0 = max(0, int(y))
        x1 = min(LCD_WIDTH, int(x + w))
        y1 = min(LCD_HEIGHT, int(y + h))
        if x0 >= x1 or y0 >= y1:
            return

        row_w = x1 - x0
        row_h = y1 - y0
        row_buf = bytes([color >> 8, color & 0xFF]) * row_w
        self.set_windows(x0, y0, x1 - 1, y1 - 1)
        self.dc(1)
        self.cs(0)
        for _ in range(row_h):
            self.bus.write(row_buf)
        self.cs(1)

class touch_ft6336u:
    def __init__(self, device_addr=0x38, i2c_num=1, i2c_sda=I2C_SDA, i2c_scl=I2C_SDL, irq_pin=I2C_IRQ, rst_pin=I2C_RST):
        self.bus = I2C(id=i2c_num, scl=Pin(i2c_scl), sda=Pin(i2c_sda), freq=400_000)
        self.device_addr = device_addr
        self.point_count = 0
        self.coordinates = [{"x": 0, "y": 0}]
        # Check if touch controller responds on I2C
        self.headless = device_addr not in self.bus.scan()
        if self.headless:
            return
        self.int = Pin(irq_pin, Pin.IN, Pin.PULL_UP)
        self.rst = Pin(rst_pin, Pin.OUT)
        self.reset()
        self.int.irq(handler=self.int_cb, trigger=Pin.IRQ_FALLING)

    def int_cb(self, pin):
        self.read_touch_data()

    def reset(self):
        self.rst(1); time.sleep_ms(50); self.rst(0); time.sleep_ms(50); self.rst(1); time.sleep_ms(100)

    def read_bytes(self, reg_addr, length):
        try:
            self.bus.writeto(self.device_addr, bytes([reg_addr]))
            return self.bus.readfrom(self.device_addr, length)
        except Exception:
            return None

    def read_touch_data(self):
        if self.headless: return
        buf = self.read_bytes(0x02, 1)
        if buf and (buf[0] & 0x0F) > 0:
            self.point_count = 1
            xy = self.read_bytes(0x03, 4)
            if xy:
                self.coordinates[0]["x"] = ((xy[0] & 0x0F) << 8) | xy[1]
                self.coordinates[0]["y"] = ((xy[2] & 0x0F) << 8) | xy[3]

    def inject_touch(self, x, y):
        self.coordinates[0]["x"] = x
        self.coordinates[0]["y"] = y
        self.point_count = 1

    def get_touch_xy(self):
        if self.point_count:
            self.point_count = 0
            return self.coordinates
        return None

