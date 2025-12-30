"""arXiv API extractor for fetching abstracts."""

import time
import re
import requests
import xml.etree.ElementTree as ET
from typing import Optional
from difflib import SequenceMatcher
from .abstract_extractor import AbstractExtractor
from ..paper.paper import Paper


class ArxivExtractor(AbstractExtractor):
    """Extractor for fetching abstracts from arXiv API."""
    
    def __init__(self, delay: float = 3.0, similarity_threshold: float = 0.7):
        """Initialize arXiv extractor.
        
        Args:
            delay: Delay in seconds between requests (for rate limiting)
            similarity_threshold: Minimum title similarity for search results
        """
        self.delay = delay
        self.similarity_threshold = similarity_threshold
    
    def similarity(self, a: str, b: str) -> float:
        """Calculate similarity between two strings."""
        return SequenceMatcher(None, a.lower(), b.lower()).ratio()
    
    def extract_arxiv_id(self, arxiv_url: str) -> Optional[str]:
        """Extract arXiv ID from URL."""
        match = re.search(r'arxiv\.org/abs/([\d.]+)', arxiv_url)
        return match.group(1) if match else None
    
    def fetch_by_id(self, arxiv_id: str) -> Optional[dict]:
        """Fetch abstract from arXiv API using paper ID.
        
        Args:
            arxiv_id: arXiv ID like '2503.21761'
            
        Returns:
            Dictionary with 'abstract' and 'title' or None if not found
        """
        time.sleep(self.delay)  # Rate limiting
        
        url = f"http://export.arxiv.org/api/query?id_list={arxiv_id}"
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            root = ET.fromstring(response.content)
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            
            entry = root.find('atom:entry', ns)
            if entry is None:
                return None
            
            abstract_elem = entry.find('atom:summary', ns)
            title_elem = entry.find('atom:title', ns)
            
            if abstract_elem is not None:
                abstract = abstract_elem.text.strip() if abstract_elem.text else None
                title = title_elem.text.strip() if title_elem is not None and title_elem.text else None
                return {'abstract': abstract, 'title': title}
                
        except Exception as e:
            print(f"Error fetching abstract for {arxiv_id}: {e}")
            return None
        
        return None
    
    def search_by_title(self, paper_title: str) -> Optional[dict]:
        """Search arXiv API by paper title.
        
        Args:
            paper_title: Title of the paper
            
        Returns:
            Dictionary with 'abstract', 'title', and 'arxiv_id' of best match, or None
        """
        time.sleep(self.delay)  # Rate limiting
        
        # Clean title for search query
        search_title = paper_title[:200]  # Limit length
        search_title = search_title.replace('"', '\\"')
        
        url = f'http://export.arxiv.org/api/query?search_query=ti:"{search_title}"&max_results=10'
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            root = ET.fromstring(response.content)
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            
            entries = root.findall('atom:entry', ns)
            if not entries:
                return None
            
            # Find best match by title similarity
            best_match = None
            best_similarity = 0.0
            
            for entry in entries:
                title_elem = entry.find('atom:title', ns)
                if title_elem is None or not title_elem.text:
                    continue
                
                arxiv_title = title_elem.text.strip()
                sim = self.similarity(paper_title, arxiv_title)
                
                if sim > best_similarity:
                    best_similarity = sim
                    abstract_elem = entry.find('atom:summary', ns)
                    abstract = abstract_elem.text.strip() if abstract_elem is not None and abstract_elem.text else None
                    
                    # Extract arXiv ID from entry
                    arxiv_id = None
                    id_elem = entry.find('atom:id', ns)
                    if id_elem is not None and id_elem.text:
                        match = re.search(r'arxiv\.org/abs/([\d.]+)', id_elem.text)
                        if match:
                            arxiv_id = match.group(1)
                    
                    best_match = {
                        'abstract': abstract,
                        'title': arxiv_title,
                        'arxiv_id': arxiv_id,
                        'similarity': sim
                    }
            
            # Only return if similarity is above threshold
            if best_match and best_similarity >= self.similarity_threshold:
                return best_match
                
        except Exception as e:
            print(f"Error searching arXiv for '{paper_title}': {e}")
            return None
        
        return None
    
    def can_extract(self, paper: Paper) -> bool:
        """Check if this extractor can handle the paper."""
        return bool(paper.arxiv_id or paper.title)
    
    def extract(self, paper: Paper) -> Optional[str]:
        """Extract abstract for a paper.
        
        Args:
            paper: Paper object to extract abstract for
            
        Returns:
            Abstract text or None if extraction fails
        """
        abstract_data = None
        
        # Try direct arXiv ID first
        if paper.arxiv_id:
            abstract_data = self.fetch_by_id(paper.arxiv_id)
            if abstract_data:
                # Update paper with found arxiv_id if not set
                if not paper.arxiv_id:
                    paper.arxiv_id = abstract_data.get('arxiv_id')
                    if paper.arxiv_id:
                        paper.arxiv_url = f"http://arxiv.org/abs/{paper.arxiv_id}"
                return abstract_data.get('abstract')
        
        # If direct fetch failed or no arxiv_id, try search
        if paper.title:
            abstract_data = self.search_by_title(paper.title)
            if abstract_data:
                # Update paper with found arxiv_id
                if abstract_data.get('arxiv_id'):
                    paper.arxiv_id = abstract_data['arxiv_id']
                    paper.arxiv_url = f"http://arxiv.org/abs/{abstract_data['arxiv_id']}"
                return abstract_data.get('abstract')
        
        return None

