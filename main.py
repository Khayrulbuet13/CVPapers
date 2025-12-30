"""Main entry point for paper extraction and organization."""

import sys
import argparse
from pathlib import Path
from typing import List, Optional

from tqdm import tqdm

from src.paper.paper import Paper
from src.conferences.base_conference import BaseConference
from src.conferences.cvpr import CVPR
from src.conferences.iccv import ICCV
from src.conferences.wacv import WACV
from src.extractors.arxiv_extractor import ArxivExtractor
from src.extractors.pdf_extractor import PDFExtractor
from src.generators.markdown_generator import MarkdownGenerator


class PaperProcessor:
    """Main orchestrator for processing papers."""
    
    def __init__(self, conference: BaseConference):
        """Initialize paper processor.
        
        Args:
            conference: Conference configuration
        """
        self.conference = conference
        self.parser = conference.get_parser()
        self.arxiv_extractor = ArxivExtractor()
        self.pdf_extractor = PDFExtractor()
        self.generator = MarkdownGenerator()
    
    def extract_abstracts(self, papers: List[Paper]) -> List[Paper]:
        """Extract abstracts for all papers using chain of responsibility.
        
        Args:
            papers: List of Paper objects
            
        Returns:
            List of papers with abstracts added
        """
        # Use tqdm for professional progress bar
        with tqdm(total=len(papers), desc="Fetching abstracts", unit="paper", 
                  bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]') as pbar:
            for paper in papers:
                # Set conference and year
                paper.conference = self.conference.name
                paper.year = self.conference.year
                
                method = "arXiv"
                # Try arXiv extractor first
                if self.arxiv_extractor.can_extract(paper):
                    abstract = self.arxiv_extractor.extract(paper)
                    if abstract:
                        paper.abstract = abstract
                        paper.fetched_via = 'arxiv'
                        method = "arXiv ✓"
                
                # Fallback to PDF extractor if no abstract found
                if not paper.abstract and self.pdf_extractor.can_extract(paper):
                    method = "PDF"
                    abstract = self.pdf_extractor.extract(paper)
                    if abstract:
                        paper.abstract = abstract
                        paper.fetched_via = 'pdf'
                        method = "PDF ✓"
                
                # Mark as not found if still no abstract
                if not paper.abstract:
                    paper.fetched_via = 'not_found'
                    method = "Not found"
                
                # Update progress bar with method and truncated title
                title_short = paper.title[:40] + "..." if len(paper.title) > 40 else paper.title
                pbar.set_postfix_str(f"{method} | {title_short}")
                pbar.update(1)
        
        return papers
    
    def process(self, limit: Optional[int] = None) -> Path:
        """Process papers: parse, extract abstracts, and generate markdown.
        
        Args:
            limit: Optional limit on number of papers to process (for testing)
            
        Returns:
            Path to generated markdown file
        """
        # Step 1: Parse HTML
        print(f"Step 1: Parsing HTML file for {self.conference}...")
        html_path = self.conference.html_path
        
        if not html_path.exists():
            print(f"Error: HTML file not found at {html_path}")
            sys.exit(1)
        
        papers = self.parser.parse(str(html_path))
        print(f"Extracted {len(papers)} papers from HTML")
        
        if not papers:
            print("Error: No papers found in HTML file")
            sys.exit(1)
        
        # Limit papers if specified (for testing)
        if limit:
            papers = papers[:limit]
            print(f"Limiting to first {limit} papers for testing\n")
        else:
            print()
        
        # Count papers with and without arXiv links
        papers_with_arxiv = sum(1 for p in papers if p.arxiv_id)
        papers_without_arxiv = len(papers) - papers_with_arxiv
        papers_with_pdf = sum(1 for p in papers if p.pdf_url)
        print(f"Papers with arXiv links: {papers_with_arxiv}")
        print(f"Papers without arXiv links: {papers_without_arxiv}")
        print(f"Papers with PDF links: {papers_with_pdf}\n")
        
        # Step 2: Extract abstracts
        print("Step 2: Fetching abstracts...")
        print("  - Trying arXiv API first (with rate limiting: 3 seconds per request)")
        print("  - Falling back to PDF extraction for papers without arXiv abstracts")
        estimated_minutes = len(papers) * 3 / 60
        if estimated_minutes < 1:
            print(f"  - Estimated time: ~{int(estimated_minutes * 60)} seconds")
        else:
            print(f"  - Estimated time: ~{estimated_minutes:.1f} minutes")
        print()  # Empty line before progress bar
        
        papers_with_abstracts = self.extract_abstracts(papers)
        
        # Count success/failure by method
        papers_with_abstract = sum(1 for p in papers_with_abstracts if p.abstract)
        papers_without_abstract = len(papers_with_abstracts) - papers_with_abstract
        
        # Count by fetch method
        fetched_via_arxiv = sum(1 for p in papers_with_abstracts 
                                if p.fetched_via == 'arxiv')
        fetched_via_pdf = sum(1 for p in papers_with_abstracts 
                             if p.fetched_via == 'pdf')
        
        print(f"\nAbstracts fetched: {papers_with_abstract}/{len(papers_with_abstracts)}")
        print(f"  - From arXiv: {fetched_via_arxiv}")
        print(f"  - From PDF: {fetched_via_pdf}")
        print(f"  - Not found: {papers_without_abstract}\n")
        
        # Step 3: Generate markdown
        print("Step 3: Generating markdown file...")
        output_path = self.generator.generate(papers_with_abstracts, self.conference)
        
        print(f"\nDone! Output saved to {output_path}")
        return output_path


def get_conference(conference_name: str, year: int) -> BaseConference:
    """Factory function to get conference instance.
    
    Args:
        conference_name: Name of conference (CVPR, ICCV, WACV)
        year: Conference year
        
    Returns:
        Conference instance
        
    Raises:
        ValueError: If conference name is not recognized
    """
    conference_name = conference_name.upper()
    
    if conference_name == "CVPR":
        return CVPR(year)
    elif conference_name == "ICCV":
        return ICCV(year)
    elif conference_name == "WACV":
        return WACV(year)
    else:
        raise ValueError(f"Unknown conference: {conference_name}. Supported: CVPR, ICCV, WACV")


def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description='Organize conference papers into markdown format',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --conference CVPR --year 2025
  python main.py --conference ICCV --year 2025 --limit 10
  python main.py --conference WACV --year 2025
        """
    )
    parser.add_argument('--conference', type=str, required=True,
                       choices=['CVPR', 'ICCV', 'WACV'],
                       help='Conference name (CVPR, ICCV, or WACV)')
    parser.add_argument('--year', type=int, required=True,
                       help='Conference year (e.g., 2025)')
    parser.add_argument('--limit', type=int, default=None,
                       help='Limit number of papers to process (useful for testing)')
    
    args = parser.parse_args()
    
    try:
        conference = get_conference(args.conference, args.year)
        processor = PaperProcessor(conference)
        processor.process(limit=args.limit)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()

