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
    from resources import EntityManager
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

    def add_element(self, entity: Entity) -> None:
        EntityManager().remove_entity(entity.id)
        self.elements.append(list(entity.components.values()))

class StorageComponent(Component):
    capacity: int
    elements: list[PreEntity]

    def __init__(self, capacity: int) -> None:
        self.capacity = capacity
        self.elements = []
        self.id = ComponentID.StorageComponent

    def add_element(self, entity: Entity) -> None | Entity:
        if self.at_capacity():
            return entity
        EntityManager().remove_entity(entity.id)
        self.elements.append(list(entity.components.values()))

    def pop(self, index: int = 0) -> Entity:
        return EntityManager().add_entity_full(self.elements.pop(index))

    def at_capacity(self) -> bool:
        return len(self.elements) >= self.capacity
    
class MoveComponent(Component):
    new_position: Position

    def __init__(self, new_position: Position = Position(0, 0)) -> None:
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
    def __init__(self) -> None:
        self.remaining_releases = parameters.RECRUITER_RELEASES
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
        self.spread_denom = parameters.NEST_SPREAD_DENOM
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
        return mem.value

# Helper Classes
class Memory[T](ABC):
    value: T

    @abstractmethod
    def decay(self) -> None:
        pass

class PositionMemory(Memory[Position]):
    def __init__(self, pos: Position) -> None:
        self.value = pos

    def decay(self) -> None:
        decays = random.choices(parameters.DECAY_AMOUNTS, parameters.DECAY_WEIGHTS, k=2)
        self.value = self.value + Position(decays[0], decays[1])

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
