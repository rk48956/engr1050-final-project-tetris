# Direct, low-memory SSD1327 driver for Adafruit 1.5-inch 128x128 OLED #4741.
# Raspberry Pi Pico H wiring: GP2 = SDA, GP3 = SCL, OLED address = 0x3D.
# No displayio framebuffer or third-party display libraries are required.
# The information panel uses a larger, correctly oriented 5x7 font.

import board
import busio
import time

OLED_ADDRESS = 0x3D

# Pico GP2/GP3 are the I2C1 SDA/SCL pair. The user's verified wiring is:
# OLED DATA -> GP2 (SDA), OLED CLK -> GP3 (SCL).
i2c = busio.I2C(board.GP3, board.GP2, frequency=400000)

_CMD = bytearray(17)
_CMD[0] = 0x00
_LINE = bytearray(65)
_LINE[0] = 0x40

_BOARD_LO = bytearray(20)
_BOARD_HI = bytearray(20)
_DIRTY = 0xFFFFF
_SCORE = 0
_LINES = 0
_NEXT = 0
_PANEL_DIRTY = 1

# Readable 5x7 font for the information panel.
# Each row is a 5-bit mask, with bit 4 at the left.
_FONT = {
    "S": (0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110),
    "C": (0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110),
    "O": (0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    "R": (0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001),
    "E": (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111),
    "L": (0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111),
    "I": (0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "N": (0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001),
    "X": (0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b01010, 0b10001),
    "T": (0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100),
    "0": (0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110),
    "1": (0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "2": (0b01110, 0b10001, 0b00001, 0b00010, 0b00100, 0b01000, 0b11111),
    "3": (0b11110, 0b00001, 0b00001, 0b01110, 0b00001, 0b00001, 0b11110),
    "4": (0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010),
    "5": (0b11111, 0b10000, 0b10000, 0b11110, 0b00001, 0b00001, 0b11110),
    "6": (0b01110, 0b10000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110),
    "7": (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000),
    "8": (0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110),
    "9": (0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00001, 0b01110),
}
_DIGITS = tuple(_FONT[str(n)] for n in range(10))



def _write(data):
    while not i2c.try_lock():
        time.sleep(0.001)
    try:
        i2c.writeto(OLED_ADDRESS, data)
    finally:
        i2c.unlock()


def scan_i2c():
    while not i2c.try_lock():
        time.sleep(0.001)
    try:
        return i2c.scan()
    finally:
        i2c.unlock()


_found = scan_i2c()
if OLED_ADDRESS not in _found:
    raise RuntimeError(
        "SSD1327 OLED not found at I2C 0x3D. Check OLED DATA->GP2, "
        "CLK->GP3, VIN->3V3(OUT), and GND->GND. Found: " + str(_found)
    )


def _cmd1(command):
    _CMD[1] = command
    _write(memoryview(_CMD)[:2])


def _cmd2(command, value):
    _CMD[1] = command
    _CMD[2] = value
    _write(memoryview(_CMD)[:3])


def _window(y0, y1):
    _CMD[1] = 0x15
    _CMD[2] = 0x00
    _CMD[3] = 0x3F
    _CMD[4] = 0x75
    _CMD[5] = y0
    _CMD[6] = y1
    _write(memoryview(_CMD)[:7])


def _init_oled():
    _cmd1(0xAE)
    _cmd2(0x81, 0x80)
    _cmd2(0xA0, 0x53)
    _cmd2(0xA1, 0x00)
    _cmd2(0xA2, 0x00)
    _cmd1(0xA4)
    _cmd2(0xA8, 0x7F)
    _cmd2(0xB1, 0x11)

    _CMD[1] = 0xB8
    _CMD[2] = 0x00
    _CMD[3] = 0x01
    _CMD[4] = 0x02
    _CMD[5] = 0x03
    _CMD[6] = 0x04
    _CMD[7] = 0x05
    _CMD[8] = 0x06
    _CMD[9] = 0x07
    _CMD[10] = 0x08
    _CMD[11] = 0x10
    _CMD[12] = 0x18
    _CMD[13] = 0x20
    _CMD[14] = 0x2F
    _CMD[15] = 0x38
    _CMD[16] = 0x3F
    _write(_CMD)

    _cmd2(0xB3, 0x00)
    _cmd2(0xAB, 0x01)
    _cmd2(0xB6, 0x04)
    _cmd2(0xBE, 0x0F)
    _cmd2(0xBC, 0x08)
    _cmd2(0xD5, 0x62)
    _cmd2(0xFD, 0x12)
    _cmd1(0xAF)


def _pixel(x, shade):
    if 0 <= x < 128:
        p = (x >> 1) + 1
        if x & 1:
            _LINE[p] = (_LINE[p] & 0xF0) | (shade & 15)
        else:
            _LINE[p] = (_LINE[p] & 0x0F) | ((shade & 15) << 4)


def _fill(x0, x1, shade):
    if x0 < 0:
        x0 = 0
    if x1 > 127:
        x1 = 127
    for x in range(x0, x1 + 1):
        _pixel(x, shade)


def _glyph(rows, x, top, y):
    """Draw one correctly oriented 5x7 character row."""
    row_index = y - top
    if 0 <= row_index < 7:
        bits = rows[row_index]
        for column in range(5):
            if bits & (1 << (4 - column)):
                _pixel(x + column, 15)


def _text(value, x, top, y):
    """Draw readable left-to-right 5x7 text."""
    for index in range(len(value)):
        _glyph(_FONT[value[index]], x + index * 7, top, y)


def _render(y):
    for p in range(1, 65):
        _LINE[p] = 0

    # 10-column x 20-row playfield on the left.
    if y == 2 or y == 3 or y == 124 or y == 125:
        _fill(2, 65, 8)
    elif 2 < y < 125:
        _pixel(2, 8)
        _pixel(3, 8)
        _pixel(64, 8)
        _pixel(65, 8)

    if 4 <= y < 124:
        row_index = (y - 4) // 6
        within = (y - 4) % 6
        if within < 5:
            occupied = _BOARD_LO[row_index] | (_BOARD_HI[row_index] << 8)
            for column in range(10):
                if occupied & (1 << column):
                    x0 = 4 + column * 6
                    _fill(x0, x0 + 4, 15)

    # Divider between playfield and information panel.
    if 2 <= y <= 125:
        _pixel(70, 8)

    # Larger, correctly oriented headings.
    _text("SCORE", 77, 8, y)
    _text("LINES", 77, 34, y)
    _text("NEXT", 77, 62, y)

    # Five-digit score, with leading zeroes suppressed.
    if 18 <= y < 25:
        value = _SCORE % 100000
        divisor = 10000
        started = False
        for index in range(5):
            digit = value // divisor
            value %= divisor
            if digit or started or index == 4:
                _glyph(_DIGITS[digit], 77 + index * 7, 18, y)
                started = True
            divisor //= 10

    # Five-digit cleared-line count.
    if 44 <= y < 51:
        value = _LINES % 100000
        divisor = 10000
        started = False
        for index in range(5):
            digit = value // divisor
            value %= divisor
            if digit or started or index == 4:
                _glyph(_DIGITS[digit], 77 + index * 7, 44, y)
                started = True
            divisor //= 10

    # 4x4 next-piece preview.
    for k in range(4):
        top = 78 + k * 6
        if top <= y < top + 4:
            nibble = (_NEXT >> (4 * k)) & 15
            for column in range(4):
                if nibble & (1 << column):
                    x0 = 81 + column * 6
                    _fill(x0, x0 + 3, 15)


def _clear_oled():
    _window(0, 127)
    for y in range(128):
        for p in range(1, 65):
            _LINE[p] = 0
        _write(_LINE)


_init_oled()
_clear_oled()


def frame():
    global _DIRTY, _SCORE, _LINES, _NEXT, _PANEL_DIRTY
    for row_index in range(20):
        _BOARD_LO[row_index] = 0
        _BOARD_HI[row_index] = 0
    _SCORE = 0
    _LINES = 0
    _NEXT = 0
    _DIRTY = 0xFFFFF
    _PANEL_DIRTY = 1


def row(row_index, occupied):
    global _DIRTY
    if 0 <= row_index < 20:
        occupied &= 0x03FF
        _BOARD_LO[row_index] = occupied & 0xFF
        _BOARD_HI[row_index] = (occupied >> 8) & 0x03
        _DIRTY |= 1 << row_index


def status(score, lines, next_shape):
    global _SCORE, _LINES, _NEXT, _PANEL_DIRTY
    _SCORE = score
    _LINES = lines
    _NEXT = next_shape
    _PANEL_DIRTY = 1


def show():
    global _DIRTY, _PANEL_DIRTY
    dirty = _DIRTY
    if _PANEL_DIRTY:
        dirty = 0xFFFFF

    if dirty:
        _window(2, 3)
        _render(2)
        _write(_LINE)
        _render(3)
        _write(_LINE)

        for row_index in range(20):
            if dirty & (1 << row_index):
                y0 = 4 + row_index * 6
                _window(y0, y0 + 5)
                for y in range(y0, y0 + 6):
                    _render(y)
                    _write(_LINE)

        _window(124, 125)
        _render(124)
        _write(_LINE)
        _render(125)
        _write(_LINE)

    _DIRTY = 0
    _PANEL_DIRTY = 0


def wake():
    """Explicitly turn the OLED on and restore normal (non-inverted) mode."""
    _cmd1(0xAF)  # Display ON; never send the display-off command here.
    _cmd1(0xA6)  # Normal display mode.


def invert(on):
    # Assert display ON before changing inverse/normal display mode.
    _cmd1(0xAF)
    _cmd1(0xA7 if on else 0xA6)
