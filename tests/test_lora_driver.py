"""
test_lora_driver.py — initialize the SX1262 LoRa driver on the Heltec
Wireless Tracker V2.

The SX1262 SPI bus is GPIO 8/9/10/11 (SS/SCK/MOSI/MISO).  Because this
is *not* a hardware SPI exposed by MicroPython on the S3, we use SoftSPI.
The front-end PA is enabled via VFEM_Ctrl (GPIO 7).
"""
import sys, time
sys.path.insert(0, 'src')
import machine
from machine import Pin
from heltec_tracker_v2 import (
    VEXT_CTRL,
    LORA_PA_POWER,
    LoRa_NSS, LoRa_RST, LoRa_BUSY, LoRa_DIO1,
    LoRa_SCK, LoRa_MOSI, LoRa_MISO,
)
from sx1262 import SX1262

# Power up the board's 3.3V rail and LoRa front-end.
machine.Pin(VEXT_CTRL, Pin.OUT, value=1)
Pin(LORA_PA_POWER, Pin.OUT, value=1)
time.sleep_ms(200)

print("[INFO] creating SX1262 on SoftSPI")
lora = SX1262(
    spi_bus=-1,                  # force SoftSPI
    clk=LoRa_SCK, mosi=LoRa_MOSI, miso=LoRa_MISO,
    cs=LoRa_NSS, irq=LoRa_DIO1, rst=LoRa_RST, gpio=LoRa_BUSY
)

print("[INFO] begin LoRa 868 MHz")
try:
    lora.begin(
        freq=868.0,
        bw=125.0,
        sf=9,
        cr=7,
        syncWord=0x12,
        power=14,
        currentLimit=60.0,
        preambleLength=8,
        implicit=False,
        crcOn=True,
        txIq=False,
        rxIq=False,
        tcxoVoltage=1.6,
        useRegulatorLDO=True,
        blocking=True,
    )
    print("[PASS] SX1262 init OK")
except Exception as e:
    import sys
    sys.print_exception(e)
    print("[FAIL] SX1262 init failed")
