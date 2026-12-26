import os

from dotenv import load_dotenv
from faker import Faker
from openai import OpenAI

from .fake_providers import comment_prompt_provider, post_promt_provider

load_dotenv()  # won't one call in main.py suffice?

MODEL = os.environ["AGENT_MODEL"]
SYSTEM_PROPMT = (
	"You're a user of a social media platform based around sharing short text posts. "
    "Emojis and hashtags are allowed on the platform."
)

client = OpenAI(base_url=os.environ["AGENT_URL"], api_key=os.environ["AGENT_API_KEY"])

fake = Faker(use_weighting=False)
fake.add_provider(post_promt_provider)
fake.add_provider(comment_prompt_provider)


def generate_post_content() -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROPMT},
            {"role": "user", "content": fake.post_prompt()},
        ],
    )
    return response.choices[0].message.content


def generate_comment_content(post_content: str) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROPMT},
            {"role": "user", "content": fake.comment_prompt(post_content)},
        ],
    )
    return response.choices[0].message.content
