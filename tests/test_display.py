"""
test_display.py — display smoke test for Heltec Wireless Tracker V2.

Run with:
    mpremote connect /dev/ttyACM0 run firmware_test/tests/test_display.py

What it tests:
  - VEXT_CTRL powers the panel rail
  - SPI2 with miso=Pin(2) initialises
  - ST7735S driver init and full-GRAM clear
  - All six rotations 0..5 render a numbered quadrant pattern
  - Backlight toggles

A PASS means every orientation fills the glass with the quadrant markers
in the correct corners and no black band appears.
"""
import sys, time
sys.path.insert(0, 'src')
import machine
from machine import Pin, SPI
from heltec_tracker_v2 import (
    TFT_CS, TFT_SCLK, TFT_MOSI, TFT_RS, TFT_RST, TFT_BL, VEXT_CTRL,
)
from st7735s import ST7735S

machine.Pin(VEXT_CTRL, Pin.OUT, value=1)
time.sleep_ms(100)

spi = SPI(2, baudrate=20_000_000, polarity=0, phase=0,
          sck=Pin(TFT_SCLK), mosi=Pin(TFT_MOSI), miso=Pin(2))

tft = ST7735S(spi,
              cs=Pin(TFT_CS, Pin.OUT, value=1),
              dc=Pin(TFT_RS, Pin.OUT, value=0),
              rst=Pin(TFT_RST, Pin.OUT, value=1),
              bl=Pin(TFT_BL, Pin.OUT, value=0),
              width=80, height=160,
              xstart=26, ystart=0,
              rotation=0)

print("[PASS] driver init, backlight on")

# Quadrant marker pattern
def draw_quadrants():
    w, h = tft.width, tft.height
    tft.fill(0x0000)
    qw, qh = w // 2, h // 2
    tft.fill_rect(0, 0, qw, qh, 0xF800)      # TL red (1)
    tft.fill_rect(qw, 0, w - qw, qh, 0x07E0) # TR green (2)
    tft.fill_rect(0, qh, qw, h - qh, 0x001F) # BL blue (3)
    tft.fill_rect(qw, qh, w - qw, h - qh, 0xFFFF) # BR white (4)
    tft.text8x8(4, 4, "1", 0xFFFF, None)
    tft.text8x8(w - 12, 4, "2", 0x0000, None)
    tft.text8x8(4, h - 12, "3", 0xFFFF, None)
    tft.text8x8(w - 12, h - 12, "4", 0x0000, None)

for rot in range(6):
    tft.set_rotation(rot)
    draw_quadrants()
    print("[TEST] rotation", rot, "w=", tft.width, "h=", tft.height)
    time.sleep(2)

# Backlight toggle test
print("[TEST] backlight toggle")
for _ in range(4):
    tft.backlight(False); time.sleep_ms(300)
    tft.backlight(True);  time.sleep_ms(300)

print("[PASS] display test complete")
