from __future__ import annotations

import json
import os
from typing import Any

from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document
from config import Settings
from schemas.workflow import RegistryEndpoint

class APIKnowledgeBase:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.embeddings = OpenAIEmbeddings(openai_api_key=settings.openai_api_key)
        self.vector_db: FAISS | None = None
        self.index_path = "api_index"

    async def build_from_registry(self, registry: dict[str, list[RegistryEndpoint]]) -> None:
        """Build vector database from API registry."""
        documents = []
        for service, endpoints in registry.items():
            for endpoint in endpoints:
                content = (
                    f"Service: {service}\n"
                    f"Operation: {endpoint.operation_id}\n"
                    f"Method: {endpoint.method}\n"
                    f"Path: {endpoint.path}\n"
                    f"Summary: {endpoint.summary}\n"
                    f"Parameters: {', '.join(endpoint.parameters)}\n"
                    f"Tags: {', '.join(endpoint.tags)}"
                )
                metadata = endpoint.model_dump()
                documents.append(Document(page_content=content, metadata=metadata))
        
        if documents:
            self.vector_db = FAISS.from_documents(documents, self.embeddings)
            # self.vector_db.save_local(self.index_path)

    async def query(self, prompt: str, k: int = 5) -> list[RegistryEndpoint]:
        """Search for relevant APIs based on prompt."""
        if not self.vector_db:
            return []
        
        results = self.vector_db.similarity_search(prompt, k=k)
        return [RegistryEndpoint.model_validate(doc.metadata) for doc in results]
