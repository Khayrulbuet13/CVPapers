"""Conference configurations and factories."""

from .base_conference import BaseConference
from .cvpr import CVPR
from .iccv import ICCV
from .wacv import WACV

__all__ = ['BaseConference', 'CVPR', 'ICCV', 'WACV']

