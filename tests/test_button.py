"""
test_button.py — USER button and backlight test for Heltec Wireless Tracker V2.

Run with:
    mpremote connect /dev/ttyACM0 run firmware_test/tests/test_button.py

What it tests:
  - USER_SW (GPIO 0, active LOW) can be read
  - Backlight (GPIO 21, active LOW) can be toggled
  - Each button press toggles the backlight and prints to the REPL

Press the USER button a few times; Ctrl-C to exit.
"""
import sys, time
sys.path.insert(0, 'src')
import machine
from machine import Pin
from heltec_tracker_v2 import USR_BTN, TFT_BL

btn = Pin(USR_BTN, Pin.IN, Pin.PULL_UP)
bl  = Pin(TFT_BL, Pin.OUT, value=0)  # backlight on

print("[INFO] USER button test. Press USER_SW to toggle backlight.")
state = 0
last = btn.value()
while True:
    v = btn.value()
    if v == 0 and last == 1:
        state = 1 - state
        bl.value(state)
        print("[EVENT] button pressed, backlight =", "ON" if state == 0 else "OFF")
        time.sleep_ms(200)  # simple debounce
    last = v
    time.sleep_ms(20)
