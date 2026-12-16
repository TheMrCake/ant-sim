# Stdlib
from entity import Entity
from components import RecruitmentStrategyComponent, ComponentID, OdorComponent
from typing import Literal
from resources import OOB, EntityManager
import random

# Local
from components import *
from util import *
from resources import PositionGrid, PyGameRenderer
from util import Direction

# Initial Systems
def position_system(entity: Entity) -> None:
    pg = PositionGrid()
    initial_pos: Position = copy(entity.get_component_or_panic(ComponentID.PositionComponent).position)

    pg.update(entity.id, Position(0, 0), initial_pos)

# Sensory Systems
def visual_system(entity: Entity) -> None:
    pg = PositionGrid()

    vm_comp: VisualComponent = entity.get_component_or_panic(ComponentID.VisualComponent)
    pos_comp: PositionComponent = entity.get_component_or_panic(ComponentID.PositionComponent)

    agent_pos = pos_comp.position

    pos_1: Position = Position(agent_pos.x - vm_comp.range, agent_pos.y - vm_comp.range)
    pos_2: Position = Position(agent_pos.x + vm_comp.range, agent_pos.y + vm_comp.range)

    def check_visual(elem: Literal[-1] | list[tuple[EntityID, Entity]]) -> bool:
        if elem == OOB:
            return True
        for e in elem:
            if e[1].get_component(ComponentID.VisibleComponent) is not None:
                print(f"{e[1].get_component_or_panic(ComponentID.RenderComponent).representation}")
                return True
        return False

    print(pg.grid.buffer)
    vm_comp.view = pg.sub_grid(pos_1, pos_2).filter(check_visual)

def odor_system(entity: Entity) -> None:
    pg = PositionGrid()

    odor_comp: OdorComponent = entity.get_component_or_panic(ComponentID.VisualComponent)
    pos_comp: PositionComponent = entity.get_component_or_panic(ComponentID.PositionComponent)

    agent_pos = pos_comp.position

    pos_1: Position = Position(agent_pos.x - odor_comp.range, agent_pos.y - odor_comp.range)
    pos_2: Position = Position(agent_pos.x + odor_comp.range, agent_pos.y + odor_comp.range)

    def check_sense(elem: Literal[-1] | list[tuple[EntityID, Entity]]) -> bool:
        if elem == OOB:
            return True
        for e in elem:
            if e[1].get_component(ComponentID.PheromoneComponent) is not None:
                return True
        return False

    odor_comp.view = pg.sub_grid(pos_1, pos_2).filter(check_sense)

# Strategies
def input_strategy_system(entity: Entity) -> None:
    position_comp: PositionComponent = entity.get_component_or_panic(ComponentID.PositionComponent)
    move_comp: MoveComponent = entity.get_component_or_panic(ComponentID.MoveComponent)

    direction_str = input("Direction: ")

    direction = Direction.NONE;
    match direction_str:
        case "NW":
            direction = Direction.NW
        case "N":
            direction = Direction.N
        case "NE":
            direction = Direction.NE
        case "W":
            direction = Direction.W
        case "NONE":
            direction = Direction.NONE
        case "E":
            direction = Direction.E
        case "SE":
            direction = Direction.SE
        case "S":
            direction = Direction.S
        case "SW":
            direction = Direction.SW

    move_comp.new_position = position_comp.position.move_position(direction)

def random_strategy_system(entity: Entity) -> None:
    position_comp: PositionComponent = entity.get_component_or_panic(ComponentID.PositionComponent)
    move_comp: MoveComponent = entity.get_component_or_panic(ComponentID.MoveComponent)
    vm_comp: VisualComponent = entity.get_component_or_panic(ComponentID.VisualComponent)

    center = Position(vm_comp.range, vm_comp.range)

    decision: Direction = random_open_move(center, vm_comp.view) or Direction.NONE
    move_comp.new_position = position_comp.position.move_position(decision) # stay put

def scout_strategy_system(entity: Entity) -> None:
    position_comp: PositionComponent = entity.get_component_or_panic(ComponentID.PositionComponent)
    move_comp: MoveComponent = entity.get_component_or_panic(ComponentID.MoveComponent)
    vm_comp: VisualComponent = entity.get_component_or_panic(ComponentID.VisualComponent)
    odor_comp: OdorComponent = entity.get_component_or_panic(ComponentID.OdorComponent)

    food: list[Entity] = desired_entities_from_view(vm_comp.view, ComponentID.FoodComponent)
    if food != []:
        entity.remove_component(ComponentID.ScoutStrategyComponent)
        entity.add_or_update_component(RecruitmentStrategyComponent())
        print("Scout found food!")

    print(vm_comp.view.buffer)
    scout_pheromones: list[Entity] = desired_entities_from_view(odor_comp.view, ComponentID.ScoutPheromoneComponent)
    center = Position(vm_comp.range, vm_comp.range)

    print("stuff")
    decision: Direction = random_open_move(center, vm_comp.view) or Direction.NONE
    move_comp.new_position = position_comp.position.move_position(decision)

def recruitment_strategy_system(entity: Entity) -> None:
    position_comp: PositionComponent = entity.get_component_or_panic(ComponentID.PositionComponent)
    move_comp: MoveComponent = entity.get_component_or_panic(ComponentID.MoveComponent)
    vm_comp: VisualComponent = entity.get_component_or_panic(ComponentID.VisualComponent)

    pass

def worker_strategy_system(entity: Entity) -> None:    
    
    pass

# Strategy Systems Helpers
def desired_entities_from_view(view: Grid[list[EntityID]] | Grid[list[EntityID] | Literal[-1]], desired: ComponentID) -> list[Entity]:
    desired_entities: list[Entity] = []
    em: EntityManager = EntityManager()

    # check every cell in view
    for cell in view.buffer:
        if cell is None or cell == [] or cell == -1:
            continue

        entities = em.get_entities(cell)
        for entity_index in range(len(entities)):
            entity = entities[entity_index]
            if entity is None:
                print(f"Unknown entity: {cell[entity_index]}")
                continue
            if entity.has_component(desired):
                desired_entities.append(entity)

    return desired_entities
    

def random_open_move(center: Position, view: Grid) -> Direction | None:
    open_directions: list[Direction] = []
    # check neighbouring cell in every direction
    for direction in DIRECTIONS:
        neighbour_pos = center.move_position(direction)
        cell: Literal[-1] | list = view.get_at(neighbour_pos)
         # OOB (-1) and occupied cells fail this
        if cell is None or cell == []:
            open_directions.append(direction)

    if len(open_directions) == 0:
        return None
    return random.choice(open_directions)

# Pheromone Systems
def scout_pheromone_system(entity: Entity) -> None:
    pass

def recruitment_pheromone_system(entity: Entity) -> None:
    pass

def trail_pheromone_system(entity: Entity) -> None:
    pass

def nest_pheromone_system(entity: Entity) -> None:
    pass

# Resource Systems
def move_system(entity: Entity) -> None:
    pg = PositionGrid()
    entity_id: EntityID = entity.get_component_or_panic(ComponentID.MoveComponent).entity_id
    old_pos: Position = copy(entity.get_component_or_panic(ComponentID.PositionComponent).position)
    new_pos: Position = entity.get_component_or_panic(ComponentID.MoveComponent).new_position

    pg.update(entity_id, old_pos, new_pos)
    entity.get_component_or_panic(ComponentID.PositionComponent).position = new_pos
    entity.get_component_or_panic(ComponentID.MoveComponent).new_position = Position(0, 0)
    print(new_pos)

def render_system(entity: Entity) -> None:
    render_comp: RenderComponent = entity.get_component_or_panic(ComponentID.RenderComponent)
    pos: Position = entity.get_component_or_panic(ComponentID.PositionComponent).position
    PyGameRenderer().buffer.set_at(pos, render_comp.representation)

class SystemManager():
    # The initial systems to run once
    init_systems: dict[ComponentID, Callable[[Entity], None]] = {
        ComponentID.PositionComponent: position_system
    }
    # The system must be registered in this dict,
    # with the primary component that is required
    systems: dict[ComponentID, Callable[[Entity], None]] = {
        # Sensory Systems
        ComponentID.VisualComponent: visual_system,
        ComponentID.OdorComponent: odor_system,
        # Strategy Systems
        ComponentID.InputStrategyComponent: input_strategy_system,
        ComponentID.RandomStrategyComponent: random_strategy_system,
        ComponentID.ScoutStrategyComponent: scout_strategy_system,
        ComponentID.RecruitmentStrategyComponent: recruitment_strategy_system,
        ComponentID.WorkerStrategyComponent: worker_strategy_system,
        # Pheromone Systems
        ComponentID.ScoutPheromoneComponent: scout_pheromone_system,
        ComponentID.RecruitmentPheromoneComponent: recruitment_pheromone_system,
        ComponentID.TrailPheromoneComponent: trail_pheromone_system,
        ComponentID.NestPheromoneComponent: nest_pheromone_system,
        # Misc Systems
        ComponentID.MoveComponent: move_system,
        ComponentID.RenderComponent: render_system
    }
