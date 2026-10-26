#!/usr/bin/env python3
import time
from util import *
from components import *
from systems import SystemManager
from resources import Renderer


def main() -> None:
    em: EntityManager = EntityManager()
    sm = SystemManager()
    renderer = Renderer()

    bee: PreEntity = (BeeComponent(), MoveComponent(), PositionComponent(), RenderComponent("B"), PollenComponent(), VisualComponent(2), RandomStrategyComponent())
    flower: PreEntity = (FlowerComponent(), PositionComponent(), PollenComponent(), RenderComponent("F"))
    hive: PreEntity = (HiveComponent(), PositionComponent())

    em.add_entities([bee, flower, hive])

    # Simulation loop parameters
    TICK_RATE = 1  # 1 step per second
    TICK_TIME = 1.0 / TICK_RATE

    print("Starting simulation... Press Ctrl+C to stop.")
    
    while True:
        start_time = time.perf_counter()

        # 1. Clear previous render buffer
        renderer.clear()

        # 2. Run Systems sequentially in exact order
        for component_id, system in sm.systems.items():
            entities = filter(lambda entity: entity.get(component_id, None) != None, em.entities.values())
            for entity in entities:
                system(entity)

        # 3. Present frame
        renderer.render()

        # 4. Lock frame rate
        elapsed = time.perf_counter() - start_time
        sleep_time = TICK_TIME - elapsed
        if sleep_time > 0:
            time.sleep(sleep_time)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Caught keyboard interrupt. Stopping...")

