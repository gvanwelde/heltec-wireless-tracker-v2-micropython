# MicroPython board definition — Heltec Wireless Tracker V2

This directory contains the board definition needed to build the custom
MicroPython firmware for the Heltec Wireless Tracker V2 (ESP32-S3FN8).

## What the board definition does

- Disables the external 8 MB Octal PSRAM (`CONFIG_SPIRAM=n`).  Its data bus
  shares GPIO 33-40 with the GNSS, TFT and LoRa peripherals, so it must be off.
- Disables the USB-Serial/JTAG peripheral (`CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=n`)
  to free GPIO 43/44 for UART0.
- Enables TinyUSB CDC so the USB-C REPL still works on `/dev/ttyACM0`.
- Targets the 8 MB quad-SPI flash of the ESP32-S3FN8.
- Defaults the CPU to 240 MHz.
- Uses an 8 MB partition table with a large FAT filesystem for user code.

## How to build

Copy this whole `HELTEC_TRACKER_V2` directory into the MicroPython ESP32 board
folder, then build:

```bash
cd /path/to/micropython/ports/esp32
mkdir -p boards

cp -r /path/to/this/repo/firmware_test/board/HELTEC_TRACKER_V2 boards/

make BOARD=HELTEC_TRACKER_V2 submodules
make BOARD=HELTEC_TRACKER_V2 -j$(nproc)
```

The merged firmware image can be produced with `esptool.py merge-bin`:

```bash
cd build-HELTEC_TRACKER_V2
python3 -m esptool --chip esp32s3 merge-bin \
    --flash-mode dio --flash-freq 80m --flash-size 8MB \
    -o heltec-tracker-v2-micropython.bin \
    0x0     bootloader/bootloader.bin \
    0x8000  partition_table/partition-table.bin \
    0x10000 micropython.bin
```

Flash it:

```bash
python3 -m esptool --chip esp32s3 -p /dev/ttyACM0 -b 460800 \
    --before default-reset --after hard-reset write_flash \
    0x0 heltec-tracker-v2-micropython.bin
```

## Source tree used by this project

The firmware was originally built from a custom MicroPython source tree at
`../mp-build/ports/esp32` relative to the parent dragracer project.  If that tree
is not available, use any recent MicroPython v1.27+ ESP32-S3 source tree and drop
this board definition into `ports/esp32/boards/`.
