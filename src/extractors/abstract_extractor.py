"""Abstract base class for extractors."""

from abc import ABC, abstractmethod
from typing import Optional
from ..paper.paper import Paper


class AbstractExtractor(ABC):
    """Abstract base class for extracting paper abstracts."""
    
    @abstractmethod
    def extract(self, paper: Paper) -> Optional[str]:
        """Extract abstract for a paper.
        
        Args:
            paper: Paper object to extract abstract for
            
        Returns:
            Abstract text or None if extraction fails
        """
        pass
    
    @abstractmethod
    def can_extract(self, paper: Paper) -> bool:
        """Check if this extractor can handle the given paper.
        
        Args:
            paper: Paper object to check
            
        Returns:
            True if this extractor can handle the paper
        """
        pass

