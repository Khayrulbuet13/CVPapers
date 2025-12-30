"""ICCV conference configuration."""

from .base_conference import BaseConference
from ..parsers.cvf_parser import CVFParser
from ..parsers.base_parser import BaseParser


class ICCV(BaseConference):
    """ICCV conference configuration."""
    
    @property
    def name(self) -> str:
        """Conference name."""
        return "ICCV"
    
    def get_parser(self) -> BaseParser:
        """Get the CVF parser for ICCV."""
        if self._parser is None:
            self._parser = CVFParser()
        return self._parser

