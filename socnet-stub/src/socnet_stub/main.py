from fastapi import FastAPI
from dotenv import load_dotenv
import os

from .database import engine
from .event_service import EventGenerator
from .routes import create_router

load_dotenv()


def create_app() -> FastAPI:
    agentic_generation = os.getenv("SOCNET_AGENTIC_GENERATION") or "false" == "true"
    event_generator = EventGenerator(engine, agentic_generation=agentic_generation)
    app = FastAPI(lifespan=event_generator.lifespan)
    app.include_router(create_router(event_generator))
    return app


app = create_app()
