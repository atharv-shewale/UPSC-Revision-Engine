from qdrant_client import QdrantClient
from qdrant_client.http import models
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class VectorStoreService:
    def __init__(self):
        self.client = QdrantClient(
            host=settings.QDRANT_HOST,
            port=settings.QDRANT_PORT,
            api_key=settings.QDRANT_API_KEY if settings.QDRANT_API_KEY else None,
            https=False,
            prefer_grpc=False
        )
        self.collection_name = "upsc_materials"
        self._ensure_collection()

    def _ensure_collection(self):
        try:
            collections = self.client.get_collections().collections
            exists = any(c.name == self.collection_name for c in collections)
            
            if not exists:
                logger.info(f"Creating collection: {self.collection_name}")
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=models.VectorParams(
                        size=settings.EMBEDDING_DIMENSION,
                        distance=models.Distance.COSINE
                    )
                )
        except Exception as e:
            logger.error(f"Error ensuring collection exists: {e}")

    async def upsert_chunks(self, resource_id: int, chunks: list, embeddings: list, metadatas: list):
        """
        Upsert a list of text chunks with their embeddings into Qdrant.
        """
        points = []
        for i, (embedding, metadata, chunk) in enumerate(zip(embeddings, metadatas, chunks)):
            point_id = f"{resource_id}_{i}"
            # Ensure metadata includes resource_id and text
            metadata["resource_id"] = resource_id
            metadata["text"] = chunk
            
            points.append(
                models.PointStruct(
                    id=point_id,
                    vector=embedding,
                    payload=metadata
                )
            )
            
        self.client.upsert(
            collection_name=self.collection_name,
            points=points
        )
        return len(points)

    async def search(self, query_vector: list, limit: int = 5, filters: dict = None):
        """
        Search for similar vectors in Qdrant.
        """
        query_filter = None
        if filters:
            # Simple filter implementation (can be expanded)
            must_filters = [
                models.FieldCondition(key=k, match=models.MatchValue(value=v))
                for k, v in filters.items()
            ]
            query_filter = models.Filter(must=must_filters)

        return self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=limit,
            query_filter=query_filter
        )

vector_store = VectorStoreService()
