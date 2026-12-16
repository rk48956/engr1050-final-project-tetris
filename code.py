# Tetris for Raspberry Pi Pico H + Adafruit 1.5in SSD1327 OLED #4741.
# CircuitPython 11.0.0. OLED wiring: GP2=SDA, GP3=SCL, 3V3, GND.
# No displayio framebuffer and no third-party display libraries are required.
#
# USB keyboard controls in Thonny Shell:
#   A = left       D = right      W = rotate
#   S = soft drop  SPACE = hard drop
#   P = pause      R = restart
#
# If a Seesaw Gamepad QT is connected at I2C 0x50, it is detected automatically:
#   joystick = left/right/down, A = rotate, B = hard drop,
#   Start = pause, Select = restart.

import gc
import sys
import time
import supervisor

import hw
from tetris_core import TetrisGame, SHAPES
from gamepad import (
    SeesawGamepad,
    BUTTON_MASK,
    BUTTON_A,
    BUTTON_B,
    BUTTON_SELECT,
    BUTTON_START,
)

gc.collect()


def try_gamepad():
    # The OLED and Seesaw gamepad can share the same I2C bus at 0x3D and 0x50.
    addresses = hw.scan_i2c()
    if 0x50 not in addresses:
        print("No gamepad at 0x50; USB keyboard controls are active.")
        return None
    try:
        pad = SeesawGamepad(hw.i2c, 0x50)
        # Verify the joystick ADC channels once during startup.
        pad.analog_read(14)
        pad.analog_read(15)
        print("Seesaw gamepad detected at 0x50; product version:", pad.version)
        return pad
    except Exception as error:
        print("Gamepad found but could not be initialized:", error)
        print("USB keyboard controls remain active.")
        return None


gamepad = try_gamepad()
game = TetrisGame(int(time.monotonic() * 1000) & 0xFFFF)
paused = False
last_rendered = [-1] * 20
previous_buttons = BUTTON_MASK
old_direction = 0
last_horizontal = 0.0
last_soft = 0.0
fall_at = time.monotonic() + game.gravity_interval()
last_mode = False


def redraw(force=False):
    for row_index in range(20):
        occupied = game.display_row(row_index)
        if force or occupied != last_rendered[row_index]:
            hw.row(row_index, occupied)
            last_rendered[row_index] = occupied
    hw.status(game.score, game.lines, SHAPES[game.next_piece][0])
    hw.show()


def restart_game():
    global game, paused, last_rendered, fall_at, last_mode
    global old_direction, last_horizontal, last_soft
    game = TetrisGame(int(time.monotonic() * 1000) & 0xFFFF)
    paused = False
    last_rendered = [-1] * 20
    old_direction = 0
    last_horizontal = 0.0
    last_soft = 0.0

    # Select restarts the game without powering down the OLED.
    # Wake the SSD1327, restore normal display mode, clear the render cache,
    # then redraw every row and the information panel immediately.
    hw.wake()
    hw.frame()
    fall_at = time.monotonic() + game.gravity_interval()
    last_mode = False
    redraw(True)
    print("New game started; OLED remains ON.")


def read_usb_key():
    try:
        if supervisor.runtime.serial_bytes_available:
            return sys.stdin.read(1)
    except Exception:
        pass
    return ""


print("\nPICO H TETRIS READY")
print("OLED: I2C 0x3D on GP2/GP3")
print("Keyboard: A/D move, W rotate, S soft drop, SPACE hard drop, P pause, R restart")
if gamepad is not None:
    print("Gamepad: joystick move/down, A rotate, B hard drop, Start pause, Select restart")

hw.frame()
redraw(True)

while True:
    now = time.monotonic()
    changed = False
    key = read_usb_key()

    # Keyboard pause/restart work even when the game is over or paused.
    if key in ("r", "R"):
        restart_game()
        time.sleep(0.01)
        continue
    if key in ("p", "P") and not game.over:
        paused = not paused
        changed = True
        fall_at = now + game.gravity_interval()

    # Poll the optional physical Seesaw gamepad.
    if gamepad is not None:
        try:
            raw_buttons = gamepad.digital_read_bulk(BUTTON_MASK)
            pressed = (~raw_buttons) & BUTTON_MASK
            edges = pressed & (~previous_buttons)
            previous_buttons = pressed

            if (edges & (1 << BUTTON_SELECT)) or (game.over and edges & (1 << BUTTON_START)):
                restart_game()
                time.sleep(0.01)
                continue
            elif edges & (1 << BUTTON_START) and not game.over:
                paused = not paused
                fall_at = now + game.gravity_interval()
                changed = True

            if not paused and not game.over:
                x_value = 1023 - gamepad.analog_read(14)
                y_value = 1023 - gamepad.analog_read(15)
                direction = -1 if x_value < 300 else (1 if x_value > 720 else 0)
                if direction and (direction != old_direction or now - last_horizontal >= 0.14):
                    changed = game.move(direction, 0) or changed
                    last_horizontal = now
                old_direction = direction

                if edges & (1 << BUTTON_A):
                    changed = game.rotate() or changed
                if edges & (1 << BUTTON_B):
                    game.hard_drop()
                    changed = True
                    fall_at = now + 0.5
                elif y_value < 300 and now - last_soft >= 0.08:
                    game.soft_drop()
                    changed = True
                    last_soft = now
                    fall_at = now + 0.12
        except Exception as error:
            # A temporary I2C problem should not stop keyboard play.
            print("Gamepad read error; continuing with keyboard:", error)
            gamepad = None

    # USB keyboard movement and drops.
    if not paused and not game.over:
        if key in ("a", "A"):
            changed = game.move(-1, 0) or changed
        elif key in ("d", "D"):
            changed = game.move(1, 0) or changed
        elif key in ("w", "W"):
            changed = game.rotate() or changed
        elif key in ("s", "S"):
            game.soft_drop()
            changed = True
            fall_at = now + 0.12
        elif key == " ":
            game.hard_drop()
            changed = True
            fall_at = now + 0.5

        # Automatic gravity.
        if now >= fall_at and not game.over:
            game.gravity_step()
            changed = True
            fall_at = now + (0.5 if game.over else game.gravity_interval())

    mode = paused or game.over
    if mode != last_mode:
        hw.invert(mode)
        last_mode = mode
        if game.over:
            print("GAME OVER — press R or gamepad SELECT to restart.")
        elif paused:
            print("PAUSED — press P or gamepad START to resume.")
        else:
            print("Resumed.")
        changed = True

    if changed:
        redraw()

    time.sleep(0.015)
