"""
Digest Writer Module
====================
Generates and saves the daily news digest in Markdown format.
Handles formatting, file writing, and digest organization.
"""

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

# Base directory for digests
DIGESTS_DIR = Path(__file__).parent / "digests"


def ensure_digests_directory() -> Path:
    """
    Ensure the digests directory exists.
    
    Returns:
        Path to digests directory
    """
    DIGESTS_DIR.mkdir(parents=True, exist_ok=True)
    return DIGESTS_DIR


def format_article(article: Dict, index: int) -> str:
    """
    Format a single article for the digest.
    
    Args:
        article: Article dictionary with title, source, summary, link
        index: Article number in the list
        
    Returns:
        Formatted article string
    """
    title = article.get('title', 'Untitled')
    source = article.get('source', 'Unknown')
    summary = article.get('summary', 'No summary available.')
    link = article.get('link', '')
    
    # Clean up title (remove source suffix if present)
    if ' - ' in title:
        title = title.rsplit(' - ', 1)[0]
    
    formatted = f"**{index}. [{title}]({link})**\n"
    formatted += f"   *Source: {source}*\n"
    formatted += f"   {summary}\n"
    
    return formatted


def format_category_section(
    category: str,
    articles: List[Dict],
    emoji: str = "📌"
) -> str:
    """
    Format a category section with its articles.
    
    Args:
        category: Category name
        articles: List of articles in the category
        emoji: Emoji for the category header
        
    Returns:
        Formatted category section
    """
    section = f"\n## {emoji} {category}\n\n"
    
    if not articles:
        section += "_No articles found for this category._\n"
        return section
    
    for i, article in enumerate(articles, 1):
        section += format_article(article, i)
        section += "\n"
    
    return section


# Category emojis for visual organization
CATEGORY_EMOJIS = {
    "AI / Machine Learning": "🤖",
    "Tech / Cybersecurity / Big Tech": "💻",
    "India National News": "🇮🇳",
    "Geopolitics / International Relations": "🌍",
}


def generate_digest_content(
    categorized_articles: Dict[str, List[Dict]],
    top_story: Optional[Dict] = None,
    date_str: Optional[str] = None
) -> str:
    """
    Generate the full digest content in Markdown format.
    
    Args:
        categorized_articles: Dictionary of category -> articles
        top_story: The most important article of the day
        date_str: Date string (defaults to today)
        
    Returns:
        Complete digest in Markdown format
    """
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    # Header
    content = f"# 📰 Daily News Digest — {date_str}\n\n"
    content += "---\n"
    
    # Category sections
    for category in categorized_articles.keys():
        emoji = CATEGORY_EMOJIS.get(category, "📌")
        articles = categorized_articles.get(category, [])
        content += format_category_section(category, articles, emoji)
    
    # Top story section
    if top_story:
        content += "\n---\n"
        content += "\n## ⭐ Top Story of the Day\n\n"
        
        title = top_story.get('title', 'Untitled')
        source = top_story.get('source', 'Unknown')
        summary = top_story.get('summary', 'No summary available.')
        link = top_story.get('link', '')
        category = top_story.get('category', 'General')
        
        content += f"**[{title}]({link})**\n\n"
        content += f"*Category: {category} | Source: {source}*\n\n"
        content += f"{summary}\n"
    
    # Footer
    content += "\n---\n"
    content += f"\n*Generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} IST*\n"
    content += "*Powered by News Digest Agent*\n"
    
    return content


def generate_telegram_content(
    categorized_articles: Dict[str, List[Dict]],
    top_story: Optional[Dict] = None,
    date_str: Optional[str] = None
) -> str:
    """
    Generate digest content optimized for Telegram (shorter format).
    
    Args:
        categorized_articles: Dictionary of category -> articles
        top_story: The most important article of the day
        date_str: Date string (defaults to today)
        
    Returns:
        Telegram-optimized digest
    """
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    # Header
    content = f"📰 *Daily Digest — {date_str}*\n"
    content += "━" * 25 + "\n"
    
    # Category sections (condensed)
    for category, articles in categorized_articles.items():
        emoji = CATEGORY_EMOJIS.get(category, "📌")
        
        # Shorter category name for Telegram
        short_category = category.split('/')[0].strip()
        content += f"\n{emoji} *{short_category}*\n"
        
        if not articles:
            content += "_No news_\n"
            continue
        
        for article in articles[:3]:  # Limit to top 3 per category for Telegram
            title = article.get('title', 'Untitled')
            source = article.get('source', 'Unknown')
            summary = article.get('summary', '')
            
            # Clean title
            if ' - ' in title:
                title = title.rsplit(' - ', 1)[0]
            
            # Truncate title if too long
            if len(title) > 80:
                title = title[:77] + "..."
            
            # Truncate summary
            if len(summary) > 150:
                summary = summary[:147] + "..."
            
            content += f"• *{title}* ({source})\n"
            content += f"  _{summary}_\n"
    
    # Top story
    if top_story:
        content += "\n" + "━" * 25 + "\n"
        content += "⭐ *Top Story*\n"
        
        title = top_story.get('title', 'Untitled')
        summary = top_story.get('summary', '')
        
        if ' - ' in title:
            title = title.rsplit(' - ', 1)[0]
        
        content += f"*{title}*\n"
        content += f"_{summary}_\n"
    
    # Footer
    content += "\n" + "━" * 25 + "\n"
    content += "🤖 _News Digest Agent_"
    
    return content


def save_digest(
    content: str,
    date_str: Optional[str] = None,
    filename: Optional[str] = None
) -> str:
    """
    Save the digest to a Markdown file.
    
    Args:
        content: Digest content to save
        date_str: Date string for filename
        filename: Optional custom filename
        
    Returns:
        Path to saved file
    """
    ensure_digests_directory()
    
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    if not filename:
        filename = f"{date_str}.md"
    
    filepath = DIGESTS_DIR / filename
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"Digest saved to {filepath}")
        return str(filepath)
        
    except Exception as e:
        logger.error(f"Failed to save digest: {e}")
        raise


def get_recent_digests(count: int = 7) -> List[str]:
    """
    Get list of recent digest files.
    
    Args:
        count: Number of recent digests to return
        
    Returns:
        List of digest file paths (most recent first)
    """
    ensure_digests_directory()
    
    digest_files = sorted(
        DIGESTS_DIR.glob("*.md"),
        key=lambda x: x.stat().st_mtime,
        reverse=True
    )
    
    return [str(f) for f in digest_files[:count]]


def digest_exists_for_today() -> bool:
    """
    Check if a digest already exists for today.
    
    Returns:
        True if today's digest exists
    """
    today = datetime.now().strftime("%Y-%m-%d")
    filepath = DIGESTS_DIR / f"{today}.md"
    return filepath.exists()
