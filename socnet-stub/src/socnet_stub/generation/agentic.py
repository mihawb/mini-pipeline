from ..entities import User, Post, Comment

from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

import logging
import secrets
from random import choice

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SocialNetworkStub")


def generate_random_user(_: Engine) -> User:
    token = secrets.token_hex(4)
    return User(
        username=f"agent_{token}",
        email=f"agent_{token}@example.com",
        nickname=f"agent {token}",
        bio=f"Generated agentic test account {token}",
        location="Warsaw",
        website=None,
    )


def generate_random_post(engine: Engine) -> Post | None:
    with Session(engine) as session:
        user_id = session.scalar(select(User.id).order_by(func.random()).limit(1))

    if user_id is None:
        logger.warning("Could not generate a post because no users exist")
        return None

    return Post(
        user_id=user_id,
        content=f"Generated agentic post {secrets.token_urlsafe(16)}",
    )


def generate_random_comment(engine: Engine) -> Comment | None:
    with Session(engine) as session:
        user_id = session.scalar(select(User.id).order_by(func.random()).limit(1))
        post_id = session.scalar(select(Post.id).order_by(func.random()).limit(1))

        parent_comment_id = None
        if choice([True, False, False]):
            session.scalar(
                select(Comment.id)
                .where(Comment.post_id == post_id)
                .order_by(func.random())
                .limit(1)
            )

    if user_id is None or post_id is None:
        logger.warning("Could not generate a comment with no users nor posts")
        return None

    return Comment(
        user_id=user_id,
        post_id=post_id,
        parent_comment_id=parent_comment_id,
        content=f"Generated agentic comment {secrets.token_urlsafe(16)}",
    )
