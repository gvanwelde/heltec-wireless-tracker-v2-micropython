"""
test_lora_tx.py — send a LoRa packet with the SX1262 driver.
"""
import sys, time
sys.path.insert(0, 'src')
import machine
from machine import Pin
from heltec_tracker_v2 import (
    VEXT_CTRL, LORA_PA_POWER,
    LoRa_NSS, LoRa_RST, LoRa_BUSY, LoRa_DIO1,
    LoRa_SCK, LoRa_MOSI, LoRa_MISO,
)
from sx1262 import SX1262

machine.Pin(VEXT_CTRL, Pin.OUT, value=1)
Pin(LORA_PA_POWER, Pin.OUT, value=1)
time.sleep_ms(200)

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

payload = b"HELTEC-Tracker-V2"
print("[INFO] TX payload:", payload)
lora.send(payload)
print("[PASS] TX done")
