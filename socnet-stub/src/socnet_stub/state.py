import asyncio
import logging


logger = logging.getLogger("SocialNetworkStub")


class State:
    agentic_generation = False
    events_per_minute = 0
    events_per_minute_changed = asyncio.Event()

    def __new__(cls):
        raise TypeError("State is a class-level namespace")

    @classmethod
    def update_events_per_minute(cls, requested_events_per_minute: int) -> int:
        cls.events_per_minute = max(0, min(requested_events_per_minute, 1000))
        cls.events_per_minute_changed.set()
        logger.info(
            "Event generation speed updated to %s events/min",
            cls.events_per_minute,
        )
        return cls.events_per_minute
