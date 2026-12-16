# Tetris game engine for Raspberry Pi Pico H / CircuitPython.
# Pure game logic: no hardware or display dependencies.

SHAPES = (
    (0x00F0, 0x4444, 0x0F00, 0x2222),  # I
    (0x0066, 0x0066, 0x0066, 0x0066),  # O
    (0x0072, 0x0262, 0x0270, 0x0232),  # T
    (0x0036, 0x0462, 0x0360, 0x0231),  # S
    (0x0063, 0x0264, 0x0630, 0x0132),  # Z
    (0x0071, 0x0226, 0x0470, 0x0322),  # J
    (0x0074, 0x0622, 0x0170, 0x0223),  # L
)

EMPTY_ROW = 0xE007
FULL_ROW = 0xFFFF
LINE_POINTS = (0, 40, 100, 300, 1200)


class TetrisGame:
    def __init__(self, seed=0xACE1):
        self.seed = seed & 0xFFFF
        if self.seed == 0:
            self.seed = 1
        self.reset()

    def reset(self):
        self.rows = [EMPTY_ROW] * 20
        self.bag = []
        self.score = 0
        self.lines = 0
        self.over = False
        self.kind = 0
        self.rotation = 0
        self.x = 3
        self.y = 0
        self.next_piece = self._take_piece()
        self._spawn()

    def _take_piece(self):
        if not self.bag:
            self.bag = [0, 1, 2, 3, 4, 5, 6]
            for i in range(6, 0, -1):
                self.seed = (25173 * self.seed + 13849) & 0xFFFF
                j = self.seed % (i + 1)
                self.bag[i], self.bag[j] = self.bag[j], self.bag[i]
        return self.bag.pop()

    def _spawn(self):
        self.kind = self.next_piece
        self.next_piece = self._take_piece()
        self.rotation = 0
        self.x = 3
        self.y = 0
        if not self.fits(self.current_shape(), self.x, self.y):
            self.over = True

    def current_shape(self):
        return SHAPES[self.kind][self.rotation]

    def level(self):
        return 1 + self.lines // 10

    def gravity_interval(self):
        return max(0.08, 0.80 - 0.07 * (self.level() - 1))

    def fits(self, shape_bits, x, y):
        if x < -3 or x > 9:
            return False
        for k in range(4):
            nibble = (shape_bits >> (4 * k)) & 0x0F
            if nibble:
                board_row = y + k
                if board_row >= 20:
                    return False
                wall = self.rows[board_row] if board_row >= 0 else EMPTY_ROW
                if (nibble << (x + 3)) & wall:
                    return False
        return True

    def move(self, dx, dy=0):
        if self.over:
            return False
        nx = self.x + dx
        ny = self.y + dy
        if self.fits(self.current_shape(), nx, ny):
            self.x = nx
            self.y = ny
            return True
        return False

    def rotate(self):
        if self.over:
            return False
        new_rotation = (self.rotation + 1) & 3
        new_shape = SHAPES[self.kind][new_rotation]
        # Small horizontal wall-kicks make rotations near edges usable.
        for kick in (0, -1, 1, -2, 2):
            if self.fits(new_shape, self.x + kick, self.y):
                self.x += kick
                self.rotation = new_rotation
                return True
        return False

    def lock_piece(self):
        shape_bits = self.current_shape()
        for k in range(4):
            nibble = (shape_bits >> (4 * k)) & 0x0F
            board_row = self.y + k
            if nibble and 0 <= board_row < 20:
                self.rows[board_row] |= nibble << (self.x + 3)

        write_row = 19
        for read_row in range(19, -1, -1):
            if self.rows[read_row] != FULL_ROW:
                self.rows[write_row] = self.rows[read_row]
                write_row -= 1

        cleared = write_row + 1
        if cleared:
            for row_index in range(cleared):
                self.rows[row_index] = EMPTY_ROW
            self.lines += cleared
            self.score += LINE_POINTS[cleared] * self.level()

        self._spawn()
        return cleared

    def soft_drop(self):
        if self.over:
            return False
        if self.move(0, 1):
            self.score += 1
            return True
        self.lock_piece()
        return False

    def hard_drop(self):
        if self.over:
            return 0
        distance = 0
        while self.move(0, 1):
            distance += 1
        self.score += 2 * distance
        self.lock_piece()
        return distance

    def gravity_step(self):
        if self.over:
            return False
        if self.move(0, 1):
            return False
        self.lock_piece()
        return True

    def display_row(self, row_index):
        """Return a 10-bit row mask including the active piece."""
        if row_index < 0 or row_index >= 20:
            return 0
        occupied = (self.rows[row_index] >> 3) & 0x03FF
        if not self.over:
            shape_row = row_index - self.y
            if 0 <= shape_row < 4:
                nibble = (self.current_shape() >> (4 * shape_row)) & 0x0F
                occupied |= ((nibble << (self.x + 3)) >> 3) & 0x03FF
        return occupied
