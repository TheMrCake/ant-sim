# Stdlib
from typing import Final
from enum import Enum
from copy import copy, deepcopy
from collections.abc import Callable

class Direction(Enum):
    SW   = 0
    S    = 1
    SE   = 2
    W    = 3
    NONE = 4
    E    = 5
    NW   = 6
    N    = 7
    NE   = 8

    def opposite(self) -> Direction:
        index = len(DIRECTIONS) - 1 - self.value
        return DIRECTIONS[index]

    def left(self) -> Direction:
        match self:
            case Direction.S | Direction.SW:
                return DIRECTIONS[self.value + 1]
            case Direction.E | Direction.SE:
                return DIRECTIONS[self.value + 3]
            case Direction.N | Direction.NE:
                return DIRECTIONS[self.value - 1]
            case Direction.W | Direction.NW:
                return DIRECTIONS[self.value - 3]
            case Direction.NONE:
                return self
    def right(self) -> Direction:
        match self:
            case Direction.S | Direction.SE:
                return DIRECTIONS[self.value - 1]
            case Direction.W | Direction.SW:
                return DIRECTIONS[self.value + 3]
            case Direction.N | Direction.NW:
                return DIRECTIONS[self.value + 1]
            case Direction.E | Direction.NE:
                return DIRECTIONS[self.value - 3]
            case Direction.NONE:
                return self

DIRECTIONS: Final[list[Direction]] = [
    Direction.SW, Direction.S, Direction.SE,
    Direction.W,  Direction.NONE, Direction.E,
    Direction.NW, Direction.N,  Direction.NE,
]

class Position():
    x: int
    y: int

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def __add__(self, other: object) -> Position:
        if not isinstance(other, Position):
            return NotImplemented
        return Position(self.x + other.x, self.y + other.y)

    def __sub__(self, other: object) -> Position:
        if not isinstance(other, Position):
            return NotImplemented
        return Position(self.x - other.x, self.y - other.y)
    
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Position):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __mul__(self, other: object) -> Position:
        if not isinstance(other, int):
            return NotImplemented
        return Position(self.x * other, self.y * other)
        
    # idk why __rfloordiv__ wasn't working, so I did this
    def floor_div(self, other: int) -> Position:
        return Position(self.x // other, self.y // other)

    def unit_toward(self, other: Position) -> Position:
        dx = other.x - self.x
        dy = other.y - self.y
        return Position((dx > 0) - (dx < 0), (dy > 0) - (dy < 0))

    def __repr__(self) -> str:
        return f"({self.x}, {self.y})"

    def distance_sq(self, other: Position) -> int:
        diff = self - other
        return (diff.x ** 2) + (diff.y ** 2)

    def move_position(self, direction: Direction) -> Position:
        self_copy = copy(self)

        match direction:
            case Direction.N:
                self_copy.y +=  1
            case Direction.NE:
                self_copy.y +=  1
                self_copy.x +=  1
            case Direction.E:
                self_copy.x +=  1
            case Direction.SE:
                self_copy.y += -1
                self_copy.x +=  1
            case Direction.S:
                self_copy.y += -1
            case Direction.SW:
                self_copy.y += -1
                self_copy.x += -1
            case Direction.W:
                self_copy.x += -1
            case Direction.NW:
                self_copy.y +=  1
                self_copy.x += -1
            case Direction.NONE:
                pass

        return self_copy

class Grid[T]():
    width: int
    height: int
    buffer: list[T]
    default_factory: Callable[[], T]

    def __init__(self, width: int, height: int, default_factory: Callable = lambda: None) -> None:
        self.width = width
        self.height = height
        self.default_factory = default_factory
        self.buffer = [default_factory() for _ in range(width * height)]

    def pos_to_index(self, pos: Position) -> int:
        return pos.x + (self.width * pos.y)

    def index_to_pos(self, index: int) -> Position:
        x: int = index % self.width
        y: int = index // self.width
        return Position(x, y)

    def get_at_copy(self, pos: Position) -> T:
        return deepcopy(self.get_at(pos))

    def get_at(self, pos: Position) -> T:
        if not (0 <= pos.x < self.width and 0 <= pos.y < self.height):
            raise IndexError(f"Position ({pos.x}, {pos.y}) out of bounds.")
        return self.buffer[self.pos_to_index(pos)]

    def set_at(self, pos: Position, value: T) -> None:
        if not (0 <= pos.x < self.width and 0 <= pos.y < self.height):
            raise IndexError(f"Position ({pos.x}, {pos.y}) out of bounds.")
        self.buffer[self.pos_to_index(pos)] = value

    def get_row(self, y: int) -> list[T]:
        if not (0 <= y < self.height):
            raise IndexError(f"Row {y} out of bounds.")
        pos = self.pos_to_index(Position(0, y))
        return self.buffer[pos : pos + self.width]

    def get_col(self, x: int) -> list[T]:
        if not (0 <= x < self.width):
            raise IndexError(f"Row {x} out of bounds.")
        return [self.buffer[x + y * self.width] for y in range(self.height)]

    def sub_grid(self, pos_1: Position, pos_2: Position) -> Grid[T]:
        p1 = Position(min(pos_1.x, pos_2.x), min(pos_1.y, pos_2.y))
        p2 = Position(max(pos_1.x, pos_2.x), max(pos_1.y, pos_2.y))

        out_buffer: list[T] = []

        # inclusive range
        for y in range(p1.y, p2.y + 1):
            i_1 = p1.x + (y * self.width)
            i_2 = p2.x + (y * self.width)
            out_buffer.extend(self.buffer[i_1:(i_2 + 1)])

        out_grid: Grid[T] = Grid(p2.x - p1.x + 1, p2.y - p1.y + 1, self.default_factory)
        out_grid.buffer = out_buffer
        return out_grid

    def extend(self, pad_left: int = 0, pad_right: int = 0, pad_top: int = 0, pad_bottom: int = 0, default_factory: Callable = lambda: None):
        new_width = self.width + pad_left + pad_right
        new_height = self.height + pad_top + pad_bottom
        
        new_buffer: list[T] = []

        # Top padding
        for _ in range(pad_top):
            new_buffer.extend([default_factory()] * new_width)

        # Left and right padding
        for y in range(self.height):
            new_buffer.extend([default_factory()] * pad_left)
            
            # Original buffer
            old_row_start = y * self.width
            old_row_end = old_row_start + self.width
            new_buffer.extend(self.buffer[old_row_start:old_row_end])
            
            new_buffer.extend([default_factory()] * pad_right)

        # Bottom padding
        for _ in range(pad_bottom):
            new_buffer.extend([default_factory()] * new_width)

        self.width = new_width
        self.height = new_height
        self.buffer = new_buffer

    def filter(self, filter: Callable[[T], bool]) -> Grid:
        filtered_buffer: list[T] = list(map(lambda elem : self.default_factory() if not filter(elem) else elem, self.buffer))
        output = Grid(self.width, self.height, self.default_factory)
        output.buffer = filtered_buffer
        return output
