"""
RSS Sources Configuration
=========================
Defines all RSS feed URLs organized by news category.
Each category contains multiple sources for comprehensive coverage.
"""

from typing import Dict, List

# RSS Feed Sources organized by category
RSS_FEEDS: Dict[str, List[Dict[str, str]]] = {
    "AI / Machine Learning": [
        {
            "name": "Google News - AI",
            "url": "https://news.google.com/rss/search?q=artificial+intelligence+machine+learning&hl=en-IN&gl=IN&ceid=IN:en"
        },
        {
            "name": "MIT Tech Review - AI",
            "url": "https://www.technologyreview.com/topic/artificial-intelligence/feed"
        },
        {
            "name": "Hacker News",
            "url": "https://hnrss.org/newest?q=AI+OR+machine+learning+OR+LLM+OR+GPT"
        },
        {
            "name": "Google News - Deep Learning",
            "url": "https://news.google.com/rss/search?q=deep+learning+neural+network&hl=en-IN&gl=IN&ceid=IN:en"
        },
    ],
    
    "Tech / Cybersecurity / Big Tech": [
        {
            "name": "Google News - Cybersecurity",
            "url": "https://news.google.com/rss/search?q=cybersecurity+hacking&hl=en-IN&gl=IN&ceid=IN:en"
        },
        {
            "name": "Hacker News - Top",
            "url": "https://hnrss.org/frontpage"
        },
        {
            "name": "MIT Tech Review",
            "url": "https://www.technologyreview.com/feed/"
        },
        {
            "name": "Google News - Big Tech",
            "url": "https://news.google.com/rss/search?q=Google+Apple+Microsoft+Amazon+Meta&hl=en-IN&gl=IN&ceid=IN:en"
        },
        {
            "name": "Ars Technica",
            "url": "https://feeds.arstechnica.com/arstechnica/technology-lab"
        },
    ],
    
    "India National News": [
        {
            "name": "The Hindu - National",
            "url": "https://www.thehindu.com/news/national/feeder/default.rss"
        },
        {
            "name": "Indian Express - India",
            "url": "https://indianexpress.com/section/india/feed/"
        },
        {
            "name": "Google News - India",
            "url": "https://news.google.com/rss/topics/CAAqIQgKIhtDQkFTRGdvSUwyMHZNRE55YXpBU0FtVnVLQUFQAQ?hl=en-IN&gl=IN&ceid=IN:en"
        },
        {
            "name": "Times of India - India",
            "url": "https://timesofindia.indiatimes.com/rssfeeds/-2128936835.cms"
        },
        {
            "name": "NDTV - India",
            "url": "https://feeds.feedburner.com/ndtvnews-india-news"
        },
    ],
    
    "Geopolitics / International Relations": [
        {
            "name": "BBC World",
            "url": "https://feeds.bbci.co.uk/news/world/rss.xml"
        },
        {
            "name": "Reuters - World",
            "url": "https://www.reutersagency.com/feed/?taxonomy=best-topics&post_type=best"
        },
        {
            "name": "Google News - Geopolitics",
            "url": "https://news.google.com/rss/search?q=geopolitics+international+relations&hl=en-IN&gl=IN&ceid=IN:en"
        },
        {
            "name": "Al Jazeera",
            "url": "https://www.aljazeera.com/xml/rss/all.xml"
        },
        {
            "name": "The Hindu - International",
            "url": "https://www.thehindu.com/news/international/feeder/default.rss"
        },
    ],
}

# Keywords for importance ranking (used by ranker.py)
IMPORTANCE_KEYWORDS: Dict[str, List[str]] = {
    "AI / Machine Learning": [
        "breakthrough", "openai", "google ai", "anthropic", "chatgpt", "gpt-5", "gpt-4",
        "llm", "large language model", "deepmind", "nvidia", "cuda", "transformer",
        "artificial general intelligence", "agi", "gemini", "claude", "llama", "meta ai",
        "machine learning", "neural network", "deep learning", "computer vision",
        "natural language processing", "nlp", "reinforcement learning", "autonomous"
    ],
    
    "Tech / Cybersecurity / Big Tech": [
        "data breach", "ransomware", "zero-day", "vulnerability", "hack", "cyberattack",
        "apple", "google", "microsoft", "amazon", "meta", "facebook", "twitter", "x.com",
        "elon musk", "satya nadella", "tim cook", "sundar pichai", "mark zuckerberg",
        "antitrust", "regulation", "privacy", "encryption", "quantum computing",
        "startup", "acquisition", "ipo", "layoffs", "silicon valley"
    ],
    
    "India National News": [
        "modi", "parliament", "supreme court", "election", "bjp", "congress", "aap",
        "budget", "rbi", "economy", "gdp", "inflation", "unemployment", "farmer",
        "protest", "law", "bill", "amendment", "constitution", "government",
        "education", "health", "infrastructure", "railway", "isro", "defense"
    ],
    
    "Geopolitics / International Relations": [
        "war", "conflict", "treaty", "sanctions", "nato", "un", "united nations",
        "china", "russia", "usa", "ukraine", "israel", "palestine", "iran", "pakistan",
        "nuclear", "missile", "military", "diplomacy", "summit", "g20", "g7",
        "trade war", "tariff", "alliance", "invasion", "ceasefire", "peace talks"
    ],
}

# Number of top articles to include per category
TOP_N_PER_CATEGORY = 5

# Maximum age of articles in hours (filter out old news)
MAX_ARTICLE_AGE_HOURS = 48


def get_all_feeds() -> Dict[str, List[Dict[str, str]]]:
    """Return all RSS feeds organized by category."""
    return RSS_FEEDS


def get_category_keywords(category: str) -> List[str]:
    """Return importance keywords for a specific category."""
    return IMPORTANCE_KEYWORDS.get(category, [])


def get_all_categories() -> List[str]:
    """Return list of all news categories."""
    return list(RSS_FEEDS.keys())
