// mpconfigboard.h — Heltec Wireless Tracker V2 (ESP32-S3FN8)
//
// SPDX-FileCopyrightText: 2026 Gerrie de Jager
// SPDX-License-Identifier: MIT

// The Wireless Tracker V2 uses the ESP32-S3FN8 (8 MB flash, no internal PSRAM).
// The external 8 MB Octal PSRAM shares GPIOs 33-40 with the GNSS/TFT/Lora
// peripherals, so it must be disabled.  USB-Serial/JTAG also sits on GPIOs
// 43/44 which we want free for UART0, so TinyUSB CDC is used for the REPL.

#define MICROPY_HW_BOARD_NAME               "Heltec Wireless Tracker V2"
#define MICROPY_HW_MCU_NAME                 "ESP32-S3FN8"

#define MICROPY_PY_NETWORK_HOSTNAME_DEFAULT "heltec-tracker-v2"

// No PSRAM: frees GPIO 33-40 for GNSS / TFT / LoRa.
#define MICROPY_HW_ENABLE_SDCARD            (0)

// Use TinyUSB CDC for the REPL instead of USB-Serial/JTAG.
#define MICROPY_HW_USB_CDC                  (1)
#define MICROPY_HW_USB_CDC_NUM              (1)
