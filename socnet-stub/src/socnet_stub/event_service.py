import asyncio
import logging
from contextlib import suppress
from collections.abc import AsyncGenerator

from fastapi import FastAPI
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

from .generation import Generator, insert_entity
from .state import State

logger = logging.getLogger("SocialNetworkStub")


class EventGenerator:
    def __init__(self, engine: Engine):
        self.engine = engine
        self.generator = Generator(agentic=State.agentic_generation, engine=engine)

    async def run(self) -> None:
        while True:
            current_epm = State.events_per_minute

            if current_epm <= 0:
                await State.events_per_minute_changed.wait()
                State.events_per_minute_changed.clear()
                continue

            try:
                entity = self.generator()
                if entity is not None:
                    await asyncio.to_thread(insert_entity, self.engine, entity)
            except SQLAlchemyError:
                logger.exception("Could not insert generated event")

            try:
                await asyncio.wait_for(
                    State.events_per_minute_changed.wait(),
                    timeout=60 / current_epm,
                )
            except asyncio.TimeoutError:
                continue
            else:
                State.events_per_minute_changed.clear()

    async def lifespan(self, _: FastAPI) -> AsyncGenerator[None]:
        task = asyncio.create_task(self.run())
        try:
            yield
        finally:
            task.cancel()
            with suppress(asyncio.CancelledError):
                await task
