"""
test_cpu.py — CPU frequency and basic system health test.

Run with:
    mpremote connect /dev/ttyACM0 run firmware_test/tests/test_cpu.py

What it tests:
  - machine.freq() can raise CPU to 240 MHz
  - MicroPython version / platform info is printed
  - Free heap is reported
"""
import sys, machine, gc

print("[INFO] platform:", sys.platform)
print("[INFO] version:  ", sys.version)
print("[INFO] initial freq:", machine.freq())

try:
    machine.freq(240_000_000)
    print("[INFO] set freq to:", machine.freq())
    print("[PASS] CPU frequency set to 240 MHz")
except Exception as e:
    print("[FAIL] could not set CPU freq:", e)

gc.collect()
print("[INFO] free heap:", gc.mem_free())
