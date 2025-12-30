"""Paper data model."""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Paper:
    """Represents a research paper with metadata and abstract."""
    
    title: str
    authors: List[str] = field(default_factory=list)
    abstract: Optional[str] = None
    arxiv_id: Optional[str] = None
    arxiv_url: Optional[str] = None
    pdf_url: Optional[str] = None
    cvf_url: Optional[str] = None
    conference: Optional[str] = None
    year: Optional[int] = None
    fetched_via: Optional[str] = None
    
    def __post_init__(self):
        """Validate and normalize data after initialization."""
        if self.title:
            self.title = self.title.strip()
        
        # Normalize authors list
        self.authors = [a.strip() for a in self.authors if a and a.strip()]
        
        # Ensure arxiv_url is set if arxiv_id is available
        if self.arxiv_id and not self.arxiv_url:
            self.arxiv_url = f"http://arxiv.org/abs/{self.arxiv_id}"
        
        # Extract arxiv_id from arxiv_url if not set
        if self.arxiv_url and not self.arxiv_id:
            import re
            match = re.search(r'arxiv\.org/abs/([\d.]+)', self.arxiv_url)
            if match:
                self.arxiv_id = match.group(1)

