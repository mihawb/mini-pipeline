from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()  # won't one call in main.py suffice?

client = OpenAI(base_url=os.environ["AGENT_URL"], api_key=os.environ["AGENT_API_KEY"])

"""
mlx_lm.server --model mlx-community/gemma-3-1b-it-4bit --port 9999
(default 8080 the same as spark UI at master)
openai compeltions format

remove vllm from brew/uv and ollama from uv

use faker for profiles, gemma3:1b for posts and comments
"""

def generate_post_content() -> str:
	...


def generate_comment_content(post_content: str) -> str:
	...
