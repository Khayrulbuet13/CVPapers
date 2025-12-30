"""Helper utility functions."""

from typing import Callable, Optional


def progress_callback(current: int, total: int, callback: Optional[Callable[[int, int], None]] = None):
    """Print progress updates.
    
    Args:
        current: Current progress count
        total: Total count
        callback: Optional custom callback function
    """
    if callback:
        callback(current, total)
    else:
        percentage = (current / total) * 100
        print(f"Progress: {current}/{total} ({percentage:.1f}%) - Fetching abstracts...", end='\r')
        if current == total:
            print()  # New line when complete

