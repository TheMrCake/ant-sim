# Stdlib
from pygame import Color
from typing import TYPE_CHECKING
from uuid import uuid1
from copy import copy

# PyGame
import pygame
from pygame import Surface
from pygame import Font

# Local
import parameters
from util import Grid, Position
from entity import Entity
from components import ComponentID, PositionComponent

if TYPE_CHECKING:
    from components import Component
    from entity import EntityID, PreEntity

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

    def add_entity_full(self, pre_entity: PreEntity) -> Entity:
        entity_id = uuid1()
        entity = Entity(entity_id, pre_entity)
        self.entities.update({entity_id: entity})
        position_comp = entity.get_component(ComponentID.PositionComponent)

        if position_comp is not None:
            PositionGrid().new_positioned_entity(entity_id, position_comp.position)

        return entity

    def add_entities_full(self, pre_entities: list[PreEntity]) -> list[Entity]:
        entity_ids: list[Entity] = []

        for pre_entity in pre_entities:
            entity_ids.append(self.add_entity_full(pre_entity))

        return entity_ids

    def add_entity(self, pre_entity: PreEntity) -> EntityID:
        return self.add_entity_full(pre_entity).id

    def add_entities(self, pre_entities: list[PreEntity]) -> list[EntityID]:
        entity_ids: list[EntityID] = []

        for pre_entity in pre_entities:
            entity_ids.append(self.add_entity_full(pre_entity).id)

        return entity_ids


    def remove_entity(self, entity_id: EntityID) -> None:
        entity = self.entities.pop(entity_id, None)
        position_comp: PositionComponent | None = entity.get_component(ComponentID.PositionComponent) if entity is not None else None
        if entity is not None and position_comp is not None:
            PositionGrid().grid.get_at(position_comp.position).remove(entity)

    def add_or_update_component(self, entity_id: EntityID, component: Component) -> None:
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
    grid: Grid[list[Entity]] = Grid(parameters.WORLD_SIZE, parameters.WORLD_SIZE, lambda : [])

    def __new__(pg):
        if pg.instance is None:
            pg.instance = super().__new__(pg)

        return pg.instance

    def new_positioned_entity(self, entity_id: EntityID, pos: Position) -> None:
        em: EntityManager = EntityManager()
        if (entity := em.get_entity(entity_id)) is None:
            return

        entity_list_cell = self.grid.get_at(pos)
        if len(entity_list_cell) > 0:
            entity_list_cell.append(entity)
        else:
            self.grid.set_at(pos, [entity])
        

    def update(self, entity_id: EntityID, old_pos: Position, new_pos: Position) -> None:
        em: EntityManager = EntityManager()
        if (entity := em.get_entity(entity_id)) is None:
            return

        entity_list_old = self.grid.get_at(old_pos)

        if len(entity_list_old) > 0:
            entity_list_old.remove(entity)

        entity_list_new = self.grid.get_at(new_pos)
        if len(entity_list_new) > 0:
            entity_list_new.append(entity)
        else:
            self.grid.set_at(new_pos, [entity])

    def sub_grid(self, pos_1: Position, pos_2: Position) -> Grid[list[Entity]]:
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

    def clear(self) -> None:
        self.buffer = Grid(parameters.WORLD_SIZE, parameters.WORLD_SIZE, lambda : " ")

class PyGameRenderer():
    instance = None
    font: Font
    window: Surface
    buffer: Grid[list[tuple[int, str, Color]]]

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
        self.buffer = Grid(parameters.WORLD_SIZE, parameters.WORLD_SIZE, lambda: [])

    def render(self) -> None:
        # pump events so the window stays responsive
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

        # blit each non-empty cell
        for y in range(parameters.WORLD_SIZE):
            screen_y = (parameters.WORLD_SIZE - 1 - y) * parameters.CELL_SIZE
            for x in range(parameters.WORLD_SIZE):
                chs = sorted(self.buffer.get_at(Position(x, y)), key=lambda item: item[0])
                if len(chs) == 0:
                    continue
                ch = chs[0][1]
                col = chs[0][2]
                glyph = self.font.render(ch, True, col)
                self.surface.blit(glyph, (x * parameters.CELL_SIZE + 8, screen_y + 4))

        pygame.display.flip()
