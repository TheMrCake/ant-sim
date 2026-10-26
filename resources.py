from util import *
from components import EntityID

# Resources
OOB = -1
class PositionGrid():
    instance = None
    grid: Grid[list[EntityID]] = Grid(WORLD_SIZE, WORLD_SIZE)

    def __new__(pg):
        if pg.instance is None:
            pg.instance = super().__new__(pg)

        return pg.instance

    def update(self, entity_id: EntityID, old_pos: Position, new_pos: Position) -> None:
        entity_list_old = self.grid.get_at(old_pos)
        if entity_list_old is not None:
            entity_list_old.remove(entity_id)

        entity_list_new = self.grid.get_at(new_pos)
        if entity_list_new is not None:
            entity_list_new.append(entity_id)
        else:
            self.grid.set_at(new_pos, [entity_id])            

    def sub_grid(self, pos_1: Position, pos_2: Position) -> Grid[list[EntityID]]:
        p1 = Position(min(pos_1.x, pos_2.x), min(pos_1.y, pos_2.y))
        p2 = Position(max(pos_1.x, pos_2.x), max(pos_1.y, pos_2.y))

        p1_clamped = p1.copy()
        p2_clamped = p2.copy()

        self.clamp(p1_clamped)
        self.clamp(p2_clamped)

        out_grid = self.grid.sub_grid(p1_clamped, p2_clamped)

        if p1 != p1_clamped or p2 != p2_clamped:
            pad_left = abs(min(0, p1.x - p1_clamped.x))
            pad_right = abs(max(0, p1_clamped.x - p1.x))
            pad_top = abs(min(0, p1.y - p1_clamped.y))
            pad_bottom = abs(max(0, p1_clamped.y - p1.y))

            out_grid.extend(pad_left, pad_right, pad_top, pad_bottom, lambda: OOB)

        return out_grid

    def clamp(self, pos: Position) -> None:
        if pos.x > MAX_POS:
            pos.x = MAX_POS
        if pos.x < MIN_POS:
            pos.x = MIN_POS
        if pos.y > MAX_POS:
            pos.y = MAX_POS
        if pos.y < MIN_POS:
            pos.y = MIN_POS

        return pos

class Renderer():
    instance = None
    buffer: list[str]

    # Singleton implementation ;(
    def __new__(renderer):
        if renderer.instance is None:
            renderer.instance = super().__new__(renderer)
            renderer.instance.clear()

        return renderer.instance

    def render(self) -> None:
        output = ""
        for y in range(WORLD_SIZE):
            y_reversed = MAX_POS - y
            line = "|"
            line += "|".join(self.buffer[y_reversed * MAX_POS:(y_reversed * MAX_POS) + MAX_POS])
            line += "|\n"
            output += line
        print(output)

    def clear(self) -> None:
        self.buffer = [" "] * WORLD_SIZE * WORLD_SIZE

