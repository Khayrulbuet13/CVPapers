"""Abstract base parser for conference HTML files."""

from abc import ABC, abstractmethod
from typing import List
from ..paper.paper import Paper


class BaseParser(ABC):
    """Abstract base class for parsing conference HTML files."""
    
    @abstractmethod
    def parse(self, html_file_path: str) -> List[Paper]:
        """Parse HTML file and extract paper information.
        
        Args:
            html_file_path: Path to the HTML file
            
        Returns:
            List of Paper objects
        """
        pass

