#!/usr/bin/env python3

# Stdlib
from parameters import FOOD_SPAWN_RATE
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
            MemoryComponent(),
        ]
        for i in range(parameters.NUM_ANTS)
    ]

    initial_entities = [nest]
    initial_entities.extend(ants)
    em.add_entities(initial_entities)

    print("Starting simulation... Press Ctrl+C to stop.")

    food_spawn_counter: int = 0
    while True:
        food_spawn_counter -= 1
        start_time = time.perf_counter()

        # Clear previous render buffer
        renderer.clear()

        # Run Systems sequentially
        for component_id, system in sm.systems.items():
            entities = filter(lambda entity: entity.get_component(component_id) != None, em.entities.values())
            for entity in list(entities):
                system(entity)

        if food_spawn_counter <= 0:
            food_pos: Position = Position(random.choice(range(parameters.WORLD_SIZE)), random.choice(range(parameters.WORLD_SIZE)))
            new_foods: list[PreEntity] = [[
                    FoodComponent(),
                    VisibleComponent(),
                    PositionComponent(food_pos),
                    RenderComponent("F", 2),
                    PickupableComponent(),
                ]
                for _ in parameters.FOOD_SPAWN_RANGE
            ]
            em.add_entities(new_foods)
            food_spawn_counter = parameters.FOOD_SPAWN_RATE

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

