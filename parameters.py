# PyGame
from pygame import Color


WORLD_SIZE: int = 10
MAX_POS: int = WORLD_SIZE - 1
MIN_POS: int = 0
CELL_SIZE: int = 28    
BACKGROUND_COLOR: Color = Color( 18,  18,  12)
GRID_COLOR: Color       = Color( 32,  32,  40)
FOREGROUND_COLOR = Color(230, 230, 230)
TICK_RATE: float = 1  # 1 step per second
TICK_TIME: float = 1.0 / TICK_RATE
