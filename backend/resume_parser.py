import pdfplumber
import logging
from io import BytesIO
from typing import Union, BinaryIO

# Set up logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ResumeParser:
    """Class to parse and extract text from resume files (PDF)."""

    @staticmethod
    def extract_text_from_pdf(pdf_file: Union[str, bytes, BinaryIO]) -> str:
        """
        Extracts all visible text from a PDF file using pdfplumber.
        
        Args:
            pdf_file: File path, raw bytes, or file-like object (e.g. BytesIO).
            
        Returns:
            extracted_text: Concatentated text content of the PDF.
            
        Raises:
            ValueError: If file is empty, encrypted, or text extraction yields nothing.
            Exception: For generic file read failures.
        """
        extracted_text = []
        
        try:
            # Wrap raw bytes in BytesIO
            if isinstance(pdf_file, bytes):
                pdf_input = BytesIO(pdf_file)
            else:
                pdf_input = pdf_file

            # Open PDF using pdfplumber
            with pdfplumber.open(pdf_input) as pdf:
                if not pdf.pages:
                    raise ValueError("The provided PDF file has no pages.")
                
                # Check for encryption
                if pdf.doc.is_encrypted:
                    raise ValueError("The PDF file is password protected/encrypted.")
                
                for idx, page in enumerate(pdf.pages):
                    page_text = page.extract_text()
                    if page_text:
                        extracted_text.append(page_text.strip())
                    else:
                        logger.warning(f"No text extracted from page {idx + 1}. Page may be scanned or empty.")
                        
            full_text = "\n\n".join(extracted_text).strip()
            
            if not full_text:
                raise ValueError(
                    "No text could be extracted from the PDF. "
                    "The document might contain scanned images instead of text. "
                    "Please upload a text-searchable PDF."
                )
                
            return full_text
            
        except ValueError as ve:
            logger.error(f"Validation error in PDF parsing: {str(ve)}")
            raise ve
        except Exception as e:
            logger.error(f"Failed to extract text from PDF: {str(e)}")
            raise Exception(f"Failed to parse PDF document. Details: {str(e)}")
