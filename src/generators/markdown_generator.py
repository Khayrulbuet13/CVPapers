"""Markdown generator for paper output."""

from pathlib import Path
from typing import List
from ..paper.paper import Paper
from ..conferences.base_conference import BaseConference


class MarkdownGenerator:
    """Generator for creating markdown files from paper data."""
    
    def __init__(self, output_dir: str = "output"):
        """Initialize markdown generator.
        
        Args:
            output_dir: Directory to save markdown files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def format_authors(self, authors: List[str]) -> str:
        """Format authors list as comma-separated string.
        
        Args:
            authors: List of author names
            
        Returns:
            Comma-separated string of authors
        """
        return ', '.join(authors) if authors else 'N/A'
    
    def escape_markdown(self, text: str) -> str:
        """Escape special markdown characters in text.
        
        Args:
            text: Text to escape
            
        Returns:
            Escaped text
        """
        if not text:
            return ''
        # Escape special characters that might break markdown
        text = text.replace('\\', '\\\\')
        return text
    
    def generate(self, papers: List[Paper], conference: BaseConference) -> Path:
        """Generate markdown file from paper data.
        
        Args:
            papers: List of Paper objects
            conference: Conference configuration
            
        Returns:
            Path to generated markdown file
        """
        # Sort papers alphabetically by title (case-insensitive)
        sorted_papers = sorted(papers, key=lambda x: x.title.lower())
        
        output_path = self.output_dir / conference.output_filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            # Write header
            f.write(f'# {conference.name} {conference.year} Papers\n\n')
            f.write(f'Total papers: {len(sorted_papers)}\n\n')
            f.write('---\n\n')
            
            # Write each paper
            for paper in sorted_papers:
                title = self.escape_markdown(paper.title)
                authors = self.format_authors(paper.authors)
                abstract = paper.abstract or ''
                
                # Write paper title as header
                f.write(f'## {title}\n\n')
                
                # Write authors
                f.write(f'**Authors:** {authors}\n\n')
                
                # Write abstract
                if abstract:
                    # Clean up abstract (remove extra whitespace)
                    abstract = ' '.join(abstract.split())
                    f.write(f'**Abstract:**\n\n{abstract}\n\n')
                else:
                    f.write('**Abstract:** *Not available*\n\n')
                
                # Write arXiv link if available, otherwise show PDF link
                if paper.arxiv_url:
                    f.write(f'**arXiv:** [{paper.arxiv_url}]({paper.arxiv_url})\n\n')
                elif paper.pdf_url:
                    f.write(f'**PDF:** [view pdf]({paper.pdf_url})\n\n')
                else:
                    f.write('**arXiv:** *Not available*\n\n')
                
                # Add separator
                f.write('---\n\n')
        
        return output_path

