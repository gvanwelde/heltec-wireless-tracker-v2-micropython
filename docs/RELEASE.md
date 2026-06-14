# Release Checklist — Heltec Wireless Tracker V2 MicroPython Firmware

## Legal / attribution

- [ ] `LICENSE` file present at repo root
- [ ] `THIRD_PARTY.md` lists all third-party components, sources, and licenses
- [ ] `licenses/` directory contains full upstream license texts
- [ ] MIT/BSD copyright headers added to all derived files (`src/_sx126x.py`, `src/sx126x.py`, `src/sx1262.py`, `src/st7735s.py`)
- [ ] `font8x8.py` has an origin/disclaimer header

## Hardware prerequisites

- [ ] Heltec Wireless Tracker V2 board (ESP32-S3FN8, no PSRAM)
- [ ] USB-C cable connected to host
- [ ] GNSS antenna connected (for `test_gnss.py`)
- [ ] LoRa antenna connected (for `test_lora_tx.py` / `test_lora_rx.py`)
- [ ] Custom firmware flashed (see README.md)
- [ ] `mpremote` and `esptool` installed on host

## Firmware build verification

- [ ] `CONFIG_SPIRAM=n` is set in sdkconfig
- [ ] `CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=n` is set
- [ ] TinyUSB CDC is enabled (`CONFIG_USB_OTG_SUPPORTED=y`, `CONFIG_TINYUSB_CDC_ENABLED=y`)
- [ ] Board boots and REPL appears on `/dev/ttyACM0`
- [ ] `machine.freq(240_000_000)` succeeds at runtime

## Peripheral tests

Run each test script and mark result.

| Test | Command | Expected result | Pass/Fail |
|------|---------|-----------------|-----------|
| Display | `mpremote ... run tests/test_display.py` | All 6 rotations fill screen, no band | |
| GNSS | `mpremote ... run tests/test_gnss.py` | NMEA lines > 0, valid RMC seen | |
| LoRa init | `mpremote ... run tests/test_lora_driver.py` | `SX1262 init OK` | |
| LoRa TX | `mpremote ... run tests/test_lora_tx.py` | `TX done` | |
| LoRa RX | `mpremote ... run tests/test_lora_rx.py` | Times out unless second radio present | |
| Battery | `mpremote ... run tests/test_battery.py` | Raw ADC 100-4000, voltage plausible | |
| Button | `mpremote ... run tests/test_button.py` | USER button toggles backlight | |
| Wi-Fi | `mpremote ... run tests/test_wifi.py` | AP scan returns networks | |
| BLE | `mpremote ... run tests/test_ble.py` | MAC address printed | |
| CPU | `mpremote ... run tests/test_cpu.py` | 240 MHz set, free heap reported | |

## All-in-one app

- [ ] Copy `src/*.py` to device root as `:main.py`
- [ ] Reset board
- [ ] Splash screen visible
- [ ] Page 0 shows PASS/FAIL for all peripherals
- [ ] USER button short press toggles page
- [ ] USER button 3s hold re-runs tests

## Files to release

- [ ] `firmware_test/` directory is clean and committed
- [ ] No temporary/debug files present
- [ ] `board/HELTEC_TRACKER_V2/` contains full board definition
- [ ] Prebuilt firmware `.bin` with md5 in `firmware/`
- [ ] `README.md`, `THIRD_PARTY.md`, and `docs/RELEASE.md` are up to date

## Public release notes template

```
Heltec Wireless Tracker V2 MicroPython Firmware vX.Y.Z
========================================================

Supported hardware:
  - Heltec Wireless Tracker V2 (ESP32-S3FN8, 8 MB flash)

What works:
  - ST7735S 80x160 TFT in portrait and landscape
  - UC6580 multi-GNSS receiver (NMEA 115200 baud)
  - SX1262 LoRa transceiver (init + TX tested)
  - Battery voltage ADC
  - USER button + backlight
  - Wi-Fi STA scan
  - BLE controller

Firmware changes vs stock MicroPython:
  - Disabled external Octal PSRAM (frees GPIO 33-37)
  - Disabled USB-Serial/JTAG peripheral (frees GPIO 43/44)
  - TinyUSB CDC REPL on USB-C

Third-party software:
  - micropySX126X (MIT) — SX1262 LoRa driver
  - Adafruit ST7735 libraries (MIT) — display driver structure

Repository:
  https://github.com/...

Flash command:
  esptool.py --chip esp32s3 -p /dev/ttyACM0 -b 460800 \
    write_flash 0x0 heltec-tracker-v2-micropython-vX.Y.Z.bin
```
