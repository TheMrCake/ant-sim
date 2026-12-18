# Stdlib
from typing import Any
from abc import ABC, abstractmethod
from typing import Literal
from typing import TYPE_CHECKING
from enum import Enum
import random

# PyGame
from pygame import Color

# Local
from util import Position
from util import Grid
import parameters

if TYPE_CHECKING:
    from entity import EntityID, Entity, PreEntity

# Components
class ComponentID(Enum):
    # Basic
    PositionComponent = 0
    MoveComponent = 1
    RenderComponent = 2
    StorageComponent = 3
    DepositComponent = 4
    # Tags
    AntComponent = 5
    FoodComponent = 6
    NestComponent = 7
    VisibleComponent = 8
    BlockingComponent = 9
    PheromoneComponent = 10
    PickupableComponent = 11
    # Strategies
    RandomStrategyComponent = 12
    InputStrategyComponent = 13
    ScoutStrategyComponent = 14
    RecruiterStrategyComponent = 15
    WorkerStrategyComponent = 17
    # Sensors
    VisualComponent = 18
    OdorComponent = 19
    # Pheromones
    TrailPheromoneComponent = 20
    ScoutPheromoneComponent = 21
    NestPheromoneComponent = 22
    RecruitmentPheromoneComponent = 23
    # Other
    MemoryComponent = 24

class Component(ABC):
    entity_id: EntityID
    id: ComponentID


# Basic Components
class PositionComponent(Component):
    position: Position

    def __init__(self, position: Position = Position(0, 0)) -> None:
        self.position = position
        self.id = ComponentID.PositionComponent

class RenderComponent(Component):
    repr: str
    priority: int
    color: Color

    def __init__(self, representation: str, priority: int, color: Color = parameters.FOREGROUND_COLOR) -> None:
        self.repr = representation
        self.priority = priority
        self.color = color
        self.id = ComponentID.RenderComponent

class DepositComponent(Component):
    elements: list[PreEntity]

    def __init__(self) -> None:
        self.elements = []
        self.id = ComponentID.DepositComponent

    def add_element(self, pre_entity: PreEntity) -> None:
        self.elements.append(pre_entity)

class StorageComponent(Component):
    capacity: int
    elements: list[PreEntity]

    def __init__(self, capacity: int) -> None:
        self.capacity = capacity
        self.elements = []
        self.id = ComponentID.StorageComponent

    def add_element(self, pre_entity: PreEntity) -> None | PreEntity:
        if self.at_capacity():
            return pre_entity
        self.elements.append(list(pre_entity))

    def pop(self, index: int = 0) -> PreEntity:
        return self.elements.pop(index)

    def at_capacity(self) -> bool:
        return len(self.elements) >= self.capacity
    
class MoveComponent(Component):
    new_position: Position | None

    def __init__(self, new_position: Position | None = None) -> None:
        self.new_position = new_position
        self.id = ComponentID.MoveComponent

# Tag Components
class AntComponent(Component):
    def __init__(self) -> None:
        self.id = ComponentID.AntComponent

class FoodComponent(Component):
    def __init__(self) -> None:
        self.id = ComponentID.FoodComponent

class NestComponent(Component):
    def __init__(self) -> None:
        self.id = ComponentID.NestComponent

class VisibleComponent(Component):
    def __init__(self) -> None:
        self.id = ComponentID.VisibleComponent

class BlockingComponent(Component):
    def __init__(self) -> None:
        self.id = ComponentID.BlockingComponent

class PheromoneComponent(Component):
    def __init__(self) -> None:
        self.id = ComponentID.PheromoneComponent

class PickupableComponent(Component):
    def __init__(self) -> None:
        self.id = ComponentID.PickupableComponent
# Strategy Components
class RandomStrategyComponent(Component):
    def __init__(self) -> None:
        self.id = ComponentID.RandomStrategyComponent

class InputStrategyComponent(Component):
    def __init__(self) -> None:
        self.id = ComponentID.InputStrategyComponent
    
class ScoutStrategyComponent(Component):
    def __init__(self) -> None:
        self.id = ComponentID.ScoutStrategyComponent
    
class RecruiterStrategyComponent(Component):
    remaining_releases: int
    remaining_ticks: int
    def __init__(self) -> None:
        self.remaining_releases = parameters.RECRUITER_RELEASES
        self.remaining_ticks = parameters.RECRUITER_SEARCH_TICKS
        self.id = ComponentID.RecruiterStrategyComponent
    
class WorkerStrategyComponent(Component):
    def __init__(self) -> None:
        self.id = ComponentID.WorkerStrategyComponent
    
# Sensor Components
class VisualComponent(Component):
    range: int
    view: Grid[Literal[-1] | list[Entity]] 

    def __init__(self, vision_range: int) -> None:
        self.range = vision_range
        vision_size = vision_range * 2 +1;
        self.view = Grid(vision_size, vision_size, lambda : [])
        self.id = ComponentID.VisualComponent

class OdorComponent(Component):
    range: int
    view: Grid[Literal[-1] | list[Entity]] 

    def __init__(self, sense_range: int) -> None:
        self.range = sense_range
        vision_size = sense_range * 2 +1;
        self.view = Grid(vision_size, vision_size, lambda : [])
        self.id = ComponentID.OdorComponent

# Pheromone Components
class BasePheromone(ABC):
    amount: int
    color: Color

    @abstractmethod
    def decay(self) -> None:
        pass

class SpreadablePheromone():
    spread_denom: int

class TrailPheromoneComponent(Component, BasePheromone):
    def __init__(self) -> None:
        self.amount = parameters.TRAIL_BASE_STRENGTH
        self.color = parameters.TRAIL_COLOR
        self.id = ComponentID.TrailPheromoneComponent

    def decay(self) -> None:
        self.amount -= parameters.TRAIL_DECAY_AMOUNT

class ScoutPheromoneComponent(Component, BasePheromone):
    def __init__(self) -> None:
        self.amount = parameters.SCOUT_BASE_STRENGTH
        self.color = parameters.SCOUT_COLOR
        self.id = ComponentID.ScoutPheromoneComponent

    def decay(self) -> None:
        self.amount -= parameters.SCOUT_DECAY_AMOUNT

class NestPheromoneComponent(Component, BasePheromone, SpreadablePheromone):
    def __init__(self) -> None:
        self.amount = parameters.NEST_BASE_STRENGTH
        self.color = parameters.NEST_COLOR
        self.spread_denom = parameters.NEST_SPREAD_DENOM
        self.id = ComponentID.NestPheromoneComponent

    def decay(self) -> None:
        self.amount -= parameters.NEST_DECAY_AMOUNT

class RecruitmentPheromoneComponent(Component, BasePheromone, SpreadablePheromone):
    def __init__(self) -> None:
        self.amount = parameters.RECRUITMENT_BASE_STRENGTH
        self.color = parameters.RECRUITMENT_COLOR
        self.spread_denom = parameters.RECRUITMENT_SPREAD_DENOM
        self.id = ComponentID.RecruitmentPheromoneComponent

    def decay(self) -> None:
        self.amount -= parameters.RECRUITMENT_DECAY_AMOUNT

# Other Components
class MemoryComponent(Component):
    memories: dict[str, Memory[Any]]

    def __init__(self) -> None:
        self.memories = {}
        self.id = ComponentID.MemoryComponent

    def get[T](self, key: str, _mem_type: type[T]) -> T | None:
        mem = self.memories.get(key)
        if mem is None:
            return None
        return mem.fuzzed()

    def forget[T](self, key: str) -> None:
        self.memories.pop(key, None)

    def refresh(self, key: str, value: Memory[Any]):
        mem = self.memories.get(key)
        if mem is None:
            self.memories.update({key: value})
            return
        mem.refresh(value.value)

# Helper Classes
class Memory[T](ABC):
    value: T
    age: int
    max_age: float
    fuzz_per_tick: float
    max_fuzz: float

    def __init__(self, value: T, max_age: int, fuzz_per_tick: float, max_fuzz: float) -> None:
        self.value = value
        self.age = 0
        self.max_age = max_age
        self.max_fuzz = max_fuzz
        self.fuzz_per_tick = fuzz_per_tick

    def decay(self) -> None:
        self.age += 1

    def refresh(self, value: T) -> None:
        self.value = value
        self.age = 0

    def fuzzed(self) -> T:
        sigma = min(self.fuzz_per_tick * (self.age ** 2), self.max_fuzz)
        if sigma == 0:
            return self.value
        return self.gauss(self.value, sigma)

    @abstractmethod
    def gauss(self, value: T, sigma: float) -> T:
        pass

class PositionMemory(Memory[Position]):
    def __init__(self, pos: Position) -> None:
        self.value = pos
        self.age = 0
        self.max_age = parameters.MEMORY_MAX_AGE
        self.fuzz_per_tick = parameters.MEMORY_FUZZ_PER_TICK
        self.max_fuzz = parameters.MEMORY_MAX_FUZZ

    def gauss(self, value: Position, sigma: float) -> Position:
        return Position(round(value.x + random.gauss(0, sigma)), round(value.y + random.gauss(0, sigma)))

COMPONENT_REGISTRY: dict[ComponentID, type[Component]] = {
    ComponentID.PositionComponent: PositionComponent,
    ComponentID.MoveComponent: MoveComponent,
    ComponentID.RenderComponent: RenderComponent,
    ComponentID.StorageComponent: StorageComponent,
    ComponentID.AntComponent: AntComponent,
    ComponentID.FoodComponent: FoodComponent,
    ComponentID.NestComponent: NestComponent,
    ComponentID.VisibleComponent: VisibleComponent,
    ComponentID.BlockingComponent: BlockingComponent,
    ComponentID.PickupableComponent: PickupableComponent,
    ComponentID.PheromoneComponent: PheromoneComponent,
    ComponentID.RandomStrategyComponent: RandomStrategyComponent,
    ComponentID.InputStrategyComponent: InputStrategyComponent,
    ComponentID.ScoutStrategyComponent: ScoutStrategyComponent,
    ComponentID.RecruiterStrategyComponent: RecruiterStrategyComponent,
    ComponentID.WorkerStrategyComponent: WorkerStrategyComponent,
    ComponentID.VisualComponent: VisualComponent,
    ComponentID.OdorComponent: OdorComponent,
    ComponentID.TrailPheromoneComponent: TrailPheromoneComponent,
    ComponentID.ScoutPheromoneComponent: ScoutPheromoneComponent,
    ComponentID.NestPheromoneComponent: NestPheromoneComponent,
    ComponentID.RecruitmentPheromoneComponent: RecruitmentPheromoneComponent,
    ComponentID.MemoryComponent: MemoryComponent,
}

def create_component_from_id(component_id: ComponentID, *args: Any, **kwargs: Any) -> Component:
    return COMPONENT_REGISTRY[component_id](*args, **kwargs)
