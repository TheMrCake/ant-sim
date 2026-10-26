import random
from components import *
from util import *
from resources import PositionGrid, Renderer

# Systems
def visual_system(entity: Entity) -> None:
    pg = PositionGrid()

    vm_comp: VisualComponent = entity[ComponentID.VisualComponent]
    pos_comp: PositionComponent = entity[ComponentID.PositionComponent]

    agent_pos = pos_comp.position

    pos_1: Position = Position(agent_pos.x - vm_comp.vision_range, agent_pos.y - vm_comp.vision_range)
    pos_2: Position = Position(agent_pos.x + vm_comp.vision_range, agent_pos.y + vm_comp.vision_range)

    vm_comp.view = pg.sub_grid(pos_1, pos_2)
    print(vm_comp.view.buffer)

def random_strategy_system(entity: Entity) -> None:
    position_comp: PositionComponent = entity[ComponentID.PositionComponent]
    move_comp: MoveComponent = entity[ComponentID.MoveComponent]
    vm_comp: VisualComponent = entity[ComponentID.VisualComponent]

    mid_pos = Position(vm_comp.vision_range + 1, vm_comp.vision_range + 1)
    pos_1 = mid_pos.move_position(Direction.NW)
    pos_2 = mid_pos.move_position(Direction.SE)

    neighbours = vm_comp.view.sub_grid(pos_1, pos_2).buffer


    open_directions: list[Direction] = [DIRECTIONS[index] for index in range(len(neighbours)) if neighbours[index] is []]

    for index in range(len(neighbours)):
        print(f"Neighbours: {neighbours[index]}")

    if len(open_directions) > 0:
        decision = random.choice(open_directions)
        print("Direction: " + decision)
        move_comp.new_position = position_comp.position.move_position(decision)
        print(position_comp.position)
    else:
        print("Direction: None")

def move_system(entity: Entity) -> None:
    pg = PositionGrid()
    entity_id: EntityID = entity[ComponentID.MoveComponent].entity_id
    old_pos: Position = entity[ComponentID.PositionComponent].position.copy()
    new_pos: Position = entity[ComponentID.MoveComponent].new_position

    pg.update(entity_id, old_pos, new_pos)
    entity[ComponentID.PositionComponent].position = new_pos
    entity[ComponentID.MoveComponent].new_position = Position(0, 0)

def render_system(entity: Entity) -> None:
    render_comp: RenderComponent = entity[ComponentID.RenderComponent]
    pos: Position = entity[ComponentID.PositionComponent].position
    Renderer().buffer[pos.x + (pos.y * WORLD_SIZE)] = render_comp.representation
    # print(Renderer().buffer[pos.x + (pos.y * WORLD_SIZE)])

class SystemManager():
    systems: dict[Callable] = {
        ComponentID.VisualComponent: visual_system,
        ComponentID.RandomStrategyComponent: random_strategy_system,
        ComponentID.MoveComponent: move_system,
        ComponentID.RenderComponent: render_system
    }
