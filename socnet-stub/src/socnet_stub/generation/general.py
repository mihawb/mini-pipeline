from ..entities import Base, User, Post, Follow, Rating
from ..state import State
from .agentic import (
    generate_random_user as user_agentic,
    generate_random_post as post_agentic,
    generate_random_comment as comment_agentic,
)
from .static import (
    generate_random_user as user_static,
    generate_random_post as post_static,
    generate_random_comment as comment_static,
)


from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

import logging
from random import choices, randint

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SocialNetworkStub")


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


class Generator:
    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def __call__(self) -> Base | None:
        generate_random_user = user_agentic if State.agentic_generation else user_static
        generate_random_post = post_agentic if State.agentic_generation else post_static
        generate_random_comment = (
            comment_agentic if State.agentic_generation else comment_static
        )

        gens = [
            (generate_random_user, 50),
            (generate_random_post, 50),
            (generate_random_follow, 50),
            (generate_random_rating, 50),
            (generate_random_comment, 50),
        ]

        return choices(
            population=[g[0] for g in gens],
            weights=[g[1] for g in gens],
            k=1,
        )[0](self.engine)


def insert_entity(engine: Engine, entity: Base) -> None:
    with Session(engine) as session:
        try:
            session.add(entity)
            session.commit()
            session.refresh(entity)
        except IntegrityError as ie:
            logger.warning(
                "Tried adding a row to `%s` which violated table's constraints (%s)",
                entity.__tablename__,
                str(ie.args[0]).partition("\n")[-1],
            )
        else:
            logger.info(
                "Added a row to `%s` with id=%s", entity.__tablename__, entity.id
            )
