# Minimal Adafruit Seesaw gamepad reader for the Mini I2C STEMMA QT Gamepad.
# Uses only CircuitPython busio and struct; no adafruit_seesaw library required.

import struct
import time

GPIO_BASE = 0x01
GPIO_DIRCLR_BULK = 0x03
GPIO_BULK = 0x04
GPIO_BULK_SET = 0x05
GPIO_PULLENSET = 0x0B
ADC_BASE = 0x09
ADC_CHANNEL_OFFSET = 0x07
STATUS_BASE = 0x00
STATUS_HW_ID = 0x01
STATUS_VERSION = 0x02

BUTTON_A = 5
BUTTON_B = 1
BUTTON_X = 6
BUTTON_Y = 2
BUTTON_SELECT = 0
BUTTON_START = 16
BUTTON_MASK = (
    (1 << BUTTON_A)
    | (1 << BUTTON_B)
    | (1 << BUTTON_X)
    | (1 << BUTTON_Y)
    | (1 << BUTTON_SELECT)
    | (1 << BUTTON_START)
)


class SeesawGamepad:
    INPUT_PULLUP = 0x02

    def __init__(self, i2c_bus, address=0x50):
        self.i2c = i2c_bus
        self.address = address
        self.chip_id = self.read8(STATUS_BASE, STATUS_HW_ID)
        if self.chip_id in (0x00, 0xFF):
            raise RuntimeError("No Seesaw device responded at 0x50")
        self.version = self.read_u32(STATUS_BASE, STATUS_VERSION)
        self.pin_mode_bulk(BUTTON_MASK, self.INPUT_PULLUP)

    def _write(self, data):
        while not self.i2c.try_lock():
            time.sleep(0.001)
        try:
            self.i2c.writeto(self.address, data)
        finally:
            self.i2c.unlock()

    def _read(self, base, register, length, delay=0.008):
        self._write(bytes((base, register)))
        time.sleep(delay)
        result = bytearray(length)
        while not self.i2c.try_lock():
            time.sleep(0.001)
        try:
            self.i2c.readfrom_into(self.address, result)
        finally:
            self.i2c.unlock()
        return result

    def read8(self, base, register):
        return self._read(base, register, 1)[0]

    def read_u32(self, base, register):
        return struct.unpack(">I", self._read(base, register, 4))[0]

    def pin_mode_bulk(self, pins, mode):
        command = struct.pack(">I", pins)
        self._write(bytes((GPIO_BASE, GPIO_DIRCLR_BULK)) + command)
        if mode == self.INPUT_PULLUP:
            self._write(bytes((GPIO_BASE, GPIO_PULLENSET)) + command)
            self._write(bytes((GPIO_BASE, GPIO_BULK_SET)) + command)
        else:
            raise ValueError("This minimal driver supports INPUT_PULLUP only")

    def digital_read_bulk(self, pins=BUTTON_MASK):
        value = struct.unpack(">I", self._read(GPIO_BASE, GPIO_BULK, 4))[0]
        return value & pins

    def analog_read(self, pin):
        if pin not in (14, 15):
            raise ValueError("The gamepad joystick uses analog pins 14 and 15")
        return struct.unpack(">H", self._read(ADC_BASE, ADC_CHANNEL_OFFSET + pin, 2))[0]
