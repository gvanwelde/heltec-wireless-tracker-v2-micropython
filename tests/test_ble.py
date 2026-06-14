"""
test_ble.py — BLE radio presence test for Heltec Wireless Tracker V2.

Run with:
    mpremote connect /dev/ttyACM0 run firmware_test/tests/test_ble.py

What it tests:
  - bluetooth.BLE can be instantiated
  - The controller accepts a reset and reports its MAC address
  - Does NOT start active scanning/advertising by default
"""
import sys
sys.path.insert(0, 'src')
import bluetooth
import machine

try:
    ble = bluetooth.BLE()
    ble.active(True)
    mac = ble.config("mac")
    print("[RESULT] BLE MAC:", ":".join("%02x" % b for b in mac[1]))
    print("[PASS] BLE controller active")
    ble.active(False)
except Exception as e:
    print("[FAIL] BLE error:", e)
