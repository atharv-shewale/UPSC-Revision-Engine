from app.services.vector_store import vector_store
from app.services.nlp import nlp_service
from app.services.ai_service import ai_service
from app.services.graph_service import graph_service
import logging

logger = logging.getLogger(__name__)

class RAGService:
    async def get_response(self, query: str, resource_id: int = None, previous_context: str = ""):
        """
        Orchestrate the Graph-Augmented RAG flow with conversation context.
        
        Args:
            query: User's question/query
            resource_id: Optional specific resource to focus on
            previous_context: Recent conversation history for context
            
        Returns:
            Dict with answer, sources, related_topics, and confidence score
        """
        try:
            # 1. Embed query
            logger.debug(f"Embedding query: {query[:100]}...")
            query_vector = nlp_service.get_embeddings([query])[0]
            
            # 2. Retrieve context from Vector DB
            logger.debug(f"Searching vector store")
            filters = {"resource_id": resource_id} if resource_id else None
            search_results = await vector_store.search(
                query_vector=query_vector,
                limit=5,
                filters=filters
            )
            
            # Combine retrieved chunks
            context_list = [hit.payload.get("text", "") for hit in search_results]
            retrieved_context = "\n---\n".join(context_list)
            
            # 3. Retrieve Graph Insights
            logger.debug(f"Extracting topics from query")
            graph_insights = []
            try:
                keywords = await ai_service.extract_topics(query)
                for kw in keywords[:3]:  # Limit to top 3 keywords
                    related = graph_service.get_related_topics(kw)
                    graph_insights.extend(related)
            except Exception as e:
                logger.warning(f"Graph lookup failed: {e}")
            
            graph_context = ""
            if graph_insights:
                graph_context = "\nRelated Syllabus Topics from Knowledge Graph:\n"
                for item in graph_insights[:5]:
                    topic_name = item.get('name', item) if isinstance(item, dict) else item
                    graph_context += f"- {topic_name}\n"
            
            # Combine all context sources
            final_context = ""
            if previous_context:
                final_context += previous_context + "\n\n"
            
            if retrieved_context:
                final_context += f"Retrieved Context from Materials:\n{retrieved_context}\n"
            
            if graph_context:
                final_context += graph_context
            
            if not final_context.strip():
                final_context = "No specific context found in uploaded materials or knowledge base."
            
            # 4. Generate response
            logger.debug(f"Generating response with LLM")
            response_data = await ai_service.generate_revision_note(
                query=query,
                context=final_context
            )
            
            # Extract sources
            sources = [hit.payload.get("resource_id") for hit in search_results if hit.payload.get("resource_id")]
            
            # Extract related topics from graph insights
            related_topics = []
            if isinstance(graph_insights, list):
                for item in graph_insights[:5]:
                    if isinstance(item, dict):
                        related_topics.append(item.get('name', str(item)))
                    else:
                        related_topics.append(str(item))
            
            logger.info(f"✅ Generated response with {len(sources)} sources and {len(related_topics)} related topics")
            
            return {
                "answer": response_data.get("answer") if isinstance(response_data, dict) else response_data,
                "sources": list(set(sources)),  # Deduplicate sources
                "related_topics": list(set(related_topics)),  # Deduplicate topics
                "confidence": 0.8  # Placeholder, could be enhanced
            }
            
        except Exception as e:
            logger.error(f"Error in RAG flow: {e}", exc_info=True)
            raise

rag_service = RAGService()
