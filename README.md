# Heltec Wireless Tracker V2 — Public Firmware Test Suite

This is a clean, release-oriented firmware test and bring-up project for the
**Heltec Wireless Tracker V2** (ESP32-S3FN8).  It runs on a custom MicroPython
firmware image that disables the on-board PSRAM and USB-Serial/JTAG peripheral
so the GNSS, TFT and LoRa pins are available.

This repository was created as the hardware bring-up foundation for the
**dragracer** project — a drag-race timer / speed-trap application for the same
board.  The dragracer application itself will be released as a separate,
dedicated project (URL to be announced).  This repo contains only the reusable
peripheral drivers, board definition, and standalone test scripts.

## What it covers

| Peripheral | Test script | Status |
|------------|-------------|--------|
| TFT (ST7735S 80×160) | `tests/test_display.py` | Full-screen, all rotations |
| GNSS (UC6580) | `tests/test_gnss.py` | NMEA over UART2 |
| LoRa (SX1262) | `tests/test_lora_driver.py` | Driver init |
| LoRa TX | `tests/test_lora_tx.py` | Send a packet |
| LoRa RX | `tests/test_lora_rx.py` | Listen for a packet |
| Battery ADC | `tests/test_battery.py` | Voltage divider read (needs a battery connected) |
| USER button + backlight | `tests/test_button.py` | GPIO input / output |
| Wi-Fi | `tests/test_wifi.py` | STA scan |
| BLE | `tests/test_ble.py` | Controller MAC |
| CPU / system | `tests/test_cpu.py` | 240 MHz, heap |
| All-in-one | `src/main.py` | Splash + live status pages |

## Required firmware

The on-board peripherals need GPIO 33/34/35 free for GNSS and GPIO 38/39/40/41/42
for the TFT.  This requires a custom MicroPython build with:

- `CONFIG_SPIRAM=n` (disable external Octal PSRAM)
- `CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=n` (disable USB-SJ to free GPIO 43/44)
- TinyUSB CDC enabled so the USB-C REPL still works on `/dev/ttyACM0`

A prebuilt firmware image is provided in `firmware/`.  If you want to rebuild it
yourself, use the board definition in `board/HELTEC_TRACKER_V2/` — see
[`board/HELTEC_TRACKER_V2/README.md`](board/HELTEC_TRACKER_V2/README.md).

## Quick start

### 1. Flash the prebuilt firmware

```bash
python3 -m esptool --chip esp32s3 -p /dev/ttyACM0 -b 460800 \
    --before default-reset --after hard-reset write_flash \
    0x0 firmware/heltec-tracker-v2-micropython-v0.1.0.bin
```

### 2. Push the application

```bash
# Push the whole application to the device
mpremote connect /dev/ttyACM0 fs cp src/*.py :
mpremote connect /dev/ttyACM0 reset

# Or run a single test without leaving it on flash
mpremote connect /dev/ttyACM0 run tests/test_display.py
```

## File layout

```
firmware_test/
  src/
    main.py              # all-in-one bring-up app (copy as :main.py)
    st7735s.py           # ST7735S display driver
    sx126x.py            # SX1262 base driver (modified from micropySX126X)
    sx1262.py            # SX1262 high-level class (modified from micropySX126X)
    _sx126x.py           # SX1262 constants (modified from micropySX126X)
    font8x8.py           # 8x8 font
    heltec_tracker_v2.py # board pin constants
  tests/
    test_*.py            # one-off peripheral tests
  board/
    HELTEC_TRACKER_V2/   # MicroPython board definition files
  firmware/
    heltec-tracker-v2-micropython-v0.1.0.bin
  docs/
    RELEASE.md           # release checklist and notes
```

## Third-party software

This project includes code derived from open-source projects.  See
[`THIRD_PARTY.md`](THIRD_PARTY.md) for the full list, original sources, and
license notices.

## Important caveats

- **LoRa**: the SX1262 is wired to GPIO 8/9/10/11, which is not exposed as a
  hardware SPI channel in MicroPython.  The driver uses SoftSPI to control the
  radio.  A working LoRa link also needs the front-end power pin `VFEM_Ctrl`
  (GPIO 7) driven HIGH and a suitable antenna attached.

- **Battery**: the voltage divider is only active when a battery is connected.
  Running from USB alone yields a very low or zero ADC value and a FAIL.

## License

The project is released under the MIT License.  See [`LICENSE`](LICENSE).

## Release checklist

See [`docs/RELEASE.md`](docs/RELEASE.md).
