"""
test_wifi.py — Wi-Fi radio smoke test for Heltec Wireless Tracker V2.

Run with:
    mpremote connect /dev/ttyACM0 run firmware_test/tests/test_wifi.py

What it tests:
  - network.WLAN STA_IF can be enabled
  - Scans for nearby APs and prints SSID/RSSI
  - Does NOT attempt to connect to a network
"""
import sys, time
sys.path.insert(0, 'src')
import network

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
time.sleep_ms(500)

aps = wlan.scan()
print("[RESULT] found %d access points" % len(aps))
for ap in aps[:10]:
    ssid = ap[0].decode("utf-8", "ignore")
    rssi = ap[3]
    print("  %-32s %d dBm" % (ssid, rssi))

if len(aps) > 0:
    print("[PASS] Wi-Fi STA scans successfully")
else:
    print("[WARN] no APs seen (normal in a shielded room)")

wlan.active(False)
