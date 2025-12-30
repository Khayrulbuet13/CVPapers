"""PDF extractor for extracting abstracts from PDF files."""

import re
import time
import requests
from typing import Optional
try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False

from .abstract_extractor import AbstractExtractor
from ..paper.paper import Paper


class PDFExtractor(AbstractExtractor):
    """Extractor for extracting abstracts from PDF files."""
    
    def __init__(self, max_pages: int = 3, delay: float = 0.5):
        """Initialize PDF extractor.
        
        Args:
            max_pages: Maximum number of pages to extract (abstracts are usually on first 1-2 pages)
            delay: Delay in seconds before request (for rate limiting)
        """
        self.max_pages = max_pages
        self.delay = delay
    
    def extract_abstract_from_text(self, text: str) -> Optional[str]:
        """Extract abstract section from PDF text.
        
        Args:
            text: Full text extracted from PDF
            
        Returns:
            Abstract text or None if not found
        """
        if not text:
            return None
        
        # Common patterns for abstract section
        patterns = [
            r'(?i)\babstract\b\s*:?\s*\n?\s*(.+?)(?=\n\s*(?:1\.|introduction|keywords|index terms|i\.|1\s+introduction))',
            r'(?i)\babstract\b\s*:?\s*\n?\s*(.+?)(?=\n\s*\n\s*(?:1\.|introduction|keywords))',
            r'(?i)\babstract\b\s*:?\s*\n?\s*(.+?)(?=\n\s*[A-Z][a-z]+\s*:)',  # Next section heading
            r'(?i)\babstract\b\s*:?\s*\n?\s*(.+?)(?=\n\s*\n\s*\n)',  # Three newlines
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.DOTALL | re.MULTILINE)
            if match:
                abstract = match.group(1).strip()
                # Clean up the abstract
                abstract = re.sub(r'\s+', ' ', abstract)  # Normalize whitespace
                abstract = re.sub(r'\n+', ' ', abstract)  # Remove excessive newlines
                # Remove common artifacts
                abstract = re.sub(r'^\d+\s+', '', abstract)  # Remove leading numbers
                abstract = abstract.strip()
                
                # Validate abstract length (typically 100-2000 words)
                word_count = len(abstract.split())
                if 50 <= word_count <= 3000:
                    return abstract
        
        return None
    
    def extract_from_url(self, pdf_url: str) -> Optional[str]:
        """Extract abstract from PDF URL.
        
        Args:
            pdf_url: URL to the PDF file
            
        Returns:
            Abstract text or None if extraction fails
        """
        if not PYMUPDF_AVAILABLE:
            return None
        
        time.sleep(self.delay)  # Rate limiting
        
        try:
            # Download PDF
            response = requests.get(pdf_url, timeout=30, stream=True)
            response.raise_for_status()
            
            # Read PDF from memory
            pdf_bytes = response.content
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            
            # Extract text from first few pages (abstract is usually on page 1-2)
            text_parts = []
            for page_num in range(min(self.max_pages, len(doc))):
                page = doc[page_num]
                text = page.get_text()
                text_parts.append(text)
            
            doc.close()
            
            # Combine text from all pages
            full_text = '\n'.join(text_parts)
            
            # Extract abstract
            abstract = self.extract_abstract_from_text(full_text)
            
            return abstract
            
        except Exception as e:
            print(f"Error extracting abstract from PDF {pdf_url}: {e}")
            return None
    
    def extract_from_file(self, pdf_path: str) -> Optional[str]:
        """Extract abstract from local PDF file.
        
        Args:
            pdf_path: Path to local PDF file
            
        Returns:
            Abstract text or None if extraction fails
        """
        if not PYMUPDF_AVAILABLE:
            return None
        
        try:
            doc = fitz.open(pdf_path)
            
            # Extract text from first few pages
            text_parts = []
            for page_num in range(min(self.max_pages, len(doc))):
                page = doc[page_num]
                text = page.get_text()
                text_parts.append(text)
            
            doc.close()
            
            # Combine text from all pages
            full_text = '\n'.join(text_parts)
            
            # Extract abstract
            abstract = self.extract_abstract_from_text(full_text)
            
            return abstract
            
        except Exception as e:
            print(f"Error extracting abstract from PDF file {pdf_path}: {e}")
            return None
    
    def can_extract(self, paper: Paper) -> bool:
        """Check if this extractor can handle the paper."""
        return bool(paper.pdf_url and PYMUPDF_AVAILABLE)
    
    def extract(self, paper: Paper) -> Optional[str]:
        """Extract abstract for a paper.
        
        Args:
            paper: Paper object to extract abstract for
            
        Returns:
            Abstract text or None if extraction fails
        """
        if not paper.pdf_url:
            return None
        
        return self.extract_from_url(paper.pdf_url)

