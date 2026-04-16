from sentence_transformers import SentenceTransformer
from nltk.tokenize import sent_tokenize
from app.core.config import settings
import logging
import re

logger = logging.getLogger(__name__)

class NLPService:
    def __init__(self):
        self.model_name = settings.EMBEDDING_MODEL
        try:
            # This might take a while on first run as it downloads the model
            self.model = SentenceTransformer(self.model_name)
        except Exception as e:
            logger.error(f"Failed to load embedding model {self.model_name}: {e}")
            self.model = None

    def get_embeddings(self, texts: list):
        """Generate embeddings for a list of strings."""
        if not self.model:
            raise Exception("Model not loaded")
        return self.model.encode(texts, batch_size=32, show_progress_bar=False).tolist()

    def chunk_text(self, text: str, chunk_size: int = 500, overlap_chars: int = 200):
        """
        Split text into semantically coherent chunks.
        Uses sentence-level boundaries to preserve meaning.
        
        Args:
            text: Text to chunk
            chunk_size: Target words per chunk (approximate)
            overlap_chars: Character overlap between chunks
            
        Returns:
            List of text chunks with context preservation
        """
        # Clean text first
        text = self._clean_text(text)
        
        if not text or len(text.split()) < 10:
            return [text] if text else []
        
        try:
            # Split into sentences to preserve semantic boundaries
            sentences = sent_tokenize(text)
        except Exception as e:
            logger.warning(f"sent_tokenize failed: {e}, falling back to manual split")
            sentences = text.split('. ')
            sentences = [s + '.' if not s.endswith('.') else s for s in sentences if s.strip()]
        
        chunks = []
        current_chunk = []
        current_word_count = 0
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            sentence_words = len(sentence.split())
            
            # If adding this sentence would exceed chunk_size, save current chunk
            if current_word_count + sentence_words > chunk_size and current_chunk:
                chunk_text = " ".join(current_chunk)
                chunks.append(chunk_text)
                
                # Add overlap: last 2-3 sentences for context
                overlap_sentences = current_chunk[-2:] if len(current_chunk) >= 2 else current_chunk
                current_chunk = overlap_sentences + [sentence]
                current_word_count = sum(len(s.split()) for s in current_chunk)
            else:
                current_chunk.append(sentence)
                current_word_count += sentence_words
        
        # Don't forget the last chunk
        if current_chunk:
            chunks.append(" ".join(current_chunk))
        
        # Post-process: merge very small chunks with neighbors
        merged_chunks = []
        for i, chunk in enumerate(chunks):
            if len(chunk.split()) < 50 and i > 0:  # Very small chunk
                # Merge with previous
                merged_chunks[-1] = merged_chunks[-1] + " " + chunk
            else:
                merged_chunks.append(chunk)
        
        logger.info(f"Text chunked into {len(merged_chunks)} chunks (target size: {chunk_size} words)")
        return merged_chunks
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)
        # Remove weird Unicode characters but keep common punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\-\(\)\:\;]', '', text)
        # Remove lines that are just numbers or special chars
        lines = text.split('\n')
        lines = [line.strip() for line in lines if line.strip() and not re.match(r'^[\d\W]+$', line.strip())]
        return '\n'.join(lines).strip()

nlp_service = NLPService()
