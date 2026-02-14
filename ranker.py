"""
Ranker Module
=============
Ranks news articles by importance using:
1. Keyword scoring (category-specific important keywords)
2. Recency scoring (newer articles rank higher)
3. Source credibility (optional weighting)

Also handles duplicate detection using link hashing and title similarity.
"""

import hashlib
import logging
from datetime import datetime, timezone
from typing import List, Dict, Optional, Set
from difflib import SequenceMatcher

from rss_sources import get_category_keywords

logger = logging.getLogger(__name__)


def compute_link_hash(link: str) -> str:
    """
    Compute MD5 hash of a link for duplicate detection.
    
    Args:
        link: Article URL
        
    Returns:
        MD5 hash string
    """
    return hashlib.md5(link.encode('utf-8')).hexdigest()


def title_similarity(title1: str, title2: str) -> float:
    """
    Compute similarity ratio between two titles.
    
    Args:
        title1: First title
        title2: Second title
        
    Returns:
        Similarity ratio between 0 and 1
    """
    # Normalize titles
    t1 = title1.lower().strip()
    t2 = title2.lower().strip()
    
    return SequenceMatcher(None, t1, t2).ratio()


def remove_duplicates(
    articles: List[Dict],
    similarity_threshold: float = 0.7
) -> List[Dict]:
    """
    Remove duplicate articles using link hashing and title similarity.
    
    Args:
        articles: List of article dictionaries
        similarity_threshold: Minimum title similarity to consider as duplicate
        
    Returns:
        Deduplicated list of articles
    """
    seen_hashes: Set[str] = set()
    seen_titles: List[str] = []
    unique_articles = []
    
    for article in articles:
        link = article.get('link', '')
        title = article.get('title', '')
        
        # Check link hash
        link_hash = compute_link_hash(link)
        if link_hash in seen_hashes:
            logger.debug(f"Duplicate link detected: {title[:50]}...")
            continue
        
        # Check title similarity
        is_similar = False
        for seen_title in seen_titles:
            if title_similarity(title, seen_title) >= similarity_threshold:
                logger.debug(f"Similar title detected: {title[:50]}...")
                is_similar = True
                break
        
        if is_similar:
            continue
        
        # Article is unique
        seen_hashes.add(link_hash)
        seen_titles.append(title)
        unique_articles.append(article)
    
    logger.info(f"Removed {len(articles) - len(unique_articles)} duplicates, {len(unique_articles)} unique articles")
    return unique_articles


def calculate_keyword_score(text: str, keywords: List[str]) -> int:
    """
    Calculate importance score based on keyword matches.
    
    Args:
        text: Text to search (title + description)
        keywords: List of important keywords
        
    Returns:
        Score based on number of keyword matches
    """
    if not text:
        return 0
    
    text_lower = text.lower()
    score = 0
    
    for keyword in keywords:
        if keyword.lower() in text_lower:
            # Weight longer keywords higher (more specific)
            score += len(keyword.split())
    
    return score


def calculate_recency_score(published_date: Optional[datetime]) -> float:
    """
    Calculate recency score (newer articles score higher).
    
    Args:
        published_date: Article publication datetime
        
    Returns:
        Recency score between 0 and 1
    """
    if not published_date:
        return 0.5  # Neutral score if no date
    
    now = datetime.now(timezone.utc)
    
    # Ensure published_date is timezone-aware
    if published_date.tzinfo is None:
        published_date = published_date.replace(tzinfo=timezone.utc)
    
    age_hours = (now - published_date).total_seconds() / 3600
    
    # Score decreases with age (max 48 hours considered)
    if age_hours <= 6:
        return 1.0
    elif age_hours <= 12:
        return 0.9
    elif age_hours <= 24:
        return 0.7
    elif age_hours <= 48:
        return 0.5
    else:
        return 0.3


# Source credibility weights (optional)
SOURCE_WEIGHTS = {
    "bbc": 1.2,
    "reuters": 1.2,
    "the hindu": 1.1,
    "indian express": 1.1,
    "mit tech review": 1.2,
    "hacker news": 1.1,
    "google news": 1.0,
    "al jazeera": 1.1,
    "times of india": 1.0,
    "ndtv": 1.0,
    "ars technica": 1.1,
}


def get_source_weight(source_name: str) -> float:
    """
    Get credibility weight for a news source.
    
    Args:
        source_name: Name of the news source
        
    Returns:
        Weight multiplier (1.0 is baseline)
    """
    source_lower = source_name.lower()
    
    for key, weight in SOURCE_WEIGHTS.items():
        if key in source_lower:
            return weight
    
    return 1.0


def rank_articles(
    articles: List[Dict],
    category: str,
    top_n: int = 5
) -> List[Dict]:
    """
    Rank articles by importance and return top N.
    
    Scoring formula:
    score = (keyword_score * 2) + (recency_score * 10) * source_weight
    
    Args:
        articles: List of article dictionaries
        category: News category for keyword lookup
        top_n: Number of top articles to return
        
    Returns:
        Top N ranked articles with 'importance_score' field
    """
    keywords = get_category_keywords(category)
    
    scored_articles = []
    
    for article in articles:
        # Combine title and description for keyword matching
        text = f"{article.get('title', '')} {article.get('description', '')}"
        
        # Calculate component scores
        keyword_score = calculate_keyword_score(text, keywords)
        recency_score = calculate_recency_score(article.get('published_date'))
        source_weight = get_source_weight(article.get('source', ''))
        
        # Combined score
        importance_score = (keyword_score * 2) + (recency_score * 10)
        importance_score *= source_weight
        
        article['importance_score'] = round(importance_score, 2)
        article['keyword_matches'] = keyword_score
        scored_articles.append(article)
    
    # Sort by importance score (descending)
    scored_articles.sort(key=lambda x: x.get('importance_score', 0), reverse=True)
    
    logger.info(f"Ranked {len(scored_articles)} articles in '{category}', returning top {top_n}")
    
    return scored_articles[:top_n]


def find_top_story(all_ranked_articles: Dict[str, List[Dict]]) -> Optional[Dict]:
    """
    Find the single most important news story of the day across all categories.
    
    Args:
        all_ranked_articles: Dictionary of category -> ranked articles
        
    Returns:
        The single most important article
    """
    all_articles = []
    
    for category, articles in all_ranked_articles.items():
        for article in articles:
            article['category'] = category
            all_articles.append(article)
    
    if not all_articles:
        return None
    
    # Sort by importance score
    all_articles.sort(key=lambda x: x.get('importance_score', 0), reverse=True)
    
    top_story = all_articles[0]
    logger.info(f"Top story: '{top_story.get('title', 'Unknown')[:50]}...' (score: {top_story.get('importance_score')})")
    
    return top_story


def process_category_articles(
    articles: List[Dict],
    category: str,
    top_n: int = 5
) -> List[Dict]:
    """
    Full processing pipeline for a category:
    1. Remove duplicates
    2. Rank by importance
    3. Return top N
    
    Args:
        articles: Raw list of articles from RSS
        category: News category
        top_n: Number of top articles
        
    Returns:
        Processed and ranked top N articles
    """
    # Step 1: Remove duplicates
    unique_articles = remove_duplicates(articles)
    
    # Step 2: Rank by importance
    ranked_articles = rank_articles(unique_articles, category, top_n)
    
    return ranked_articles
