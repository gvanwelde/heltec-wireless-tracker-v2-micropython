"""
test_gnss.py — GNSS bring-up test for Heltec Wireless Tracker V2.

Run with:
    mpremote connect /dev/ttyACM0 run firmware_test/tests/test_gnss.py

What it tests:
  - VEXT_CTRL powers the GNSS rail
  - GNSS_RST pulse resets the UC6580
  - UART2 at 115200 on tx=GPIO34, rx=GPIO33 opens and receives NMEA
  - Parses GNRMC / GNGGA for fix status, satellites, speed, time
  - Runs for 30 s and reports whether valid fixes were seen

Requirements:
  - Custom HELTEC_TRACKER_V2 firmware with PSRAM disabled and
    USB-Serial/JTAG disabled (GPIO 33/34/35 free).
"""
import sys, time
sys.path.insert(0, 'src')
import machine
from machine import Pin, UART
from heltec_tracker_v2 import (
    VEXT_CTRL, GNSS_RST, GNSS_TX, GNSS_RX, GNSS_BAUD,
)

machine.Pin(VEXT_CTRL, Pin.OUT, value=1)
time.sleep_ms(100)

# Reset UC6580: active-low pulse
gnss_rst = Pin(GNSS_RST, Pin.OUT, value=1)
gnss_rst.value(0); time.sleep_ms(100); gnss_rst.value(1)
time.sleep_ms(300)

# UART2: ESP TX=34 -> UC6580 RX_IN, ESP RX=33 -> UC6580 TX_OUT
gps = UART(2, baudrate=GNSS_BAUD, tx=GNSS_RX, rx=GNSS_TX,
           bits=8, parity=None, stop=1, timeout=100, rxbuf=2048)

print("[INFO] UART2 opened at", GNSS_BAUD, "baud")
print("[INFO] listening for NMEA, 30 seconds...")

state = {
    "lines": 0,
    "rmc_ok": 0,
    "gga_ok": 0,
    "fix": 0,
    "sats": 0,
    "speed": 0.0,
    "time": "",
    "module": "",
}

start = time.ticks_ms()
while time.ticks_diff(time.ticks_ms(), start) < 30000:
    if gps.any():
        chunk = gps.read(256)
        if chunk:
            for line in chunk.split(b"\n"):
                if not line:
                    continue
                state["lines"] += 1
                try:
                    s = line.decode("utf-8", "ignore").strip()
                except Exception:
                    continue
                if not s.startswith("$"):
                    continue
                body = s.lstrip("$").split("*")[0]
                parts = body.split(",")
                typ = parts[0]
                if typ in ("GNRMC", "GPRMC"):
                    if len(parts) > 7 and parts[2] == "A" and parts[7]:
                        state["rmc_ok"] += 1
                        state["speed"] = float(parts[7]) * 1.852  # knots -> km/h
                        state["time"] = parts[1]
                elif typ in ("GNGGA", "GPGGA"):
                    if len(parts) > 7:
                        state["fix"] = int(parts[6] or 0)
                        state["sats"] = int(parts[7] or 0)
                        if state["fix"] > 0:
                            state["gga_ok"] += 1
                elif typ.startswith("$P") and "UC6580" in s:
                    state["module"] = s
    time.sleep_ms(50)

print()
print("[RESULT] NMEA lines received:", state["lines"])
print("[RESULT] Valid RMC sentences:", state["rmc_ok"])
print("[RESULT] Valid GGA fixes:    ", state["gga_ok"])
print("[RESULT] Last fix quality:   ", state["fix"])
print("[RESULT] Last satellite count:", state["sats"])
print("[RESULT] Last speed (km/h):  ", state["speed"])
print("[RESULT] Last UTC time:      ", state["time"])
if state["module"]:
    print("[RESULT] Module string:      ", state["module"])

if state["lines"] > 0 and state["rmc_ok"] > 0:
    print("[PASS] GNSS UART/NMEA works")
else:
    print("[FAIL] No usable NMEA traffic")
