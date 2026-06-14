"""
test_lora.py — SX1262 SPI presence test for Heltec Wireless Tracker V2.

Run with:
    mpremote connect /dev/ttyACM0 run firmware_test/tests/test_lora.py

What it tests:
  - VEXT_CTRL / VFEM_CTRL power up the LoRa front-end
  - SoftSPI on the SUBSPI pins (SCK=36, MOSI=37, MISO=33) reaches the SX1262
  - Reads the SX1262 STATUS register and checks the chip mode bits

This is a bring-up / wiring test, not a full LoRa stack.
"""
import sys, time
sys.path.insert(0, 'src')
import machine
from machine import Pin, SoftSPI
from heltec_tracker_v2 import (
    VEXT_CTRL, VFEM_CTRL,
    LoRa_NSS, LoRa_RST, LoRa_BUSY, LoRa_DIO1,
    LoRa_SCK, LoRa_MOSI, LoRa_MISO,
)

machine.Pin(VEXT_CTRL, Pin.OUT, value=1)
Pin(VFEM_CTRL, Pin.OUT, value=1)
time.sleep_ms(200)

nss  = Pin(LoRa_NSS, Pin.OUT, value=1)
rst  = Pin(LoRa_RST, Pin.OUT, value=1)
busy = Pin(LoRa_BUSY, Pin.IN)
dio1 = Pin(LoRa_DIO1, Pin.IN)

# SX1262 is on the SUBSPI bus, which is not exposed as a hardware SPI
# channel in MicroPython, so we use SoftSPI.  Keep the speed low for
# reliable bit-banged edges.
spi = SoftSPI(baudrate=100_000, polarity=0, phase=0,
              sck=Pin(LoRa_SCK), mosi=Pin(LoRa_MOSI), miso=Pin(LoRa_MISO))

def wait_busy(timeout_ms=1000):
    t0 = time.ticks_ms()
    while busy.value() == 1 and time.ticks_diff(time.ticks_ms(), t0) < timeout_ms:
        time.sleep_ms(1)
    return busy.value()

def cmd(cmd_bytes, resp_len=0):
    wait_busy()
    nss.value(0)
    spi.write(cmd_bytes)
    out = None
    if resp_len:
        out = bytearray(resp_len)
        spi.readinto(out, 0x00)
    nss.value(1)
    return out

# Cold reset: keep RESET low ≥ 200 us, then wait ≥ 10 ms.
print("[INFO] cold-resetting SX1262")
rst.value(0)
time.sleep_ms(200)
rst.value(1)
time.sleep_ms(200)

print("[INFO] BUSY =", wait_busy(2000))

# SetStandby RC
cmd(bytes([0x80, 0x00]))
time.sleep_ms(50)

# GetStatus: response follows on MISO during the dummy byte after the command.
status = cmd(bytes([0xC0]), 1)
print("[RESULT] SX1262 STATUS: 0x%02x" % (status[0] if status else 0xFF))
chip_mode = (status[0] >> 4) & 0x07
cmd_status = (status[0] >> 1) & 0x07
print("[RESULT] chip mode: %d (2=STBY_RC,3=STBY_XOSC,4=FS,5=RX,6=TX)" % chip_mode)
print("[RESULT] cmd status: %d" % cmd_status)

if chip_mode in (2, 3, 4, 5, 6):
    print("[PASS] SX1262 responds on SUBSPI")
else:
    print("[FAIL] SX1262 status looks wrong")

print("[INFO] DIO1=", dio1.value(), "BUSY=", busy.value())
