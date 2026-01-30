import requests
from bs4 import BeautifulSoup
from selectolax.parser import HTMLParser
from urllib.parse import urljoin, urlparse
import re
from typing import List, Dict, Tuple

class WebsiteCrawler:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def crawl_and_extract(self, url: str) -> List[Dict]:
        """Crawl website and extract clean content with metadata"""
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            # Parse with selectolax for speed
            parser = HTMLParser(response.text)
            title = self._extract_title(parser)
            
            # Extract main content, remove noise
            content_chunks = self._extract_clean_content(parser, url, title)
            
            return content_chunks
            
        except Exception as e:
            print(f"Error crawling {url}: {str(e)}")
            return []
    
    def _extract_title(self, parser: HTMLParser) -> str:
        """Extract page title"""
        title_tag = parser.css_first("title")
        if title_tag:
            return title_tag.text().strip()
        return "Untitled"
    
    def _extract_clean_content(self, parser: HTMLParser, source_url: str, title: str) -> List[Dict]:
        """Extract meaningful content, remove navigation, ads, footers"""
        
        # Remove common noise elements
        noise_selectors = [
            "nav", "header", "footer", "aside", 
            "[class*='nav']", "[class*='menu']", "[class*='footer']",
            "[id*='nav']", "[id*='menu']", "[id*='footer']",
            ".advertisement", ".ad", "[class*='ad']",
            "script", "style", "noscript"
        ]
        
        for selector in noise_selectors:
            for element in parser.css(selector):
                element.decompose()
        
        # Extract main content areas
        main_selectors = [
            "main", "article", ".content", "#content",
            ".post", ".entry-content", ".article-body"
        ]
        
        content_elements = []
        for selector in main_selectors:
            content_elements.extend(parser.css(selector))
        
        if not content_elements:
            content_elements = [parser.body()]  # Fallback to body
        
        chunks = []
        for element in content_elements:
            text = self._clean_text(element.text())
            if len(text.strip()) > 50:  # Minimum content length
                chunks.extend(self._chunk_text(text, source_url, title))
        
        # Remove duplicates
        unique_chunks = self._remove_duplicates(chunks)
        return unique_chunks
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        text = re.sub(r'\s+', ' ', text)  # Normalize whitespace
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)]', '', text)  # Remove special chars
        return text.strip()
    
    def _chunk_text(self, text: str, source_url: str, title: str, max_length=800) -> List[Dict]:
        """Split text into semantic chunks"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), max_length//4):  # Overlap ~25%
            chunk_text = ' '.join(words[i:i+max_length//4])
            if len(chunk_text) > 50:
                chunks.append({
                    'content': chunk_text,
                    'source_url': source_url,
                    'page_title': title,
                    'chunk_id': f"{source_url}#{i}"
                })
        return chunks
    
    def _remove_duplicates(self, chunks: List[Dict], threshold=0.8) -> List[Dict]:
        """Remove near-duplicate chunks"""
        unique_chunks = []
        seen_texts = set()
        
        for chunk in chunks:
            text_hash = hash(chunk['content'][:100])  # Simple dedup
            if text_hash not in seen_texts:
                unique_chunks.append(chunk)
                seen_texts.add(text_hash)
        
        return unique_chunks
