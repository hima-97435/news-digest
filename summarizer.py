"""
Summarizer Module
=================
Provides text summarization using:
1. TextRank extractive summarization (default, lightweight)
2. HuggingFace transformer summarizer (optional, for better quality)
3. Fallback to truncated description if summarization fails

Uses newspaper3k for full article extraction when possible.
"""

import logging
from typing import Optional
import re

logger = logging.getLogger(__name__)


def clean_text(text: str) -> str:
    """
    Clean and normalize text for summarization.
    
    Args:
        text: Raw text to clean
        
    Returns:
        Cleaned text with normalized whitespace and removed HTML
    """
    if not text:
        return ""
    
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters that might cause issues
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
    
    return text.strip()


def extract_full_article(url: str) -> Optional[str]:
    """
    Extract full article text from URL using newspaper3k.
    
    Args:
        url: Article URL to extract text from
        
    Returns:
        Full article text or None if extraction fails
    """
    try:
        from newspaper import Article
        
        article = Article(url)
        article.download()
        article.parse()
        
        if article.text and len(article.text) > 100:
            logger.debug(f"Successfully extracted article from {url}")
            return clean_text(article.text)
        
    except ImportError:
        logger.warning("newspaper3k not installed, skipping full article extraction")
    except Exception as e:
        logger.debug(f"Failed to extract article from {url}: {e}")
    
    return None


def textrank_summarize(text: str, sentences: int = 2) -> str:
    """
    Summarize text using TextRank extractive summarization.
    
    This is a lightweight approach that extracts the most important sentences
    based on word frequency and sentence similarity.
    
    Args:
        text: Text to summarize
        sentences: Number of sentences to extract
        
    Returns:
        Extractive summary
    """
    try:
        from sumy.parsers.plaintext import PlaintextParser
        from sumy.nlp.tokenizers import Tokenizer
        from sumy.summarizers.text_rank import TextRankSummarizer
        from sumy.nlp.stemmers import Stemmer
        from sumy.utils import get_stop_words
        
        # Parse the text
        parser = PlaintextParser.from_string(text, Tokenizer("english"))
        
        # Create TextRank summarizer
        stemmer = Stemmer("english")
        summarizer = TextRankSummarizer(stemmer)
        summarizer.stop_words = get_stop_words("english")
        
        # Get summary sentences
        summary_sentences = summarizer(parser.document, sentences)
        
        summary = " ".join(str(sentence) for sentence in summary_sentences)
        
        if summary:
            logger.debug("TextRank summarization successful")
            return summary
            
    except ImportError:
        logger.warning("sumy not installed, falling back to simple extraction")
    except Exception as e:
        logger.debug(f"TextRank summarization failed: {e}")
    
    return simple_extractive_summary(text, sentences)


def simple_extractive_summary(text: str, sentences: int = 2) -> str:
    """
    Simple extractive summarization fallback.
    Extracts the first N sentences from the text.
    
    Args:
        text: Text to summarize
        sentences: Number of sentences to extract
        
    Returns:
        First N sentences of the text
    """
    if not text:
        return ""
    
    # Split into sentences (simple approach)
    sentence_endings = re.compile(r'(?<=[.!?])\s+')
    text_sentences = sentence_endings.split(text)
    
    # Take first N sentences
    selected = text_sentences[:sentences]
    
    summary = " ".join(s.strip() for s in selected if s.strip())
    
    # Limit length
    if len(summary) > 300:
        summary = summary[:297] + "..."
    
    return summary


def huggingface_summarize(text: str, max_length: int = 100, min_length: int = 30) -> Optional[str]:
    """
    Summarize text using HuggingFace transformers (optional).
    
    Uses a small, efficient summarization model suitable for M2 Mac.
    
    Args:
        text: Text to summarize
        max_length: Maximum length of summary
        min_length: Minimum length of summary
        
    Returns:
        Abstractive summary or None if unavailable
    """
    try:
        from transformers import pipeline
        
        # Use a small, efficient model
        summarizer = pipeline(
            "summarization",
            model="facebook/bart-large-cnn",
            device=-1  # CPU (use 0 for GPU/MPS if available)
        )
        
        # Truncate input if too long
        if len(text) > 1024:
            text = text[:1024]
        
        summary = summarizer(
            text,
            max_length=max_length,
            min_length=min_length,
            do_sample=False
        )
        
        if summary and len(summary) > 0:
            return summary[0]['summary_text']
            
    except ImportError:
        logger.info("HuggingFace transformers not installed")
    except Exception as e:
        logger.debug(f"HuggingFace summarization failed: {e}")
    
    return None


def summarize_article(
    url: str,
    description: str,
    title: str = "",
    use_transformer: bool = False
) -> str:
    """
    Main summarization function. Attempts multiple strategies:
    1. Extract full article and summarize
    2. Summarize RSS description
    3. Fall back to cleaned description
    
    Args:
        url: Article URL for full text extraction
        description: RSS feed description
        title: Article title for context
        use_transformer: Whether to use HuggingFace transformer
        
    Returns:
        2-line summary of the article
    """
    summary = ""
    
    # Clean the description first
    cleaned_description = clean_text(description)
    
    # Strategy 1: Try to extract full article
    full_text = extract_full_article(url)
    
    if full_text and len(full_text) > 200:
        # Summarize the full article
        if use_transformer:
            summary = huggingface_summarize(full_text)
        
        if not summary:
            summary = textrank_summarize(full_text, sentences=2)
    
    # Strategy 2: Summarize RSS description if full extraction failed
    if not summary and cleaned_description and len(cleaned_description) > 100:
        if use_transformer:
            summary = huggingface_summarize(cleaned_description)
        
        if not summary:
            summary = textrank_summarize(cleaned_description, sentences=2)
    
    # Strategy 3: Fallback to simple extraction
    if not summary:
        if cleaned_description:
            summary = simple_extractive_summary(cleaned_description, sentences=2)
        else:
            summary = f"Read more about: {title}" if title else "No summary available."
    
    # Ensure summary is not too long (roughly 2 lines)
    if len(summary) > 250:
        summary = summary[:247] + "..."
    
    return summary


def batch_summarize(articles: list, use_transformer: bool = False) -> list:
    """
    Summarize multiple articles.
    
    Args:
        articles: List of article dicts with 'url', 'description', 'title'
        use_transformer: Whether to use HuggingFace transformer
        
    Returns:
        List of articles with 'summary' field added
    """
    summarized = []
    
    for article in articles:
        try:
            summary = summarize_article(
                url=article.get('link', ''),
                description=article.get('description', ''),
                title=article.get('title', ''),
                use_transformer=use_transformer
            )
            article['summary'] = summary
            summarized.append(article)
            
        except Exception as e:
            logger.error(f"Failed to summarize article '{article.get('title', 'Unknown')}': {e}")
            article['summary'] = article.get('description', 'No summary available.')[:200]
            summarized.append(article)
    
    return summarized
