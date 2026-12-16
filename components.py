# Stdlib
from entity import EntityID
from abc import ABC
from enum import Enum

# Local
from util import Position
from util import Grid

# Components
class ComponentID(Enum):
    # Basic
    PositionComponent = 0
    MoveComponent = 1
    RenderComponent = 2
    StorageComponent = 3
    # Tags
    AntComponent = 4
    FoodComponent = 5
    NestComponent = 6
    VisibleComponent = 7
    BlockingComponent = 8
    PheromoneComponent = 9
    # Strategies
    RandomStrategyComponent = 10
    InputStrategyComponent = 11
    ScoutStrategyComponent = 12
    RecruitmentStrategyComponent = 13
    WorkerStrategyComponent = 13
    # Sensors
    VisualComponent = 14
    OdorComponent = 15
    # Pheromones
    TrailPheromoneComponent = 16
    ScoutPheromoneComponent = 17
    NestPheromoneComponent = 18
    RecruitmentPheromoneComponent = 19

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
    representation: str

    def __init__(self, representation: str) -> None:
        self.representation = representation
        self.id = ComponentID.RenderComponent

class StorageComponent(Component):
    capacity: int
    elements: list[EntityID]

    def __init__(self, count: int = 0) -> None:
        self.capacity = count
        self.elements = []
        self.id = ComponentID.StorageComponent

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
    
class RecruitmentStrategyComponent(Component):
    def __init__(self) -> None:
        self.id = ComponentID.RecruitmentStrategyComponent
    
class WorkerStrategyComponent(Component):
    def __init__(self) -> None:
        self.id = ComponentID.WorkerStrategyComponent
    
# Sensor Components
class VisualComponent(Component):
    range: int
    view: Grid[list[EntityID]] 

    def __init__(self, vision_range: int) -> None:
        self.range = vision_range
        vision_size = vision_range * 2 +1;
        self.view = Grid(vision_size, vision_size, lambda : [])
        self.id = ComponentID.VisualComponent

class OdorComponent(Component):
    range: int
    view: Grid[list[EntityID]] 

    def __init__(self, sense_range: int) -> None:
        self.range = sense_range
        vision_size = sense_range * 2 +1;
        self.view = Grid(vision_size, vision_size, lambda : [])
        self.id = ComponentID.OdorComponent

# Pheromone Components
class TrailPheromoneComponent(Component):
    amount: int

    def __init__(self, amount: int) -> None:
        self.amount = amount
        self.id = ComponentID.TrailPheromoneComponent

class ScoutPheromoneComponent(Component):
    amount: int

    def __init__(self, amount: int) -> None:
        self.amount = amount
        self.id = ComponentID.ScoutPheromoneComponent

class NestPheromoneComponent(Component):
    amount: int
     
    def __init__(self, amount: int) -> None:
        self.amount = amount
        self.id = ComponentID.NestPheromoneComponent

class RecruitmentPheromone(Component):
    amount: int

    def __init__(self, amount: int) -> None:
        self.amount = amount
        self.id = ComponentID.RecruitmentPheromoneComponent
