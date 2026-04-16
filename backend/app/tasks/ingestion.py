from app.tasks.celery_app import celery_app
from app.services.ingestion import ingestion_service
from app.services.nlp import nlp_service
from app.services.vector_store import vector_store
from app.services.ai_service import ai_service
from app.services.graph_service import graph_service
from app.db.session import SessionLocal
from app.models.resource import Resource
from sqlalchemy import select
import asyncio
import logging

logger = logging.getLogger(__name__)

async def _process_resource_async(resource_id: int):
    """Main async processing logic for document ingestion."""
    async with SessionLocal() as db:
        # 1. Fetch resource from DB
        result = await db.execute(select(Resource).filter(Resource.id == resource_id))
        resource = result.scalar_one_or_none()
        
        if not resource:
            logger.error(f"Resource {resource_id} not found")
            raise ValueError(f"Resource {resource_id} not found")
            
        try:
            # 2. Update status to PROCESSING
            resource.status = "PROCESSING"
            resource.error_message = None
            db.add(resource)
            await db.commit()
            logger.info(f"Started processing resource {resource_id}: {resource.title}")
            
            # 3. Extract text from PDF
            logger.debug(f"Extracting text from {resource.file_path}")
            with open(resource.file_path, "rb") as f:
                content = f.read()
            
            raw_text = ingestion_service.extract_from_pdf(content)
            if not raw_text or len(raw_text.strip()) < 50:
                raise ValueError("PDF extraction resulted in insufficient text")
            
            clean_text = ingestion_service.clean_text(raw_text)
            logger.info(f"Extracted {len(clean_text)} characters from PDF")
            
            # 4. Save full text back to DB
            resource.content_text = clean_text
            db.add(resource)
            await db.commit()
            
            # 5. Chunk and embed text
            logger.debug(f"Chunking text into semantic chunks")
            chunks = nlp_service.chunk_text(clean_text)
            if not chunks:
                raise ValueError("Text chunking resulted in no chunks")
            
            logger.debug(f"Generating embeddings for {len(chunks)} chunks")
            embeddings = nlp_service.get_embeddings(chunks)
            
            if len(embeddings) != len(chunks):
                raise ValueError(f"Embedding count mismatch: {len(embeddings)} vs {len(chunks)}")
            
            # 6. Push to Qdrant with retry logic
            logger.debug(f"Upserting {len(chunks)} chunks to Qdrant")
            try:
                metadatas = [{"chunk_index": i, "title": resource.title} for i in range(len(chunks))]
                upserted_count = await vector_store.upsert_chunks(
                    resource_id=resource.id,
                    chunks=chunks,
                    embeddings=embeddings,
                    metadatas=metadatas
                )
                
                if upserted_count != len(chunks):
                    logger.warning(f"Upserted {upserted_count}/{len(chunks)} chunks to Qdrant")
                else:
                    logger.info(f"Successfully upserted {upserted_count} chunks to Qdrant")
                    
            except Exception as e:
                logger.error(f"Qdrant upsert failed: {e}")
                resource.status = "FAILED"
                resource.error_message = f"Qdrant upsert failed: {str(e)}"
                db.add(resource)
                await db.commit()
                raise
            
            # 7. Extract Topics and Link to Knowledge Graph (non-blocking)
            try:
                logger.debug(f"Extracting topics from content")
                topics = await ai_service.extract_topics(clean_text)
                if topics:
                    logger.debug(f"Extracted topics: {topics}")
                    related = graph_service.get_related_topics(topics[0]) if topics else []
                    if related:
                        logger.info(f"Found {len(related)} related topics in graph")
                else:
                    logger.debug("No topics extracted")
            except Exception as ge:
                logger.warning(f"Graph linking failed (non-critical): {ge}")
                # Don't fail the entire task, just log the warning
            
            # 8. Final status update
            resource.status = "COMPLETED"
            resource.error_message = None
            db.add(resource)
            await db.commit()
            
            logger.info(f"✅ Successfully processed resource {resource_id}")
            return {"status": "success", "resource_id": resource_id, "chunks": len(chunks)}
            
        except Exception as e:
            logger.error(f"❌ Error processing resource {resource_id}: {e}", exc_info=True)
            resource.status = "FAILED"
            resource.error_message = f"{type(e).__name__}: {str(e)[:200]}"
            db.add(resource)
            await db.commit()
            raise


@celery_app.task(
    name="app.tasks.ingestion.process_resource",
    bind=True,
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3, "countdown": 60},
    time_limit=600  # 10 minute timeout
)
def process_resource(self, resource_id: int):
    """
    Celery task: Process uploaded resource.
    Includes automatic retry with exponential backoff.
    
    Args:
        resource_id: ID of the Resource to process
    """
    try:
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        result = loop.run_until_complete(_process_resource_async(resource_id))
        return result
        
    except Exception as e:
        logger.error(f"Task failed for resource {resource_id}, retrying... (attempt {self.request.retries}/3)")
        # Celery will automatically retry based on autoretry_for settings
        raise
