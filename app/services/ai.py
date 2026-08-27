import hashlib
import math
import random
from functools import cached_property
from app.core.config import settings


class AIService:
    @cached_property
    def client(self):
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is required when MOCK_AI=false")
        from openai import OpenAI
        return OpenAI(api_key=settings.openai_api_key)

    def embed(self, texts: list[str]) -> list[list[float]]:
        if settings.mock_ai:
            return [self._mock_embedding(text) for text in texts]
        response = self.client.embeddings.create(
            model=settings.openai_embedding_model,
            input=texts,
            dimensions=settings.embedding_dimensions,
        )
        return [item.embedding for item in response.data]

    def answer(self, question: str, context: str) -> str:
        if settings.mock_ai:
            return "[mock answer] The retrieved context was supplied successfully. Set MOCK_AI=false to use OpenAI."
        response = self.client.responses.create(
            model=settings.openai_chat_model,
            instructions=(
                "You answer questions using only the supplied KNOWLEDGE BASE CONTEXT. "
                "If the context does not support the answer, say that the knowledge base does not contain enough information. "
                "Do not invent facts. Cite sources inline using labels like [Source 1]."
            ),
            input=f"QUESTION:\n{question}\n\nKNOWLEDGE BASE CONTEXT:\n{context}",
        )
        return response.output_text.strip()

    @staticmethod
    def _mock_embedding(text: str) -> list[float]:
        # Deterministic development-only vector. It is not a semantic embedding.
        seed = int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:16], 16)
        rng = random.Random(seed)
        vector = [rng.uniform(-1.0, 1.0) for _ in range(settings.embedding_dimensions)]
        norm = math.sqrt(sum(x * x for x in vector)) or 1.0
        return [x / norm for x in vector]


ai_service = AIService()
