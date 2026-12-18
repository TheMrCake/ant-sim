# Stdlib
from components import DepositComponent
from components import StorageComponent
from components import ComponentID
from typing import cast
from typing import TYPE_CHECKING
from typing import Literal
import random

# Local
import parameters
from components import *
from resources import EntityManager, PositionGrid, PyGameRenderer, OOB 
from entity import Entity
from components import *
from util import *

# Sensory Systems
def visual_system(entity: Entity) -> None:
    pg = PositionGrid()

    vm_comp: VisualComponent = entity.get_component_or_panic(ComponentID.VisualComponent)
    pos_comp: PositionComponent = entity.get_component_or_panic(ComponentID.PositionComponent)

    agent_pos = pos_comp.position

    pos_1: Position = Position(agent_pos.x - vm_comp.range, agent_pos.y - vm_comp.range)
    pos_2: Position = Position(agent_pos.x + vm_comp.range, agent_pos.y + vm_comp.range)

    def check_visual(elem: Literal[-1] | list[Entity]) -> bool:
        if elem == OOB:
            return True
        for e in elem:
            if e.get_component(ComponentID.VisibleComponent) is not None:
                return True
        return False

    vm_comp.view = pg.sub_grid(pos_1, pos_2).filter(check_visual)

def odor_system(entity: Entity) -> None:
    pg = PositionGrid()

    odor_comp: OdorComponent = entity.get_component_or_panic(ComponentID.OdorComponent)
    pos_comp: PositionComponent = entity.get_component_or_panic(ComponentID.PositionComponent)

    agent_pos = pos_comp.position

    pos_1: Position = Position(agent_pos.x - odor_comp.range, agent_pos.y - odor_comp.range)
    pos_2: Position = Position(agent_pos.x + odor_comp.range, agent_pos.y + odor_comp.range)

    def check_sense(elem: Literal[-1] | list[Entity]) -> bool:
        if elem == OOB:
            return True
        for e in elem:
            if e.get_component(ComponentID.PheromoneComponent) is not None:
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

    moves = open_directions(vm_comp.view)
    decision: Direction = random.choice(moves) if moves is not None else Direction.NONE
    move_comp.new_position = position_comp.position.move_position(decision) # stay put

def scout_strategy_system(entity: Entity) -> None:
    entity.get_component_or_panic(ComponentID.RenderComponent).color = parameters.SCOUT_STRAT_COLOR
    position_comp: PositionComponent = entity.get_component_or_panic(ComponentID.PositionComponent)
    cur_pos = position_comp.position
    move_comp: MoveComponent = entity.get_component_or_panic(ComponentID.MoveComponent)
    vm_comp: VisualComponent = entity.get_component_or_panic(ComponentID.VisualComponent)
    odor_comp: OdorComponent = entity.get_component_or_panic(ComponentID.OdorComponent)
    mem_comp: MemoryComponent = entity.get_component_or_panic(ComponentID.MemoryComponent)

    nest = desired_entities_from_view(vm_comp.view, ComponentID.NestComponent, cur_pos) or []
    if nest != []:
        mem_comp.refresh("nest_pos", PositionMemory(nest[0].get_component_or_panic(ComponentID.PositionComponent).position))

    food = desired_entities_from_view(vm_comp.view, ComponentID.FoodComponent, cur_pos)
    if food is not None:
        entity.remove_component(ComponentID.ScoutStrategyComponent)
        entity.add_or_update_component(RecruiterStrategyComponent())
        entity.get_component_or_panic(ComponentID.RenderComponent).color = parameters.RECRUITER_STRAT_COLOR
        food_pos = food[0].get_component_or_panic(ComponentID.PositionComponent).position
        mem_comp.refresh("food_pos", PositionMemory(food_pos))
        print("Scout found food!")
        return

    # RECRUITMENT PHEROMONES
    recruitment_pheromones = desired_entities_from_view(odor_comp.view, ComponentID.RecruitmentPheromoneComponent, cur_pos)
    if recruitment_pheromones is not None:
        entity.remove_component(ComponentID.ScoutStrategyComponent)
        entity.add_or_update_component(RecruiterStrategyComponent())
        target_pos = recruitment_pheromones[0].get_component_or_panic(ComponentID.PositionComponent).position
        mem_comp.refresh("target_pos", PositionMemory(target_pos))
        print("Ant got recruited!")
        return

    # TRAIL PHEROMONES
    trail_pheromones = desired_entities_from_view(odor_comp.view, ComponentID.TrailPheromoneComponent, cur_pos) or []
    if trail_pheromones != []:
        last_pos = mem_comp.get("last_pos", Position) or cur_pos

        trail_pheromones_dist_sq: dict[int, list[Position]] = {}
        for scout_pheromone in trail_pheromones:
            sp_pos_comp: PositionComponent = scout_pheromone.get_component_or_panic(ComponentID.PositionComponent)
            dist_sq: int = sp_pos_comp.position.distance_sq(cur_pos)
            poss = trail_pheromones_dist_sq.get(dist_sq)
            if poss is None:
                trail_pheromones_dist_sq.update({dist_sq: [sp_pos_comp.position]})
            else:
                poss.append(sp_pos_comp.position)

        asc_trail_pheromones = sorted(trail_pheromones_dist_sq.items(), key = lambda item: item[0])

        closest_trail_poss = [pos for pos in asc_trail_pheromones[0][1] if pos != last_pos]
        closest_trail_pos = random.choice(closest_trail_poss) if closest_trail_poss != [] else None

        if closest_trail_pos is not None:
            nest_pos = mem_comp.get("nest_pos", Position)
            nest_step = Position(0, 0)
            if nest_pos is not None:
                nest_step = cur_pos.unit_toward(nest_pos)

            trail_step = Position(0, 0)
            if closest_trail_pos is not None:
                trail_step = cur_pos.unit_toward(closest_trail_pos)

            desired_pos = cur_pos + (nest_step * -1) + trail_step
            decision = move_toward(cur_pos, desired_pos) or Direction.NONE

            if decision is Direction.NONE:
                moves = open_directions(vm_comp.view)
                decision = random.choice(moves) if moves is not None else Direction.NONE

            move_comp.new_position = cur_pos.move_position(move_closest(decision, vm_comp.view) or Direction.NONE)
            return
            
    # SCOUT PHEROMONES
    scout_pheromones = desired_entities_from_view(odor_comp.view, ComponentID.ScoutPheromoneComponent, cur_pos) or []

    # Calculate avg scout pheromone pos
    pheromone_avg = Position(0, 0)

    for pheromone in scout_pheromones:
        pos = pheromone.get_component_or_panic(ComponentID.PositionComponent).position
        pheromone_avg += pos

    decision: Direction = Direction.NONE
    if len(scout_pheromones) != 0:
        pheromone_avg.x = pheromone_avg.x // len(scout_pheromones) 
        pheromone_avg.y = pheromone_avg.y // len(scout_pheromones) 

        towards_avg_pheromone = move_toward(cur_pos, pheromone_avg) or Direction.NONE
        away_avg_pheromone = towards_avg_pheromone.opposite()

        decision = move_closest_rand(away_avg_pheromone, vm_comp.view) or Direction.NONE
    else:
        moves = open_directions(vm_comp.view)
        decision = random.choice(moves) if moves is not None else Direction.NONE

    move_comp.new_position = cur_pos.move_position(move_closest(decision, vm_comp.view) or Direction.NONE)

    release_pheromone(cur_pos, ComponentID.ScoutPheromoneComponent, parameters.SCOUT_ADD_STRENGTH)


def recruiter_strategy_system(entity: Entity) -> None:
    entity.get_component_or_panic(ComponentID.RenderComponent).color = parameters.RECRUITER_STRAT_COLOR
    position_comp: PositionComponent = entity.get_component_or_panic(ComponentID.PositionComponent)
    cur_pos = position_comp.position
    move_comp: MoveComponent = entity.get_component_or_panic(ComponentID.MoveComponent)
    vm_comp: VisualComponent = entity.get_component_or_panic(ComponentID.VisualComponent)
    recruiter_comp: RecruiterStrategyComponent = entity.get_component_or_panic(ComponentID.RecruiterStrategyComponent)
    mem_comp: MemoryComponent = entity.get_component_or_panic(ComponentID.MemoryComponent)

    recruiter_comp.remaining_ticks -= 1
    if recruiter_comp.remaining_ticks <= 0:
        entity.remove_component(ComponentID.RecruiterStrategyComponent)
        entity.add_or_update_component(ScoutStrategyComponent())
        mem_comp.forget("food_pos")
        mem_comp.forget("target_pos")
        print("Recruiter lost food, becoming scout")
        return

    foods = desired_entities_from_view(vm_comp.view, ComponentID.FoodComponent, cur_pos) or []
    if len(foods) > 0:
        f_p_comp: PositionComponent = foods[0].get_component_or_panic(ComponentID.PositionComponent)
        food_pos = f_p_comp.position
        mem_comp.refresh("food_pos", PositionMemory(food_pos))

    target_pos = mem_comp.get("food_pos", Position) or mem_comp.get("target_pos", Position)
    if target_pos is None:
        # The food is gone, lets go find new food
        entity.remove_component(ComponentID.RecruiterStrategyComponent)
        entity.add_or_update_component(ScoutStrategyComponent())
        print("Recruiter lost food, becoming scout")
        return

    towards_food = move_toward(cur_pos, target_pos)
    if towards_food is not None:
        decision = move_closest_rand(towards_food, vm_comp.view) or Direction.NONE
        if decision == Direction.NONE:
            entity.remove_component(ComponentID.RecruiterStrategyComponent)
            entity.add_or_update_component(ScoutStrategyComponent())
            print("Ant is confused, going to scout")
            return
        move_comp.new_position = cur_pos.move_position(decision)
        return

    # Release recruitment pheromone -- WE WANT YOU!!! (only if we see food)

    if foods != []:
        release_pheromone(cur_pos, ComponentID.RecruitmentPheromoneComponent, parameters.RECRUITMENT_ADD_STRENGTH)

    recruiter_comp.remaining_releases -= 1
    if recruiter_comp.remaining_releases <= 0:        
        entity.remove_component(ComponentID.RecruiterStrategyComponent)
        entity.add_or_update_component(WorkerStrategyComponent())
        print("Done recruiting, becoming worker")

def worker_strategy_system(entity: Entity) -> None:    
    entity.get_component_or_panic(ComponentID.RenderComponent).color = parameters.WORKER_STRAT_COLOR
    position_comp: PositionComponent = entity.get_component_or_panic(ComponentID.PositionComponent)
    cur_pos = position_comp.position
    move_comp: MoveComponent = entity.get_component_or_panic(ComponentID.MoveComponent)
    vm_comp: VisualComponent = entity.get_component_or_panic(ComponentID.VisualComponent)
    odor_comp: OdorComponent = entity.get_component_or_panic(ComponentID.OdorComponent)
    storage_comp: StorageComponent = entity.get_component_or_panic(ComponentID.StorageComponent)
    mem_comp: MemoryComponent = entity.get_component_or_panic(ComponentID.MemoryComponent)

    if storage_comp.at_capacity() is False:
        pick_up(storage_comp, cur_pos, ComponentID.FoodComponent)

    nest_like_entities = (
        desired_entities_from_view(vm_comp.view, ComponentID.NestComponent, cur_pos) or
        desired_entities_from_view(odor_comp.view, ComponentID.NestPheromoneComponent, cur_pos) or
        []
    )
    if nest_like_entities != []:
        n_p_comp: PositionComponent = nest_like_entities[0].get_component_or_panic(ComponentID.PositionComponent)
        nest_pos = n_p_comp.position
        mem_comp.refresh("nest_pos", PositionMemory(nest_pos))
        if nest_pos == cur_pos:
            deposit(storage_comp, nest_like_entities[0].get_component_or_panic(ComponentID.DepositComponent))
            entity.remove_component(ComponentID.WorkerStrategyComponent)
            entity.add_or_update_component(ScoutStrategyComponent())
            print("Deposited goods, becoming scout")
            return

        move_comp.new_position = cur_pos.move_position(move_closest(move_toward(cur_pos, nest_pos) or Direction.NONE, vm_comp.view) or Direction.NONE)
        release_pheromone(cur_pos, ComponentID.TrailPheromoneComponent, parameters.TRAIL_ADD_STRENGTH)
        return

    nest_pos = mem_comp.get("nest_pos", Position)

    trail_pheromones = desired_entities_from_view(odor_comp.view, ComponentID.TrailPheromoneComponent, cur_pos) or []
    closest_trail_pos = cur_pos
    if trail_pheromones != []:
        last_pos = mem_comp.get("last_pos", Position) or cur_pos

        trail_pheromones_dist_sq: dict[int, list[Position]] = {}
        for scout_pheromone in trail_pheromones:
            sp_pos_comp: PositionComponent = scout_pheromone.get_component_or_panic(ComponentID.PositionComponent)
            dist_sq: int = sp_pos_comp.position.distance_sq(cur_pos)
            poss = trail_pheromones_dist_sq.get(dist_sq)
            if poss is None:
                trail_pheromones_dist_sq.update({dist_sq: [sp_pos_comp.position]})
            else:
                poss.append(sp_pos_comp.position)

        asc_trail_pheromones = sorted(trail_pheromones_dist_sq.items(), key = lambda item: item[0])

        closest_trail_poss = [pos for pos in asc_trail_pheromones[0][1] if pos != last_pos]
        closest_trail_pos = random.choice(closest_trail_poss) if closest_trail_poss != [] else None

    nest_step = Position(0, 0)
    if nest_pos is not None:
        nest_step = cur_pos.unit_toward(nest_pos)

    trail_step = Position(0, 0)
    if closest_trail_pos is not None:
        trail_step = cur_pos.unit_toward(closest_trail_pos)

    desired_pos = cur_pos + nest_step + trail_step
    decision = move_toward(cur_pos, desired_pos) or Direction.NONE

    if decision is Direction.NONE:
        moves = open_directions(vm_comp.view)
        decision = random.choice(moves) if moves is not None else Direction.NONE
        
    move_comp.new_position = cur_pos.move_position(move_closest_rand(decision, vm_comp.view) or Direction.NONE) or cur_pos
    release_pheromone(cur_pos, ComponentID.TrailPheromoneComponent, parameters.TRAIL_ADD_STRENGTH)

# Strategy Systems Helpers
def deposit(storage_comp: StorageComponent, deposit_component: DepositComponent) -> None:
    for _ in range(len(storage_comp.elements)):
        deposit_component.add_element(storage_comp.pop())

def pick_up(storage_comp: StorageComponent, pos: Position, desired_component: ComponentID) -> None:
    entities = [e for e in PositionGrid().grid.get_at(pos) if e.has_component(ComponentID.PickupableComponent) and e.has_component(desired_component)]
    if len(entities) > 0:
        for entity in entities:
            if storage_comp.add_element(list(entity.components.values())) is not None:
                return
            EntityManager().remove_entity(entity.id)

def release_pheromone(pos: Position, pheromone_id: ComponentID, add_strength: int):
    pg: PositionGrid = PositionGrid()
    em: EntityManager = EntityManager()

    gen = (entity for entity in pg.grid.get_at(pos)
                              if entity.has_component(ComponentID.PheromoneComponent))
    ph_comp: Any = create_component_from_id(pheromone_id)

    pheromone_entity = (next(gen, None) or
        em.add_entity_full([
            PheromoneComponent(),
            RenderComponent("P", 5, ph_comp.color),
            PositionComponent(pos),
            ph_comp
        ]))

    phero_comp: Any = pheromone_entity.get_component(pheromone_id)
    if phero_comp is None:
        phero_comp = ph_comp
        pheromone_entity.add_or_update_component(phero_comp)
    phero_comp.amount += add_strength

def move_closest_rand(desired_direction: Direction, view: Grid[list[Entity] | Literal[-1]]) -> Direction | None:
    out = move_closest(desired_direction, view)

    if out is None:
        return None

    open_moves = open_directions(view)

    if open_moves is None:
        return None

    num_turns = random.choices(range((len(DIRECTIONS) + 1) // 2), parameters.RANDOM_TURN_CHANCE)[0]
    turn_direction = random.choice(range(2))

    for _ in range(num_turns):
        if turn_direction == 0:
            out = out.left()
        else:
            out = out.right()

    while out not in open_moves:
        if turn_direction == 0:
            out = out.left()
        else:
            out = out.right()
        
    return out

def move_closest(desired_direction: Direction, view: Grid[list[Entity] | Literal[-1]]) -> Direction | None:
    open_moves = open_directions(view) or []
    if len(open_moves) == 0:
        return None
    if desired_direction == Direction.NONE:
        return random.choice(open_moves)
    if desired_direction in open_moves:
        return desired_direction

    current_direction: Direction = desired_direction.left()
    for d in DIRECTIONS:
        if current_direction in open_moves:
            return current_direction
        current_direction = current_direction.left()

    return None
                
def move_toward(current_pos: Position, desired_pos: Position) -> Direction | None:
    if current_pos == desired_pos:
        return None

    direction_index = len(DIRECTIONS) // 2

    if desired_pos.x > current_pos.x:
        direction_index += 1
    elif desired_pos.x < current_pos.x:
        direction_index -= 1

    if desired_pos.y > current_pos.y:
        direction_index += 3
    elif desired_pos.y < current_pos.y:
        direction_index -= 3

    return DIRECTIONS[direction_index]

def desired_entities_from_view(view: Grid[list[Entity] | Literal[-1]], desired: ComponentID, perspective_pos: Position) -> list[Entity] | None:
    desired_entities: list[Entity] = []

    # check every cell in view
    for cell_entities in view.buffer:
        if cell_entities is None or cell_entities == [] or cell_entities == -1:
            continue

        for entity_index in range(len(cell_entities)):
            entity = cell_entities[entity_index]
            if entity is None:
                print(f"Unknown entity: {cell_entities[entity_index]}")
                continue
            if entity.has_component(desired):
                desired_entities.append(entity)

    if len(desired_entities) == 0:
        return None
    desired_entities.sort(key = lambda item: item.get_component_or_panic(ComponentID.PositionComponent).position.distance_sq(perspective_pos))
    return desired_entities

def open_directions(view: Grid[Literal[-1] | list[Entity]]) -> list[Direction] | None:
    center = Position(view.width // 2, view.height // 2)

    open_directions: list[Direction] = []
    # check neighbouring cell in every direction
    for direction in DIRECTIONS:
        if direction == Direction.NONE:
            continue
        neighbour_pos = center.move_position(direction)
        cell = view.get_at(neighbour_pos)

        # OOB (-1) and blocking cells fail this
        match cell:
            case -1:
                continue
            case _:
                if True in [e.has_component(ComponentID.BlockingComponent) for e in cell]:
                    continue
        open_directions.append(direction)

    if len(open_directions) == 0:
        return None
    return open_directions

# Misc Systems
def nest_system(entity: Entity) -> None:
    print(f"Nest food: {len(entity.get_component_or_panic(ComponentID.DepositComponent).elements)}")
    cur_pos: Position = entity.get_component_or_panic(ComponentID.PositionComponent).position
    release_pheromone(cur_pos, ComponentID.NestPheromoneComponent, parameters.NEST_ADD_STRENGTH)

def pheromone_system(entity: Entity) -> None:
    # This whole pheromone stuff is genuinely some of the worst code I have written I am so sorry
    # I would make this all so much better if I were to do this again, but here we are
    phero_components: list[Component] = [e for e in [
        entity.get_component(ComponentID.TrailPheromoneComponent),
        entity.get_component(ComponentID.ScoutPheromoneComponent),
        entity.get_component(ComponentID.RecruitmentPheromoneComponent),
        entity.get_component(ComponentID.NestPheromoneComponent),
    ] if e is not None]

    if len(phero_components) <= 0:
        EntityManager().remove_entity(entity.id)
        return

    phero_components.sort(key = lambda e: cast(BasePheromone, e).amount, reverse = True)

    # Make pheromone color match pheromone with most amount on tile
    render_comp: RenderComponent = entity.get_component_or_panic(ComponentID.RenderComponent)
    render_comp.color = cast(BasePheromone, phero_components[0]).color

    for phero_comp in phero_components:
        if phero_comp is None:
            continue
        base_phero = cast(BasePheromone, phero_comp)
        base_phero.decay()
        if base_phero.amount <= 0:
            entity.remove_component(phero_comp.id)

        if issubclass(type(phero_comp), SpreadablePheromone):
            # spread it somehow
            cast(SpreadablePheromone, phero_comp).spread_denom

def memory_decay_system(entity: Entity) -> None:
    mem_comp: MemoryComponent = entity.get_component_or_panic(ComponentID.MemoryComponent)
    keys_to_pop: list[str] = []
    for key, memory in mem_comp.memories.items():
        memory.decay()
        if memory.age >= memory.max_age:
            keys_to_pop.append(key)
    for key in keys_to_pop:
        mem_comp.memories.pop(key)

def move_system(entity: Entity) -> None:
    pg = PositionGrid()
    entity_id: EntityID = entity.get_component_or_panic(ComponentID.MoveComponent).entity_id
    old_pos: Position = copy(entity.get_component_or_panic(ComponentID.PositionComponent).position)
    new_pos: Position = entity.get_component_or_panic(ComponentID.MoveComponent).new_position
    if new_pos is None:
        return

    pg.update(entity_id, old_pos, new_pos)
    entity.get_component_or_panic(ComponentID.PositionComponent).position = new_pos
    mem_comp: MemoryComponent | None = entity.get_component(ComponentID.MemoryComponent)
    if mem_comp is not None:
        mem_comp.refresh("last_pos", PositionMemory(old_pos))

def render_system(entity: Entity) -> None:
    render_comp: RenderComponent = entity.get_component_or_panic(ComponentID.RenderComponent)
    pos: Position = entity.get_component_or_panic(ComponentID.PositionComponent).position
    PyGameRenderer().buffer.get_at(pos).append((render_comp.priority, render_comp.repr, render_comp.color))

class SystemManager():
    # The system must be registered in this dict,
    # with the primary component that is required
    # in the correct order
    systems: dict[ComponentID, Callable[[Entity], None]] = {
        # Pheromone Systems
        ComponentID.PheromoneComponent: pheromone_system,
        # Sensory Systems
        ComponentID.VisualComponent: visual_system,
        ComponentID.OdorComponent: odor_system,
        # Strategy Systems
        ComponentID.InputStrategyComponent: input_strategy_system,
        ComponentID.RandomStrategyComponent: random_strategy_system,
        ComponentID.ScoutStrategyComponent: scout_strategy_system,
        ComponentID.RecruiterStrategyComponent: recruiter_strategy_system,
        ComponentID.WorkerStrategyComponent: worker_strategy_system,
        # Other Systems
        ComponentID.NestComponent: nest_system,
        ComponentID.MemoryComponent: memory_decay_system,
        ComponentID.MoveComponent: move_system,
        ComponentID.RenderComponent: render_system
    }
