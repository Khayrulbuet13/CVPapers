"""Abstract base class for conference configurations."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional
from ..parsers.base_parser import BaseParser


class BaseConference(ABC):
    """Abstract base class for conference configurations."""
    
    def __init__(self, year: int, conferences_dir: str = "Conferences"):
        """Initialize conference.
        
        Args:
            year: Conference year (e.g., 2025)
            conferences_dir: Directory containing conference HTML files
        """
        self.year = year
        self.conferences_dir = Path(conferences_dir)
        self._parser: Optional[BaseParser] = None
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Conference name (e.g., 'CVPR', 'ICCV', 'WACV')."""
        pass
    
    @property
    def html_filename(self) -> str:
        """HTML filename pattern."""
        # Format: CVPR20.html, ICCV21.html, etc.
        year_short = str(self.year)[-2:]
        return f"{self.name}{year_short}.html"
    
    @property
    def html_path(self) -> Path:
        """Path to the HTML file."""
        # Files are directly in Conferences folder (e.g., Conferences/CVPR20.html)
        return self.conferences_dir / self.html_filename
    
    @property
    def output_filename(self) -> str:
        """Output markdown filename."""
        # Use 2-digit year for filename (e.g., CVPR25.md, ICCV25.md)
        year_short = str(self.year)[-2:]
        return f"{self.name}{year_short}.md"
    
    @property
    def output_path(self) -> Path:
        """Path to output markdown file."""
        return Path("output") / self.output_filename
    
    @abstractmethod
    def get_parser(self) -> BaseParser:
        """Get the parser for this conference.
        
        Returns:
            Parser instance
        """
        pass
    
    def __str__(self) -> str:
        """String representation."""
        return f"{self.name} {self.year}"
    
    def __repr__(self) -> str:
        """String representation."""
        return f"{self.__class__.__name__}(year={self.year})"

