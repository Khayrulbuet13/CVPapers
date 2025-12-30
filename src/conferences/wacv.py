"""WACV conference configuration."""

from .base_conference import BaseConference
from ..parsers.cvf_parser import CVFParser
from ..parsers.base_parser import BaseParser


class WACV(BaseConference):
    """WACV conference configuration."""
    
    @property
    def name(self) -> str:
        """Conference name."""
        return "WACV"
    
    def get_parser(self) -> BaseParser:
        """Get the CVF parser for WACV."""
        if self._parser is None:
            self._parser = CVFParser()
        return self._parser

