# Heltec Wireless Tracker V2 MicroPython Firmware v0.1.0

First public release of the bring-up / test firmware for the Heltec Wireless Tracker V2.

## Supported hardware

- Heltec Wireless Tracker V2 (ESP32-S3FN8, 8 MB flash)

## What works

- ST7735S 80×160 TFT in portrait and landscape, all rotations, no black band
- UC6580 multi-GNSS receiver (NMEA 115200 baud)
- SX1262 LoRa transceiver — driver init and TX verified
- Battery voltage ADC (reads only when a battery is connected)
- USER button + backlight control
- Wi-Fi STA scan
- BLE controller MAC read

## Firmware changes vs stock MicroPython

- Disabled external Octal PSRAM (`CONFIG_SPIRAM=n`) — frees GPIO 33-40
- Disabled USB-Serial/JTAG peripheral — frees GPIO 43/44
- TinyUSB CDC REPL on USB-C (`/dev/ttyACM0`)

## Files in this release

- `firmware/heltec-tracker-v2-micropython-v0.1.0.bin` — prebuilt firmware image
  - MD5: `6a0058673424220007ee1fa4e8b31472`
- `src/` — MicroPython application and drivers
- `tests/` — peripheral smoke tests
- `board/HELTEC_TRACKER_V2/` — MicroPython board definition for rebuilding the firmware

## Flash command

```bash
python3 -m esptool --chip esp32s3 -p /dev/ttyACM0 -b 460800 \
    --before default-reset --after hard-reset write_flash \
    0x0 firmware/heltec-tracker-v2-micropython-v0.1.0.bin
```

## Third-party software

- SX1262 driver derived from `micropySX126X` (MIT) — see `THIRD_PARTY.md`
- ST7735S driver structure derived from Adafruit ST7735 libraries (MIT) — see `THIRD_PARTY.md`

## Notes

This repository is the hardware bring-up foundation for the separate **dragracer**
drag-race timer / speed-trap application.  The dragracer application will be
published in its own repository.
