# Stdlib
from uuid import uuid1
from copy import copy

# PyGame
import pygame
from pygame import Surface
from pygame import Font

# Local
import parameters
from entity import EntityID, Entity, PreEntity
from util import Grid, Position
from components import ComponentID, Component

# Resources
class EntityManager():
    instance = None
    entities: dict[EntityID, Entity] = {}

    # Singleton implementation ;(
    def __new__(em):
        if em.instance is None:
            em.instance = super().__new__(em)

        return em.instance


    def get_entity(self, entity_id: EntityID) -> Entity | None:
        entity: Entity | None = self.entities.get(entity_id, None)

        return entity

    def get_entities(self, entity_ids: list[EntityID]) -> list[Entity | None]:
        entities: list[Entity | None] = []
        for e_id in entity_ids:
            entities.append(self.get_entity(e_id))

        return entities

            
    def add_entity(self, pre_entity: PreEntity) -> EntityID:
        entity_id = uuid1()
        entity = Entity(entity_id, pre_entity)
        self.entities.update({entity_id: entity})
        return entity_id

    def add_entities(self, pre_entities: list[PreEntity]) -> list[EntityID]:
        entity_ids: list[EntityID] = []

        for pre_entity in pre_entities:
            entity_ids.append(self.add_entity(pre_entity))

        return entity_ids


    def remove_entity(self, entity_id: EntityID) -> None:
        self.entities.pop(entity_id, None)
            

    def add_component(self, entity_id: EntityID, component: Component) -> None:
        entity: Entity | None = self.entities.get(entity_id, None)
        if entity == None:
            return
        entity.add_or_update_component(component)

    def remove_component(self, entity_id: EntityID, component_id: ComponentID) -> None:
        entity: Entity | None = self.entities.get(entity_id, None)
        if entity == None:
            return
        entity.remove_component(component_id)

OOB = -1
class PositionGrid():
    instance = None
    grid: Grid[list[tuple[EntityID, Entity]]] = Grid(parameters.WORLD_SIZE, parameters.WORLD_SIZE, lambda : [])

    def __new__(pg):
        if pg.instance is None:
            pg.instance = super().__new__(pg)

        return pg.instance

    def update(self, entity_id: EntityID, old_pos: Position, new_pos: Position) -> None:
        em: EntityManager = EntityManager()
        if (entity := em.get_entity(entity_id)) is None:
            return

        entity_list_old = self.grid.get_at(old_pos)

        if len(entity_list_old) > 0:
            entity_list_old.remove((entity_id, entity))

        entity_list_new = self.grid.get_at(new_pos)
        if len(entity_list_new) > 0:
            entity_list_new.append((entity_id, entity))
        else:
            self.grid.set_at(new_pos, [(entity_id, entity)])

    def sub_grid(self, pos_1: Position, pos_2: Position) -> Grid[list[tuple[EntityID, Entity]]]:
        p1 = Position(min(pos_1.x, pos_2.x), min(pos_1.y, pos_2.y))
        p2 = Position(max(pos_1.x, pos_2.x), max(pos_1.y, pos_2.y))

        p1_clamped = copy(p1)
        p2_clamped = copy(p2)

        self.clamp(p1_clamped)
        self.clamp(p2_clamped)

        out_grid = self.grid.sub_grid(p1_clamped, p2_clamped)

        # Out of bounds padding
        if p1 != p1_clamped or p2 != p2_clamped:
            pad_left   = abs(min(0, p1.x - p1_clamped.x))
            pad_top    = abs(min(0, p1.y - p1_clamped.y))
            pad_right  = abs(max(0, p2.x - p2_clamped.x))
            pad_bottom = abs(max(0, p2.y - p2_clamped.y))

            out_grid.extend(pad_left, pad_right, pad_top, pad_bottom, lambda: OOB)

        return out_grid

    def clamp(self, pos: Position) -> Position:
        if pos.x > parameters.MAX_POS:
            pos.x = parameters.MAX_POS
        if pos.x < parameters.MIN_POS:
            pos.x = parameters.MIN_POS
        if pos.y > parameters.MAX_POS:
            pos.y = parameters.MAX_POS
        if pos.y < parameters.MIN_POS:
            pos.y = parameters.MIN_POS

        return pos

class TerminalRenderer():
    instance = None
    buffer: Grid[str]

    # Singleton implementation ;(
    def __new__(renderer):
        if renderer.instance is None:
            renderer.instance = super().__new__(renderer)
            renderer.instance.clear()

        return renderer.instance

    def render(self) -> None:
        output = ""
        for y in range(parameters.WORLD_SIZE):
            y_reversed = parameters.MAX_POS - y
            line = "|"
            line += "|".join(self.buffer.get_row(y_reversed))
            line += "|\n"
            output += line
        print(output)

    def clear(self) -> None:
        self.buffer = Grid(parameters.WORLD_SIZE, parameters.WORLD_SIZE, lambda : " ")

class PyGameRenderer():
    instance = None
    font: Font
    window: Surface
    buffer: Grid[str]

    def __new__(renderer):
        if renderer.instance is None:
            renderer.instance = super().__new__(renderer)
            pygame.init()
            pygame.display.set_caption("ant sim")
            renderer.surface = pygame.display.set_mode(
                (parameters.WORLD_SIZE * parameters.CELL_SIZE, parameters.WORLD_SIZE * parameters.CELL_SIZE))
            renderer.font = pygame.font.SysFont("monospace", parameters.CELL_SIZE - 8, bold=True)
            renderer.instance.clear()
        return renderer.instance

    def clear(self) -> None:
        self.buffer: Grid[str] = Grid(parameters.WORLD_SIZE, parameters.WORLD_SIZE, lambda: " ")

    def render(self) -> None:
        # pump events so the window stays responsive; closing it quits cleanly
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

        self.surface.fill(parameters.BACKGROUND_COLOR)

        # faint cell grid so positions are legible while debugging
        size = parameters.WORLD_SIZE * parameters.CELL_SIZE
        for i in range(parameters.WORLD_SIZE + 1):
            p = i * parameters.CELL_SIZE
            pygame.draw.line(self.surface, parameters.GRID_COLOR, (p, 0), (p, size))
            pygame.draw.line(self.surface, parameters.GRID_COLOR, (0, p), (size, p))

        # blit each non-empty cell; world y is up, screen y is down
        for y in range(parameters.WORLD_SIZE):
            screen_y = (parameters.WORLD_SIZE - 1 - y) * parameters.CELL_SIZE
            for x in range(parameters.WORLD_SIZE):
                ch = self.buffer.get_at(Position(x, y))
                if ch == " ":
                    continue
                glyph = self.font.render(ch, True, parameters.FOREGROUND_COLOR)
                self.surface.blit(glyph, (x * parameters.CELL_SIZE + 8, screen_y + 4))

        pygame.display.flip()
