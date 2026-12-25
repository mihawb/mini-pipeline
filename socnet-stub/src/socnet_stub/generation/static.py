from ..entities import User, Post, Comment
from .fake_providers import european_cities_provider

from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session
from faker import Faker

import logging
import secrets
from random import choice

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SocialNetworkStub")

fake = Faker(use_weighting=False)
fake.add_provider(european_cities_provider)


def generate_random_user(_: Engine) -> User:
    prof = fake.simple_profile()
    return User(
        username=prof["username"],
        email=prof["mail"],
        nickname=prof["name"],
        bio=fake.text(max_nb_chars=255),
        location=fake.european_city,
    )


def generate_random_post(engine: Engine) -> Post | None:
    with Session(engine) as session:
        user_id = session.scalar(select(User.id).order_by(func.random()).limit(1))

    if user_id is None:
        logger.warning("Could not generate a post because no users exist")
        return None

    return Post(
        user_id=user_id,
        content=fake.text(max_nb_chars=255),
    )


def generate_random_comment(engine: Engine) -> Comment | None:
    with Session(engine) as session:
        user_id = session.scalar(select(User.id).order_by(func.random()).limit(1))
        post_id = session.scalar(select(Post.id).order_by(func.random()).limit(1))

    if user_id is None or post_id is None:
        logger.warning("Could not generate a comment with no users nor posts")
        return None

    return Comment(
        user_id=user_id,
        post_id=post_id,
        content=fake.text(max_nb_chars=255),
    )
