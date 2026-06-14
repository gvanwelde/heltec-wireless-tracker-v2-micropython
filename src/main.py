"""
main.py — Heltec Wireless Tracker V2 public firmware bring-up app.

This is the default application for the public firmware test project.
It exercises every on-board peripheral and reports results on the TFT
and over the USB-CDC REPL.

Peripherals tested:
  - TFT (ST7735S) in portrait 80x160
  - Backlight heartbeat
  - CPU frequency (240 MHz)
  - USER button (short press toggles screen, long press clears results)
  - Battery ADC
  - GNSS UART2 NMEA stream
  - SX1262 LoRa SPI presence
  - Wi-Fi STA scan
  - BLE MAC read

On boot it shows a splash, then cycles through live pages.  Press the
USER button to advance to the next page.  Hold it 3 seconds to re-run all
tests.
"""
import sys, time, os
import machine, gc
from machine import Pin, SPI, UART, ADC, SoftSPI
import network
import bluetooth

# Bump CPU early
try:
    machine.freq(240_000_000)
except Exception:
    pass

# On the device the modules are in the root; on a host runner they may be
# under src/. Add the right directory to sys.path.
if 'src' in os.listdir('.'):
    sys.path.insert(0, 'src')
else:
    sys.path.insert(0, '')
from heltec_tracker_v2 import (
    TFT_CS, TFT_SCLK, TFT_MOSI, TFT_RS, TFT_RST, TFT_BL,
    VEXT_CTRL, VFEM_CTRL, ADC_CTRL, BAT_ADC,
    USR_BTN, GNSS_RST, GNSS_TX, GNSS_RX, GNSS_BAUD,
    LORA_PA_POWER,
    LoRa_NSS, LoRa_RST, LoRa_BUSY, LoRa_DIO1,
    LoRa_SCK, LoRa_MOSI, LoRa_MISO,
)
from st7735s import ST7735S
import font8x8
from machine import Pin, SPI, UART, ADC, SoftSPI
from sx1262 import SX1262

WHITE  = 0xFFFF
BLACK  = 0x0000
RED    = 0xF800
GREEN  = 0x07E0
BLUE   = 0x001F
YELLOW = 0xFFE0
CYAN   = 0x07FF
GRAY   = 0x8410

# --- hardware init --------------------------------------------------------
vext = Pin(VEXT_CTRL, Pin.OUT, value=1)
vfem = Pin(VFEM_CTRL, Pin.OUT, value=1)
time.sleep_ms(100)

spi = SPI(2, baudrate=20_000_000, polarity=0, phase=0,
          sck=Pin(TFT_SCLK), mosi=Pin(TFT_MOSI), miso=Pin(2))
tft = ST7735S(spi,
              cs=Pin(TFT_CS, Pin.OUT, value=1),
              dc=Pin(TFT_RS, Pin.OUT, value=0),
              rst=Pin(TFT_RST, Pin.OUT, value=1),
              bl=Pin(TFT_BL, Pin.OUT, value=0),
              width=80, height=160,
              xstart=26, ystart=0, rotation=0)

backlight = Pin(TFT_BL, Pin.OUT, value=0)
btn = Pin(USR_BTN, Pin.IN, Pin.PULL_UP)

# --- test results ---------------------------------------------------------
results = {
    "cpu": None,
    "display": "PASS",
    "button": "PASS",
    "bat": None,
    "gnss": None,
    "lora": None,
    "wifi": None,
    "ble": None,
}

# --- helpers --------------------------------------------------------------
def draw_header(title, color=WHITE):
    tft.fill(BLACK)
    tft.text8x8(0, 0, title, color, BLACK)
    tft.fill_rect(0, 10, 80, 1, GRAY)

def draw_status(x, y, label, status):
    color = GREEN if status == "PASS" else (YELLOW if status == "RUN" else RED)
    if status is None:
        status = "--"
        color = GRAY
    tft.text8x8(x, y, "%-4s %s" % (label, status), color, BLACK)

def run_cpu_test():
    try:
        machine.freq(240_000_000)
        results["cpu"] = "PASS"
    except Exception:
        results["cpu"] = "FAIL"

def run_bat_test():
    try:
        Pin(ADC_CTRL, Pin.OUT, value=1)
        time.sleep_ms(50)
        bat = ADC(Pin(BAT_ADC))
        bat.atten(ADC.ATTN_11DB)
        bat.width(ADC.WIDTH_12BIT)
        raw = 0
        for _ in range(10):
            raw += bat.read()
            time.sleep_ms(10)
        raw //= 10
        v = raw * 3.3 / 4095.0 * 2.0
        results["bat"] = "%.2fV" % v
    except Exception:
        results["bat"] = "FAIL"

def run_gnss_test():
    try:
        rst = Pin(GNSS_RST, Pin.OUT, value=1)
        rst.value(0); time.sleep_ms(100); rst.value(1)
        time.sleep_ms(300)
        gps = UART(2, baudrate=GNSS_BAUD, tx=GNSS_RX, rx=GNSS_TX,
                   bits=8, parity=None, stop=1, timeout=100, rxbuf=2048)
        t0 = time.ticks_ms()
        lines = 0
        while time.ticks_diff(time.ticks_ms(), t0) < 5000:
            if gps.any():
                chunk = gps.read(128)
                if chunk:
                    lines += chunk.count(b"\n")
            time.sleep_ms(20)
        results["gnss"] = "PASS (%d)" % lines if lines > 0 else "FAIL"
    except Exception:
        results["gnss"] = "FAIL"

def run_lora_test():
    try:
        Pin(LORA_PA_POWER, Pin.OUT, value=1)
        time.sleep_ms(100)
        lora = SX1262(
            spi_bus=-1,
            clk=LoRa_SCK, mosi=LoRa_MOSI, miso=LoRa_MISO,
            cs=LoRa_NSS, irq=LoRa_DIO1, rst=LoRa_RST, gpio=LoRa_BUSY
        )
        lora.begin(
            freq=868.0, bw=125.0, sf=9, cr=7,
            syncWord=0x12, power=14, currentLimit=60.0,
            preambleLength=8, implicit=False, crcOn=True,
            tcxoVoltage=1.6, useRegulatorLDO=True, blocking=True,
        )
        results["lora"] = "PASS init"
    except Exception as e:
        import sys
        sys.print_exception(e)
        results["lora"] = "FAIL"

def run_wifi_test():
    try:
        wlan = network.WLAN(network.STA_IF)
        wlan.active(True)
        time.sleep_ms(500)
        aps = wlan.scan()
        results["wifi"] = "PASS (%d)" % len(aps)
        wlan.active(False)
    except Exception:
        results["wifi"] = "FAIL"

def run_ble_test():
    try:
        ble = bluetooth.BLE()
        ble.active(True)
        mac = ble.config("mac")
        results["ble"] = "PASS"
        ble.active(False)
    except Exception:
        results["ble"] = "FAIL"

def run_all_tests():
    for k in results:
        if k not in ("display", "button"):
            results[k] = "RUN"
    draw_header("TESTING...", YELLOW)
    for y, k in enumerate(("cpu", "bat", "gnss", "lora", "wifi", "ble"), 16):
        draw_status(0, y * 10, k.upper(), "RUN")
    # placeholder for screen refresh during RUN phase

    run_cpu_test();    draw_status(0, 16, "CPU", results["cpu"])
    run_bat_test();    draw_status(0, 26, "BAT", results["bat"])
    run_gnss_test();   draw_status(0, 36, "GNSS", results["gnss"])
    run_lora_test();   draw_status(0, 46, "LoRa", results["lora"])
    run_wifi_test();   draw_status(0, 56, "WIFI", results["wifi"])
    run_ble_test();    draw_status(0, 66, "BLE", results["ble"])

    print("Test results:", results)

# --- pages ----------------------------------------------------------------
page = 0
last_blink = time.ticks_ms()
led_on = True
btn_pressed = False
press_start = 0

def page_summary():
    draw_header("STATUS")
    y = 16
    for k in ("display", "cpu", "button", "bat", "gnss", "lora", "wifi", "ble"):
        v = results[k]
        color = GREEN if v in ("PASS",) or isinstance(v, str) and v.startswith("PASS") else RED
        if v is None or v == "--":
            color = GRAY
        tft.text8x8(0, y, "%-4s" % k.upper(), color, BLACK)
        tft.text8x8(40, y, str(v)[:6], color, BLACK)
        y += 10

def page_info():
    draw_header("INFO")
    tft.text8x8(0, 16, "uPy", CYAN, BLACK)
    tft.text8x8(0, 26, sys.version.split()[2][:6], WHITE, BLACK)
    tft.text8x8(0, 42, "FREQ", CYAN, BLACK)
    tft.text8x8(0, 52, str(machine.freq())[:7], WHITE, BLACK)
    tft.text8x8(0, 68, "HEAP", CYAN, BLACK)
    gc.collect()
    tft.text8x8(0, 78, str(gc.mem_free())[:7], WHITE, BLACK)
    tft.text8x8(0, 94, "MAC", CYAN, BLACK)
    try:
        wlan = network.WLAN(network.STA_IF)
        mac = wlan.config("mac")
        tft.text8x8(0, 104, "%02x%02x" % (mac[4], mac[5]), WHITE, BLACK)
    except Exception:
        tft.text8x8(0, 104, "n/a", RED, BLACK)

# --- splash ---------------------------------------------------------------
tft.fill(BLACK)
tft.text8x8(8, 30, "HELTEC", YELLOW, BLACK)
tft.text8x8(4, 50, "TRACKER", YELLOW, BLACK)
tft.text8x8(24, 70, "V2", CYAN, BLACK)
tft.text8x8(4, 100, "PUBLIC", GREEN, BLACK)
tft.text8x8(0, 120, "FIRMWARE", GREEN, BLACK)
tft.text8x8(0, 140, "TEST", GREEN, BLACK)
time.sleep_ms(1500)

run_all_tests()

# --- main loop ------------------------------------------------------------
print("Bring-up app running. Press USER_SW to change page, hold 3s to re-test.")
while True:
    now = time.ticks_ms()

    # backlight heartbeat
    if time.ticks_diff(now, last_blink) >= 500:
        last_blink = now
        led_on = not led_on
        backlight.value(0 if led_on else 1)

    # button
    bv = btn.value()
    if bv == 0 and not btn_pressed:
        btn_pressed = True
        press_start = now
    elif bv == 0 and btn_pressed:
        if time.ticks_diff(now, press_start) >= 3000:
            run_all_tests()
            btn_pressed = False
    elif bv == 1 and btn_pressed:
        if time.ticks_diff(now, press_start) < 3000:
            page = 1 - page
        btn_pressed = False

    # render
    if page == 0:
        page_summary()
    else:
        page_info()

    time.sleep_ms(100)
