set(IDF_TARGET esp32s3)

set(MICROPY_BOARD HELTEC_TRACKER_V2)
set(MICROPY_BOARD_DIR ${CMAKE_CURRENT_LIST_DIR})
set(MICROPY_FROZEN_MANIFEST ${MICROPY_BOARD_DIR}/manifest.py)

# Include the MicroPython ESP32 board configuration machinery.
include(${MICROPY_DIR}/ports/esp32/boards/esp32s3/sdkconfig.cmake)
