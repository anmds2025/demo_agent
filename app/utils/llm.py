import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

_DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
_DEFAULT_EMBED_MODEL = os.getenv("OPENAI_EMBEDDINGS_MODEL", "text-embedding-3-small")


def get_openai_client() -> OpenAI:
	api_key = os.getenv("OPENAI_API_KEY")
	if not api_key:
		raise RuntimeError("OPENAI_API_KEY is not set. Please configure your .env")
	return OpenAI(api_key=api_key)


def get_chat_model() -> str:
	return _DEFAULT_MODEL


def get_embedding_model() -> str:
	return _DEFAULT_EMBED_MODEL
