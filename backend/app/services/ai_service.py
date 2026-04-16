from langchain_community.chat_models import ChatOllama
from langchain.prompts import ChatPromptTemplate
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class AIService:
    def __init__(self):
        self.llm = ChatOllama(
            base_url=settings.OLLAMA_BASE_URL,
            model=settings.LLM_MODEL,
            temperature=0.3
        )
        
        self.revision_prompt = ChatPromptTemplate.from_messages([
            ("system", (
                "You are the UPSC Revision Engine, a specialized AI assistant for the Civil Services Examination in India. "
                "Your goal is to help students revise complex topics efficiently. "
                "Use the provided context (from PDFs and the Knowledge Graph) to answer queries. "
                "Be structured: use bullet points, bold key terms, and summarize at the end. "
                "If the context doesn't contain the answer, use your internal knowledge but clearly state that it's additional info."
            )),
            ("human", "Context: {context}\n\nQuery: {query}")
        ])

    async def generate_revision_note(self, query: str, context: str):
        """Generate a response using the LLM with provided context."""
        try:
            chain = self.revision_prompt | self.llm
            response = await chain.ainvoke({"query": query, "context": context})
            return response.content
        except Exception as e:
            logger.error(f"Error in LLM generation: {e}")
            return f"Error generating response: {str(e)}"

    async def extract_topics(self, text: str):
        """Extract a list of relevant UPSC syllabus topics from the text."""
        try:
            # We only send a sample of the text to save tokens
            sample_text = text[:4000]
            extraction_prompt = ChatPromptTemplate.from_messages([
                ("system", "Extract a comma-separated list of UPSC syllabus topics discussed in the following text. Only return the topics, no explanation. Example: Polity, Fundamental Rights, Economics"),
                ("human", "{text}")
            ])
            chain = extraction_prompt | self.llm
            response = await chain.ainvoke({"text": sample_text})
            # Split and clean the results
            topics = [t.strip().title() for t in response.content.split(",") if t.strip()]
            return topics
        except Exception as e:
            logger.error(f"Error extracting topics: {e}")
            return []

ai_service = AIService()
