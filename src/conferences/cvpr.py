"""CVPR conference configuration."""

from .base_conference import BaseConference
from ..parsers.cvf_parser import CVFParser
from ..parsers.base_parser import BaseParser


class CVPR(BaseConference):
    """CVPR conference configuration."""
    
    @property
    def name(self) -> str:
        """Conference name."""
        return "CVPR"
    
    def get_parser(self) -> BaseParser:
        """Get the CVF parser for CVPR."""
        if self._parser is None:
            self._parser = CVFParser()
        return self._parser

