# Run this file from Thonny on the Pico H to test the OLED and I2C bus.
# It draws a checker pattern, a sample score/line count, and a next-piece preview.

import time
import hw
from tetris_core import SHAPES
from gamepad import SeesawGamepad

addresses = hw.scan_i2c()
print("I2C devices found:", [hex(address) for address in addresses])
if 0x3D not in addresses:
    raise RuntimeError("OLED address 0x3D is missing")
print("OLED at 0x3D: PASS")

if 0x50 in addresses:
    try:
        pad = SeesawGamepad(hw.i2c, 0x50)
        print("Seesaw gamepad at 0x50: PASS; version:", pad.version)
    except Exception as error:
        print("Seesaw gamepad at 0x50: detected, but test failed:", error)
else:
    print("Seesaw gamepad at 0x50: not connected (keyboard mode is available)")

hw.frame()
for row_index in range(20):
    pattern = 0x155 if row_index % 2 == 0 else 0x2AA
    hw.row(row_index, pattern)
hw.status(12345, 20, SHAPES[0][0])
hw.show()
print("OLED graphics test: checkerboard should be visible for 3 seconds.")
time.sleep(3)
hw.frame()
hw.show()
print("OLED test complete. Run code.py to start Tetris.")
