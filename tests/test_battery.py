"""
test_battery.py — battery voltage readout test for Heltec Wireless Tracker V2.

Run with:
    mpremote connect /dev/ttyACM0 run firmware_test/tests/test_battery.py

What it tests:
  - ADC_CTRL (GPIO 2) enables the battery-voltage divider
  - BAT_ADC (GPIO 1 / ADC1_CH0) can be sampled
  - Converts raw ADC to approximate battery voltage

The Heltec schematic divides the battery with a resistor network and
presents ~0.5 V to the ADC at ~4.2 V battery.  The conversion factor is
approximate and depends on the exact resistor tolerances.
"""
import sys, time
sys.path.insert(0, 'src')
import machine
from machine import Pin, ADC
from heltec_tracker_v2 import ADC_CTRL, BAT_ADC

adc_en = Pin(ADC_CTRL, Pin.OUT, value=1)
time.sleep_ms(50)

bat = ADC(Pin(BAT_ADC))
bat.atten(ADC.ATTN_11DB)  # 0..3.3 V range
bat.width(ADC.WIDTH_12BIT)

samples = []
for _ in range(10):
    samples.append(bat.read())
    time.sleep_ms(20)

raw = sum(samples) // len(samples)

# Approximate conversion: raw 12-bit on a 3.3 V attenuated ADC.
# The divider is roughly 2:1, so Vbat ≈ 2 * Vadc.
# Calibrate against a known battery voltage for better accuracy.
v_adc = raw * 3.3 / 4095.0
v_bat = v_adc * 2.0

print("[RESULT] raw ADC average:", raw)
print("[RESULT] ADC voltage:    %.3f V" % v_adc)
print("[RESULT] est. battery:   %.3f V" % v_bat)

if 100 < raw < 4000:
    print("[PASS] battery ADC responds")
else:
    print("[FAIL] battery ADC value out of range")
