#!/usr/bin/env python3
"""
Daily News Digest Agent
========================
Main orchestration script that:
1. Fetches RSS feeds from multiple sources
2. Processes and deduplicates articles
3. Ranks articles by importance
4. Generates summaries
5. Creates a formatted digest
6. Sends via Telegram and saves locally

Author: News Digest Agent
License: MIT
"""

import logging
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from email.utils import parsedate_to_datetime
import hashlib

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / '.env')
except ImportError:
    pass  # python-dotenv not installed, will use system env vars

# Local imports
from rss_sources import get_all_feeds, get_all_categories, TOP_N_PER_CATEGORY, MAX_ARTICLE_AGE_HOURS
from summarizer import batch_summarize
from ranker import process_category_articles, find_top_story
from digest_writer import (
    generate_digest_content,
    generate_telegram_content,
    save_digest,
    digest_exists_for_today
)
from telegram_sender import send_telegram_digest
from html_generator import save_html_digest, generate_archive_index

# ============================================================================
# LOGGING SETUP
# ============================================================================

def setup_logging() -> logging.Logger:
    """
    Configure logging to both file and console.
    
    Returns:
        Configured logger instance
    """
    logs_dir = PROJECT_ROOT / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    
    log_file = logs_dir / "newsagent.log"
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # File handler (append mode)
    file_handler = logging.FileHandler(log_file, mode='a', encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    
    # Also configure our modules
    for module in ['rss_sources', 'summarizer', 'ranker', 'digest_writer', 'telegram_sender']:
        logging.getLogger(module).setLevel(logging.DEBUG)
    
    return logging.getLogger(__name__)


logger = setup_logging()

# ============================================================================
# RSS FETCHING WITH RETRY LOGIC
# ============================================================================

def parse_published_date(entry) -> Optional[datetime]:
    """
    Parse the publication date from an RSS entry.
    
    Args:
        entry: feedparser entry object
        
    Returns:
        datetime object or None
    """
    date_fields = ['published', 'updated', 'created']
    
    for field in date_fields:
        date_str = getattr(entry, field, None)
        if date_str:
            try:
                return parsedate_to_datetime(date_str)
            except (ValueError, TypeError):
                try:
                    # Try ISO format
                    return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                except (ValueError, TypeError):
                    continue
    
    # Check for time struct
    for field in ['published_parsed', 'updated_parsed', 'created_parsed']:
        time_struct = getattr(entry, field, None)
        if time_struct:
            try:
                return datetime(*time_struct[:6], tzinfo=timezone.utc)
            except (ValueError, TypeError):
                continue
    
    return None


def is_article_recent(published_date: Optional[datetime], max_hours: int) -> bool:
    """
    Check if an article is within the acceptable age range.
    
    Args:
        published_date: Article publication date
        max_hours: Maximum age in hours
        
    Returns:
        True if recent enough
    """
    if not published_date:
        return True  # Include if no date available
    
    now = datetime.now(timezone.utc)
    
    if published_date.tzinfo is None:
        published_date = published_date.replace(tzinfo=timezone.utc)
    
    age_hours = (now - published_date).total_seconds() / 3600
    return age_hours <= max_hours


def fetch_single_feed(
    feed_url: str,
    feed_name: str,
    max_retries: int = 3,
    retry_delay: int = 2
) -> List[Dict]:
    """
    Fetch a single RSS feed with retry logic.
    
    Args:
        feed_url: URL of the RSS feed
        feed_name: Name of the feed for logging
        max_retries: Maximum number of retry attempts
        retry_delay: Delay between retries in seconds
        
    Returns:
        List of article dictionaries
    """
    import feedparser
    
    articles = []
    
    for attempt in range(max_retries):
        try:
            logger.debug(f"Fetching {feed_name} (attempt {attempt + 1}/{max_retries})")
            
            feed = feedparser.parse(feed_url)
            
            if feed.bozo and feed.bozo_exception:
                logger.warning(f"Feed parsing warning for {feed_name}: {feed.bozo_exception}")
            
            if not feed.entries:
                logger.warning(f"No entries found in {feed_name}")
                return []
            
            for entry in feed.entries:
                published_date = parse_published_date(entry)
                
                # Filter old articles
                if not is_article_recent(published_date, MAX_ARTICLE_AGE_HOURS):
                    continue
                
                article = {
                    'title': getattr(entry, 'title', 'Untitled'),
                    'link': getattr(entry, 'link', ''),
                    'description': getattr(entry, 'summary', getattr(entry, 'description', '')),
                    'published_date': published_date,
                    'source': feed_name,
                }
                
                articles.append(article)
            
            logger.info(f"Fetched {len(articles)} articles from {feed_name}")
            return articles
            
        except Exception as e:
            logger.warning(f"Error fetching {feed_name} (attempt {attempt + 1}): {e}")
            
            if attempt < max_retries - 1:
                time.sleep(retry_delay * (attempt + 1))
            else:
                logger.error(f"Failed to fetch {feed_name} after {max_retries} attempts")
    
    return articles


def fetch_category_feeds(
    category: str,
    feeds: List[Dict[str, str]]
) -> List[Dict]:
    """
    Fetch all feeds for a category.
    
    Args:
        category: Category name
        feeds: List of feed configs (name, url)
        
    Returns:
        Combined list of articles from all feeds
    """
    all_articles = []
    
    for feed in feeds:
        articles = fetch_single_feed(
            feed_url=feed['url'],
            feed_name=feed['name']
        )
        all_articles.extend(articles)
    
    logger.info(f"Category '{category}': Fetched {len(all_articles)} total articles")
    return all_articles


# ============================================================================
# MAIN PIPELINE
# ============================================================================

def run_news_pipeline(use_transformer: bool = False) -> Tuple[Dict[str, List[Dict]], Optional[Dict]]:
    """
    Run the complete news processing pipeline.
    
    Args:
        use_transformer: Whether to use HuggingFace transformer for summarization
        
    Returns:
        Tuple of (categorized articles, top story)
    """
    logger.info("=" * 60)
    logger.info("Starting News Digest Pipeline")
    logger.info("=" * 60)
    
    all_feeds = get_all_feeds()
    categorized_articles: Dict[str, List[Dict]] = {}
    
    # Step 1: Fetch and process each category
    for category, feeds in all_feeds.items():
        logger.info(f"\n--- Processing: {category} ---")
        
        # Fetch articles
        raw_articles = fetch_category_feeds(category, feeds)
        
        if not raw_articles:
            logger.warning(f"No articles found for {category}")
            categorized_articles[category] = []
            continue
        
        # Process: deduplicate and rank
        processed_articles = process_category_articles(
            raw_articles,
            category,
            top_n=TOP_N_PER_CATEGORY
        )
        
        # Summarize top articles
        logger.info(f"Summarizing {len(processed_articles)} articles for {category}")
        summarized_articles = batch_summarize(
            processed_articles,
            use_transformer=use_transformer
        )
        
        categorized_articles[category] = summarized_articles
    
    # Step 2: Find top story across all categories
    top_story = find_top_story(categorized_articles)
    
    # Log summary
    total_articles = sum(len(arts) for arts in categorized_articles.values())
    logger.info(f"\nPipeline complete: {total_articles} articles across {len(categorized_articles)} categories")
    
    return categorized_articles, top_story


def generate_and_save_digest(
    categorized_articles: Dict[str, List[Dict]],
    top_story: Optional[Dict]
) -> Tuple[str, str]:
    """
    Generate digest content and save to file.
    
    Args:
        categorized_articles: Processed articles by category
        top_story: Top story of the day
        
    Returns:
        Tuple of (markdown content, saved file path)
    """
    date_str = datetime.now().strftime("%Y-%m-%d")
    
    # Generate Markdown content
    markdown_content = generate_digest_content(
        categorized_articles,
        top_story,
        date_str
    )
    
    # Save to file
    file_path = save_digest(markdown_content, date_str)
    
    return markdown_content, file_path


def send_digest_telegram(
    categorized_articles: Dict[str, List[Dict]],
    top_story: Optional[Dict]
) -> bool:
    """
    Generate Telegram-optimized content and send.
    
    Args:
        categorized_articles: Processed articles by category
        top_story: Top story of the day
        
    Returns:
        True if sent successfully
    """
    date_str = datetime.now().strftime("%Y-%m-%d")
    
    # Generate Telegram content (shorter format)
    telegram_content = generate_telegram_content(
        categorized_articles,
        top_story,
        date_str
    )
    
    # Send via Telegram
    return send_telegram_digest(telegram_content)


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """
    Main entry point for the News Digest Agent.
    Runs the complete pipeline and exits.
    """
    start_time = time.time()
    
    try:
        logger.info("🚀 News Digest Agent Starting...")
        logger.info(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Check if digest already exists for today
        if digest_exists_for_today():
            logger.warning("Digest already exists for today. Running anyway...")
        
        # Run the pipeline
        # Set use_transformer=True to use HuggingFace summarization (slower but better)
        categorized_articles, top_story = run_news_pipeline(use_transformer=False)
        
        if not any(categorized_articles.values()):
            logger.error("No articles fetched. Check network connection and RSS feeds.")
            sys.exit(1)
        
        # Generate and save digest
        logger.info("\n--- Generating Digest ---")
        markdown_content, file_path = generate_and_save_digest(
            categorized_articles,
            top_story
        )
        logger.info(f"✅ Digest saved to: {file_path}")
        
        # Generate HTML for GitHub Pages
        logger.info("\n--- Generating HTML ---")
        html_path = save_html_digest(categorized_articles, top_story)
        generate_archive_index()
        logger.info(f"✅ HTML digest saved to: {html_path}")
        
        # Send via Telegram
        logger.info("\n--- Sending to Telegram ---")
        telegram_success = send_digest_telegram(categorized_articles, top_story)
        
        if telegram_success:
            logger.info("✅ Telegram message sent successfully")
        else:
            logger.warning("⚠️ Telegram sending failed. Check credentials in .env file.")
        
        # Summary
        elapsed = time.time() - start_time
        logger.info("\n" + "=" * 60)
        logger.info(f"✨ News Digest Agent completed in {elapsed:.2f} seconds")
        logger.info("=" * 60)
        
    except KeyboardInterrupt:
        logger.info("\n⚠️ Interrupted by user")
        sys.exit(130)
        
    except Exception as e:
        logger.exception(f"❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
