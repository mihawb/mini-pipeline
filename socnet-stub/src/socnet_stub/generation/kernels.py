from ..entities import User, Post, Follow, Rating, Comment
from .fake_providers import european_cities_provider
from .agent import generate_post_content, generate_comment_content
from ..state import State

from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session
from faker import Faker

import logging
from random import randint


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
        location=fake.european_city(),
    )


def generate_random_post(engine: Engine) -> Post | None:
    with Session(engine) as session:
        user_id = session.scalar(select(User.id).order_by(func.random()).limit(1))

    if user_id is None:
        logger.warning("Could not generate a post because no users exist")
        return None

    if State.agentic_generation:
        content = generate_post_content()
    else:
        content = fake.text(max_nb_chars=255)

    return Post(user_id=user_id, content=content)


def generate_random_follow(engine: Engine) -> Follow | None:
    with Session(engine) as session:
        user_pair = session.scalars(
            select(User.id).order_by(func.random()).limit(2)
        ).all()

    if len(user_pair) < 2:
        logger.warning("Could not generate a follow because not enough users exist")
        return None

    return Follow(follower_id=user_pair[0], following_id=user_pair[1])


def generate_random_rating(engine: Engine) -> Rating | None:
    with Session(engine) as session:
        user_id = session.scalar(select(User.id).order_by(func.random()).limit(1))
        post_id = session.scalar(select(Post.id).order_by(func.random()).limit(1))

    if user_id is None or post_id is None:
        logger.warning("Could not generate a rating with no users nor posts")
        return None

    return Rating(user_id=user_id, post_id=post_id, rating=randint(1, 6))


def generate_random_comment(engine: Engine) -> Comment | None:
    agentic = State.agentic_generation

    with Session(engine) as session:
        if agentic:
            post_columns = (Post.id, Post.content)
        else:
            post_columns = (Post.id,)

        user_id = session.scalar(select(User.id).order_by(func.random()).limit(1))
        post_data = session.execute(
            select(*post_columns).order_by(func.random()).limit(1)
        ).first()

    if user_id is None or post_data is None:
        logger.warning("Could not generate a comment with no users or posts")
        return None

    if agentic:
        content = generate_comment_content(post_data.content)
    else:
        content = fake.text(max_nb_chars=255)

    return Comment(user_id=user_id, post_id=post_data.id, content=content)
