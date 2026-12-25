from ..entities import Base
from .kernels import (
    generate_random_user,
    generate_random_post,
    generate_random_follow,
    generate_random_rating,
    generate_random_comment,
)

from sqlalchemy import Engine
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

import logging
from random import choices

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SocialNetworkStub")


class Generator:
    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def __call__(self) -> Base | None:
        kernels = [
            (generate_random_user, 50),
            (generate_random_post, 50),
            (generate_random_follow, 50),
            (generate_random_rating, 50),
            (generate_random_comment, 50),
        ]

        return choices(
            population=[g[0] for g in kernels],
            weights=[g[1] for g in kernels],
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
