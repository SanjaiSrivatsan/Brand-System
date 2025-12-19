"""
Generic Scrapy spider for news websites.
Implements polite crawling with rate limiting.

Usage:
    scrapy runspider news_spider.py -a start_urls="url1,url2" -a keywords="keyword1,keyword2"
"""

import scrapy
from scrapy.crawler import CrawlerProcess
from datetime import datetime
from typing import List
import logging

logger = logging.getLogger(__name__)


class NewsSpider(scrapy.Spider):
    """Generic spider for scraping news articles."""
    
    name = 'news_spider'
    
    # Polite crawling settings
    custom_settings = {
        'DOWNLOAD_DELAY': 2,  # 2 seconds between requests
        'RANDOMIZE_DOWNLOAD_DELAY': True,
        'CONCURRENT_REQUESTS': 1,
        'ROBOTSTXT_OBEY': True,
        'USER_AGENT': 'BrandIntelligenceBot/1.0 (+http://example.com/bot)',
        'AUTOTHROTTLE_ENABLED': True,
        'AUTOTHROTTLE_START_DELAY': 2,
        'AUTOTHROTTLE_MAX_DELAY': 10,
    }
    
    def __init__(self, start_urls: str = '', keywords: str = '', *args, **kwargs):
        """
        Initialize spider.
        
        Args:
            start_urls: Comma-separated list of URLs to scrape
            keywords: Comma-separated list of keywords to match
        """
        super(NewsSpider, self).__init__(*args, **kwargs)
        
        self.start_urls = [url.strip() for url in start_urls.split(',') if url.strip()]
        self.keywords = [kw.strip().lower() for kw in keywords.split(',') if kw.strip()]
        
        if not self.start_urls:
            logger.warning("No start URLs provided")
        
        if not self.keywords:
            logger.warning("No keywords provided - will scrape all articles")
    
    def parse(self, response):
        """Parse article listing page."""
        # Extract article links (common CSS selectors)
        article_selectors = [
            'article a::attr(href)',
            '.article-link::attr(href)',
            '.post-title a::attr(href)',
            'h2 a::attr(href)',
            '.entry-title a::attr(href)',
        ]
        
        article_urls = set()
        for selector in article_selectors:
            urls = response.css(selector).getall()
            article_urls.update(urls)
        
        # Follow article links
        for url in article_urls:
            yield response.follow(url, self.parse_article)
    
    def parse_article(self, response):
        """Parse individual article page."""
        # Extract article content (common patterns)
        title = self._extract_title(response)
        content = self._extract_content(response)
        author = self._extract_author(response)
        published_date = self._extract_date(response)
        
        # Check for keyword matches
        search_text = f"{title} {content}".lower()
        matched_keywords = [kw for kw in self.keywords if kw in search_text]
        
        # Only yield if keywords match (or no keywords specified)
        if not self.keywords or matched_keywords:
            yield {
                'title': title,
                'content': content,
                'url': response.url,
                'author': author,
                'published_at': published_date,
                'matched_keywords': matched_keywords,
                'scraped_at': datetime.utcnow().isoformat(),
                'metadata': {
                    'spider': self.name,
                    'source_url': response.url
                }
            }
    
    def _extract_title(self, response) -> str:
        """Extract article title."""
        selectors = [
            'h1::text',
            '.article-title::text',
            '.post-title::text',
            'title::text',
        ]
        
        for selector in selectors:
            title = response.css(selector).get()
            if title:
                return title.strip()
        
        return ''
    
    def _extract_content(self, response) -> str:
        """Extract article content."""
        selectors = [
            'article p::text',
            '.article-content p::text',
            '.post-content p::text',
            '.entry-content p::text',
            'main p::text',
        ]
        
        for selector in selectors:
            paragraphs = response.css(selector).getall()
            if paragraphs:
                return ' '.join(p.strip() for p in paragraphs)
        
        return ''
    
    def _extract_author(self, response) -> str:
        """Extract article author."""
        selectors = [
            '.author-name::text',
            '.byline::text',
            '[rel="author"]::text',
            '.post-author::text',
        ]
        
        for selector in selectors:
            author = response.css(selector).get()
            if author:
                return author.strip()
        
        return 'Unknown'
    
    def _extract_date(self, response) -> str:
        """Extract publication date."""
        selectors = [
            'time::attr(datetime)',
            '.published-date::text',
            '.post-date::text',
            'meta[property="article:published_time"]::attr(content)',
        ]
        
        for selector in selectors:
            date = response.css(selector).get()
            if date:
                return date.strip()
        
        return datetime.utcnow().isoformat()


def run_spider(start_urls: List[str], keywords: List[str], output_file: str = None):
    """
    Run the spider programmatically.
    
    Args:
        start_urls: List of URLs to scrape
        keywords: List of keywords to match
        output_file: Optional output JSON file
    """
    process = CrawlerProcess({
        'USER_AGENT': 'BrandIntelligenceBot/1.0',
        'FEED_FORMAT': 'json',
        'FEED_URI': output_file or 'scraped_articles.json',
    })
    
    process.crawl(
        NewsSpider,
        start_urls=','.join(start_urls),
        keywords=','.join(keywords)
    )
    
    process.start()


if __name__ == '__main__':
    # Example usage
    run_spider(
        start_urls=['https://news.ycombinator.com/'],
        keywords=['AI', 'machine learning', 'startup'],
        output_file='hn_articles.json'
    )