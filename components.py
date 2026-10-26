from uuid import uuid1
from uuid import UUID
from abc import ABC
from enum import Enum
from util import Position
from util import Grid

EntityID = UUID

# Components
class ComponentID(Enum):
    # Basic
    PositionComponent = 0
    MoveComponent = 1
    RenderComponent = 2
    PollenComponent = 3
    # Tags
    BeeComponent = 4
    FlowerComponent = 5
    HiveComponent = 6
    # Strategies
    RandomStrategyComponent = 7
    # Sensors
    VisualComponent = 8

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

class PollenComponent(Component):
    count: int

    def __init__(self, count: int = 0) -> None:
        self.count = count
        self.id = ComponentID.PollenComponent

class MoveComponent(Component):
    new_position: Position

    def __init__(self, new_position: Position = Position(0, 0)) -> None:
        self.new_position = new_position
        self.id = ComponentID.MoveComponent

# Tag Components
class BeeComponent(Component):
    def __init__(self) -> None:
        self.id = ComponentID.BeeComponent

class FlowerComponent(Component):
    def __init__(self) -> None:
        self.id = ComponentID.FlowerComponent

class HiveComponent(Component):
    def __init__(self) -> None:
        self.id = ComponentID.HiveComponent


# Strategy Components
class RandomStrategyComponent(Component):
    def __init__(self) -> None:
        self.id = ComponentID.RandomStrategyComponent


# Sensor Components
class VisualComponent(Component):
    vision_range: int
    view: Grid[list[EntityID]] 

    def __init__(self, vision_range) -> None:
        self.vision_range = vision_range
        self.view = [[] * pow((vision_range * 2) + 1, 2)]
        self.id = ComponentID.VisualComponent

# Entity Manager

PreEntity = tuple[Component]
Entity = dict[ComponentID, Component]
class EntityManager():
    instance = None
    entities: dict[EntityID, Entity] = {}

    # Singleton implementation ;(
    def __new__(em):
        if em.instance is None:
            em.instance = super().__new__(em)

        return em.instance


    def get_entity(self, entity_id: EntityID) -> Entity:
        entity: Entity | None = self.entities.get(entity_id, None)
        if entity == None:
            return []
        return entity

    def add_entities(self, pre_entities: list[PreEntity]) -> list[EntityID]:
        entity_ids: list[EntityID] = []

        for pre_entity in pre_entities:
            entity_ids.append(self.add_entity(pre_entity))

        return entity_ids
            

    def add_entity(self, pre_entity: PreEntity) -> EntityID:
        entity_id = uuid1()
        
        entity: Entity = {}
        for component in pre_entity:
            component.entity_id = entity_id
            entity.update({component.id: component})
        self.entities.update({entity_id: entity})
        return entity_id

    def remove_entity(self, entity_id: EntityID) -> None:
        self.entities.pop(entity_id, None)
            

    def add_component(self, entity_id: EntityID, component: Component) -> None:
        entity: Entity | None = self.entities.get(entity_id, None)
        if entity == None:
            return
        entity.update({component.id: component})

    def remove_component(self, entity_id: EntityID, component: ComponentID) -> None:
        entity: Entity | None = self.entities.get(entity_id, None)
        if entity == None:
            return
        entity.pop(component, None)
