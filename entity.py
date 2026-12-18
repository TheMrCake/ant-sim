# Stdlib
from typing import TYPE_CHECKING
from uuid import UUID 
from typing import cast

# Local
from components import Component
if TYPE_CHECKING:
    from components import ComponentID


# Entity Manager
EntityID = UUID
PreEntity = list[Component]

class Entity():
    id: UUID
    components: dict[ComponentID, Component]

    def __init__(self, entity_id: UUID, pre_entity: PreEntity) -> None:
        self.id = entity_id
        self.components = {}

        for component in pre_entity:
            component.entity_id = entity_id
            self.components.update({component.id: component})  
      
    def get_component_or_panic[T](self, component_id: ComponentID) -> T:
        component = self.components[component_id]
        return cast(T, component)

    def get_component[T](self, component_id: ComponentID) -> T | None:
        component = self.components.get(component_id)
        return cast(T, component) if component is not None else None

    def has_component[T](self, component_id: ComponentID) -> bool:
        component = self.components.get(component_id)
        return True if component is not None else False
        

    def add_or_update_component(self, component: Component):
        self.components.update({component.id: component})

    def remove_component(self, component_id: ComponentID):
        self.components.pop(component_id, None)
