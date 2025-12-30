"""CVF HTML parser for CVPR, ICCV, and WACV conferences."""

import re
from typing import List
from bs4 import BeautifulSoup
from .base_parser import BaseParser
from ..paper.paper import Paper


class CVFParser(BaseParser):
    """Parser for CVF (CVPR/ICCV/WACV) HTML structure."""
    
    BASE_URL = "https://openaccess.thecvf.com"
    
    def extract_arxiv_id(self, arxiv_url: str) -> str | None:
        """Extract arXiv ID from URL.
        
        Args:
            arxiv_url: URL like 'http://arxiv.org/abs/2503.21761'
            
        Returns:
            arXiv ID like '2503.21761' or None if invalid
        """
        match = re.search(r'arxiv\.org/abs/([\d.]+)', arxiv_url)
        return match.group(1) if match else None
    
    def parse(self, html_file_path: str) -> List[Paper]:
        """Parse HTML file and extract paper information.
        
        Args:
            html_file_path: Path to the CVF HTML file
            
        Returns:
            List of Paper objects
        """
        with open(html_file_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        soup = BeautifulSoup(html_content, 'html.parser')
        papers = []
        
        # Find all paper title elements
        ptitle_elements = soup.find_all('dt', class_='ptitle')
        
        for ptitle in ptitle_elements:
            # Extract title and CVF URL
            title_link = ptitle.find('a')
            if not title_link:
                continue
                
            title = title_link.get_text(strip=True)
            cvf_url = title_link.get('href', '')
            # Convert relative CVF URLs to absolute
            if cvf_url.startswith('/'):
                cvf_url = self.BASE_URL + cvf_url
            
            # Find the following dd elements for authors and links
            current = ptitle.find_next_sibling()
            authors = []
            arxiv_url = None
            arxiv_id = None
            pdf_url = None
            
            # Process following dd elements
            while current and current.name == 'dd':
                # Extract authors from form inputs
                author_inputs = current.find_all('input', {'name': 'query_author'})
                for author_input in author_inputs:
                    author_name = author_input.get('value', '').strip()
                    if author_name:
                        authors.append(author_name)
                
                # Look for arXiv link
                arxiv_links = current.find_all('a', href=re.compile(r'arxiv\.org/abs/'))
                if arxiv_links:
                    arxiv_url = arxiv_links[0].get('href', '')
                    arxiv_id = self.extract_arxiv_id(arxiv_url)
                
                # Look for PDF link
                pdf_links = current.find_all('a', href=re.compile(r'\.pdf$'))
                for pdf_link in pdf_links:
                    link_text = pdf_link.get_text(strip=True).lower()
                    if link_text == 'pdf':
                        pdf_url = pdf_link.get('href', '')
                        # Convert relative PDF URLs to absolute
                        if pdf_url.startswith('/'):
                            pdf_url = self.BASE_URL + pdf_url
                        break
                
                # Move to next sibling
                current = current.find_next_sibling()
                
                # Stop if we hit the next paper (next dt.ptitle)
                if current and current.name == 'dt' and 'ptitle' in current.get('class', []):
                    break
            
            papers.append(Paper(
                title=title,
                authors=authors,
                arxiv_id=arxiv_id,
                arxiv_url=arxiv_url,
                pdf_url=pdf_url,
                cvf_url=cvf_url
            ))
        
        return papers

