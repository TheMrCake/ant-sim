#!/usr/bin/env python3

# Stdlib
from components import OdorComponent
import time

# Local
from util import *
from components import *
from entity import *
from systems import *
from resources import *
import parameters

def main() -> None:
    em: EntityManager = EntityManager()
    sm = SystemManager()
    renderer = PyGameRenderer() # Terminal_Renderer()

    nest: PreEntity = [
        NestComponent(),
        VisibleComponent(),
        PositionComponent(parameters.NEST_POS),
        DepositComponent(),
        RenderComponent("N", 0)
    ]
    ants: list[PreEntity] = [[
        AntComponent(),
        VisibleComponent(),
        MoveComponent(),
        PositionComponent(parameters.NEST_POS),
        RenderComponent("A", 1),
        StorageComponent(5),
        VisualComponent(2),
        ScoutStrategyComponent(),
        OdorComponent(4),
        MemoryComponent()]
        for i in range(parameters.NUM_ANTS)
    ]
    foods: list[PreEntity] = [[
        FoodComponent(),
        VisibleComponent(),
        PositionComponent(Position(20, 23)),
        RenderComponent("F", 2)]
        for i in range(500)
    ]

    initial_entities = [nest]
    initial_entities.extend(ants)
    initial_entities.extend(foods)
    em.add_entities(initial_entities)

    for component_id, system in sm.init_systems.items():
        entities = filter(lambda entity: entity.get_component(component_id) != None, em.entities.values())
        for entity in entities:
            system(entity)

    print("Starting simulation... Press Ctrl+C to stop.")
    
    while True:
        start_time = time.perf_counter()

        # Clear previous render buffer
        renderer.clear()

        # Run Systems sequentially
        for component_id, system in sm.systems.items():
            entities = filter(lambda entity: entity.get_component(component_id) != None, em.entities.values())
            for entity in list(entities):
                system(entity)

        # Present frame
        renderer.render()

        # Lock frame rate
        elapsed = time.perf_counter() - start_time
        sleep_time = parameters.TICK_TIME - elapsed
        if sleep_time > 0:
            time.sleep(sleep_time)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Caught keyboard interrupt. Stopping...")

