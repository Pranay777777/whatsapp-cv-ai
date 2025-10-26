import os
import tempfile
from typing import Optional, Tuple
import PyPDF2
import docx2txt
import magic
from PIL import Image
import pytesseract
import io
import logging

logger = logging.getLogger(__name__)

class FileProcessor:
    @staticmethod
    def detect_file_type(file_content: bytes) -> str:
        """Detect file type using python-magic"""
        try:
            file_type = magic.from_buffer(file_content, mime=True)
            logger.info(f"Detected file type: {file_type}")
            return file_type
        except Exception as e:
            logger.error(f"File type detection failed: {e}")
            return "application/octet-stream"

    @staticmethod
    def extract_text_from_pdf(file_content: bytes) -> str:
        """Extract text from PDF file"""
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                tmp_file.write(file_content)
                tmp_file_path = tmp_file.name
            
            text = ""
            with open(tmp_file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        text += f"Page {page_num + 1}:\n{page_text}\n\n"
            
            os.unlink(tmp_file_path)
            logger.info(f"PDF extraction successful: {len(text)} characters extracted")
            return text.strip()
        except Exception as e:
            logger.error(f"PDF extraction failed: {str(e)}")
            raise Exception(f"PDF extraction failed: {str(e)}")

    @staticmethod
    def extract_text_from_docx(file_content: bytes) -> str:
        """Extract text from DOCX file"""
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as tmp_file:
                tmp_file.write(file_content)
                tmp_file_path = tmp_file.name
            
            text = docx2txt.process(tmp_file_path)
            os.unlink(tmp_file_path)
            logger.info(f"DOCX extraction successful: {len(text)} characters extracted")
            return text.strip()
        except Exception as e:
            logger.error(f"DOCX extraction failed: {str(e)}")
            raise Exception(f"DOCX extraction failed: {str(e)}")

    @staticmethod
    def extract_text_from_image(file_content: bytes) -> str:
        """Extract text from image using OCR"""
        try:
            image = Image.open(io.BytesIO(file_content))
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Use pytesseract to extract text
            text = pytesseract.image_to_string(image)
            logger.info(f"OCR extraction successful: {len(text)} characters extracted")
            return text.strip()
        except Exception as e:
            logger.error(f"OCR extraction failed: {str(e)}")
            raise Exception(f"OCR extraction failed: {str(e)}")

    @staticmethod
    def extract_text_from_file(file_content: bytes, filename: str) -> Tuple[str, str]:
        """Main method to extract text from any supported file type"""
        try:
            file_type = FileProcessor.detect_file_type(file_content)
            logger.info(f"Processing file: {filename}, type: {file_type}")
            
            # Check if file type is supported before processing
            if not FileProcessor.is_supported_file_type(file_content):
                raise Exception(f"Unsupported file type: {file_type}")
            
            if file_type == 'application/pdf':
                text = FileProcessor.extract_text_from_pdf(file_content)
                return text, 'pdf'
            elif file_type in ['application/vnd.openxmlformats-officedocument.wordprocessingml.document', 
                              'application/msword']:
                text = FileProcessor.extract_text_from_docx(file_content)
                return text, 'docx'
            elif file_type.startswith('image/'):
                text = FileProcessor.extract_text_from_image(file_content)
                return text, 'image'
            elif file_type == 'text/plain':
                text = file_content.decode('utf-8')
                return text, 'text'
            else:
                logger.warning(f"Unsupported file type: {file_type} for file {filename}")
                raise Exception(f"Unsupported file type: {file_type}")
                
        except Exception as e:
            logger.error(f"File processing failed for {filename}: {str(e)}")
            raise

    @staticmethod
    def is_supported_file_type(file_content: bytes) -> bool:
        """Check if file type is supported for processing"""
        supported_types = [
            'application/pdf',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'application/msword',
            'text/plain',
            'image/jpeg',
            'image/png',
            'image/gif'
        ]
        
        try:
            file_type = FileProcessor.detect_file_type(file_content)
            return any(file_type.startswith(supported) for supported in supported_types)
        except Exception:
            return False

    @staticmethod
    def get_file_extension(file_type: str) -> str:
        """Get file extension from MIME type"""
        mapping = {
            'application/pdf': 'pdf',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document': 'docx',
            'application/msword': 'doc',
            'text/plain': 'txt',
            'image/jpeg': 'jpg',
            'image/png': 'png',
            'image/gif': 'gif'
        }
        return mapping.get(file_type, 'bin')