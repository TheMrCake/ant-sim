from enum import Enum
from copy import copy
from collections.abc import Callable
from ast import TypeVar
WORLD_SIZE = 10
MAX_POS = WORLD_SIZE - 1
MIN_POS = 0

class Direction(Enum):
    N  = 0
    NE = 1
    E  = 2
    SE = 3
    S  = 4
    SW = 5
    W  = 6
    NW = 7

DIRECTIONS: tuple[Direction] = (Direction.N, Direction.NE, Direction.E, Direction.SE, Direction.S, Direction.SW, Direction.W, Direction.NW)
    
class Position():
    x: int
    y: int

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y
    def __eq__(self, other: Position) -> bool:
        return self.x is other.x and self.y is other.y

    def __repr__(self) -> str:
        return f"({self.x}, {self.y})"

    def copy(self) -> Position:
        return Position(self.x, self.y)

    def move_position(self, direction: Direction) -> Position:
        self_copy = self.copy()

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

        return self_copy

T = TypeVar('T')
class Grid():
    width: int
    height: int
    buffer: list[T]

    def __init__(self, width: int, height: int, default_factory: Callable = lambda: None) -> None:
        self.width = width
        self.height = height
        self.buffer = [default_factory()] * width * height

    def pos_to_index(self, pos: Position) -> int:
        return pos.x + (self.width * pos.y)

    def get_at_copy(self, pos: Position) -> T:
        return copy.deepcopy(self.get_at(pos))

    def get_at(self, pos: Position) -> T:
        if not (0 <= pos.x < self.width and 0 <= pos.y < self.height):
            raise IndexError(f"Position ({pos.x}, {pos.y}) out of bounds.")
        return self.buffer[self.pos_to_index(pos)]

    def set_at(self, pos: Position, value: T) -> None:
        if not (0 <= pos.x < self.width and 0 <= pos.y < self.height):
            raise IndexError(f"Position ({pos.x}, {pos.y}) out of bounds.")
        self.buffer[self.pos_to_index(pos)] = value

    def sub_grid(self, pos_1: Position, pos_2: Position) -> Grid[T]:
        p1 = Position(min(pos_1.x, pos_2.x), min(pos_1.y, pos_2.y))
        p2 = Position(max(pos_1.x, pos_2.x), max(pos_1.y, pos_2.y))

        out_buffer: list[T] = []

        for y in range(p1.y, p2.y):
            i_1 = p1.x + (y * self.width)
            i_2 = p2.x + (y * self.width)
            out_buffer.extend(self.buffer[i_1:i_2])

        out_grid: Grid[T] = Grid(p2.x - p1.x, p2.y - p1.y)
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
