from pdfminer.high_level import extract_text
import io
import logging

logger = logging.getLogger(__name__)

class IngestionService:
    @staticmethod
    def extract_from_pdf(file_content: bytes) -> str:
        """Extract text content from a PDF byte stream."""
        try:
            with io.BytesIO(file_content) as fh:
                text = extract_text(fh)
            return text
        except Exception as e:
            logger.error(f"Error extracting PDF: {e}")
            raise Exception(f"Could not parse PDF: {str(e)}")

    @staticmethod
    def clean_text(text: str) -> str:
        """Basic text cleaning."""
        # Replace multiple spaces/newlines
        import re
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

ingestion_service = IngestionService()
