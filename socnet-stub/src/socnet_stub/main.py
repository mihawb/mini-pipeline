import os

from dotenv import load_dotenv
from fastapi import FastAPI

from .database import create_database_engine
from .event_service import EventGenerator
from .routes import create_router
from .state import State

load_dotenv()


def create_app() -> FastAPI:
    State.agentic_generation = os.getenv("SOCNET_AGENTIC_GENERATION") or "false" == "true"
    engine = create_database_engine()
    event_generator = EventGenerator(engine)
    app = FastAPI(lifespan=event_generator.lifespan)
    app.include_router(create_router())
    return app


app = create_app()
