"""
HTML Generator Module
=====================
Generates a beautiful, responsive HTML page for the news digest.
Can be deployed to GitHub Pages for public access.
"""

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

# Directory for HTML output
HTML_DIR = Path(__file__).parent / "docs"  # GitHub Pages uses /docs folder


def ensure_html_directory() -> Path:
    """Ensure the HTML output directory exists."""
    HTML_DIR.mkdir(parents=True, exist_ok=True)
    return HTML_DIR


# Category emojis
CATEGORY_EMOJIS = {
    "AI / Machine Learning": "🤖",
    "Tech / Cybersecurity / Big Tech": "💻",
    "India National News": "🇮🇳",
    "Geopolitics / International Relations": "🌍",
}

# Category colors for styling
CATEGORY_COLORS = {
    "AI / Machine Learning": "#8B5CF6",
    "Tech / Cybersecurity / Big Tech": "#3B82F6",
    "India National News": "#F97316",
    "Geopolitics / International Relations": "#10B981",
}


def generate_html_digest(
    categorized_articles: Dict[str, List[Dict]],
    top_story: Optional[Dict] = None,
    date_str: Optional[str] = None
) -> str:
    """
    Generate a complete HTML page for the news digest.
    
    Args:
        categorized_articles: Dictionary of category -> articles
        top_story: The most important article of the day
        date_str: Date string (defaults to today)
        
    Returns:
        Complete HTML document as string
    """
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    formatted_date = datetime.strptime(date_str, "%Y-%m-%d").strftime("%B %d, %Y")
    
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Daily News Digest — {date_str}</title>
    <meta name="description" content="Your personalized daily news digest covering AI, Tech, India, and Geopolitics">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-primary: #0f172a;
            --bg-secondary: #1e293b;
            --bg-card: #334155;
            --text-primary: #f1f5f9;
            --text-secondary: #94a3b8;
            --accent: #3b82f6;
            --border: #475569;
        }}
        
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background: var(--bg-primary);
            color: var(--text-primary);
            line-height: 1.6;
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 900px;
            margin: 0 auto;
            padding: 2rem 1rem;
        }}
        
        header {{
            text-align: center;
            margin-bottom: 3rem;
            padding-bottom: 2rem;
            border-bottom: 1px solid var(--border);
        }}
        
        .logo {{
            font-size: 3rem;
            margin-bottom: 0.5rem;
        }}
        
        h1 {{
            font-size: 2rem;
            font-weight: 700;
            margin-bottom: 0.5rem;
            background: linear-gradient(135deg, #3b82f6, #8b5cf6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}
        
        .date {{
            color: var(--text-secondary);
            font-size: 1.1rem;
        }}
        
        .top-story {{
            background: linear-gradient(135deg, #1e3a5f, #2d1b4e);
            border-radius: 16px;
            padding: 2rem;
            margin-bottom: 3rem;
            border: 1px solid #3b82f6;
            position: relative;
            overflow: hidden;
        }}
        
        .top-story::before {{
            content: "⭐ TOP STORY";
            position: absolute;
            top: 1rem;
            right: 1rem;
            background: linear-gradient(135deg, #f59e0b, #ef4444);
            color: white;
            padding: 0.25rem 0.75rem;
            border-radius: 20px;
            font-size: 0.75rem;
            font-weight: 600;
        }}
        
        .top-story h2 {{
            font-size: 1.5rem;
            margin-bottom: 1rem;
            padding-right: 100px;
        }}
        
        .top-story a {{
            color: var(--text-primary);
            text-decoration: none;
        }}
        
        .top-story a:hover {{
            text-decoration: underline;
        }}
        
        .top-story .meta {{
            color: var(--text-secondary);
            font-size: 0.9rem;
            margin-bottom: 1rem;
        }}
        
        .top-story .summary {{
            color: var(--text-secondary);
            line-height: 1.8;
        }}
        
        .category {{
            margin-bottom: 2.5rem;
        }}
        
        .category-header {{
            display: flex;
            align-items: center;
            gap: 0.75rem;
            margin-bottom: 1.5rem;
            padding-bottom: 0.75rem;
            border-bottom: 2px solid var(--border);
        }}
        
        .category-emoji {{
            font-size: 1.75rem;
        }}
        
        .category-title {{
            font-size: 1.25rem;
            font-weight: 600;
        }}
        
        .article {{
            background: var(--bg-secondary);
            border-radius: 12px;
            padding: 1.5rem;
            margin-bottom: 1rem;
            border: 1px solid var(--border);
            transition: transform 0.2s, border-color 0.2s;
        }}
        
        .article:hover {{
            transform: translateY(-2px);
            border-color: var(--accent);
        }}
        
        .article-title {{
            font-size: 1.1rem;
            font-weight: 600;
            margin-bottom: 0.5rem;
        }}
        
        .article-title a {{
            color: var(--text-primary);
            text-decoration: none;
        }}
        
        .article-title a:hover {{
            color: var(--accent);
        }}
        
        .article-meta {{
            display: flex;
            align-items: center;
            gap: 1rem;
            color: var(--text-secondary);
            font-size: 0.85rem;
            margin-bottom: 0.75rem;
        }}
        
        .source {{
            background: var(--bg-card);
            padding: 0.2rem 0.6rem;
            border-radius: 4px;
        }}
        
        .article-summary {{
            color: var(--text-secondary);
            font-size: 0.95rem;
            line-height: 1.7;
        }}
        
        footer {{
            text-align: center;
            padding-top: 3rem;
            margin-top: 3rem;
            border-top: 1px solid var(--border);
            color: var(--text-secondary);
        }}
        
        footer a {{
            color: var(--accent);
            text-decoration: none;
        }}
        
        footer a:hover {{
            text-decoration: underline;
        }}
        
        .update-time {{
            font-size: 0.85rem;
            margin-bottom: 0.5rem;
        }}
        
        @media (max-width: 640px) {{
            .container {{
                padding: 1rem;
            }}
            
            h1 {{
                font-size: 1.5rem;
            }}
            
            .top-story {{
                padding: 1.5rem;
            }}
            
            .top-story::before {{
                position: static;
                display: inline-block;
                margin-bottom: 1rem;
            }}
            
            .top-story h2 {{
                padding-right: 0;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="logo">📰</div>
            <h1>Daily News Digest</h1>
            <p class="date">{formatted_date}</p>
        </header>
'''
    
    # Top Story Section
    if top_story:
        title = top_story.get('title', 'Untitled')
        if ' - ' in title:
            title = title.rsplit(' - ', 1)[0]
        
        html += f'''
        <section class="top-story">
            <h2><a href="{top_story.get('link', '#')}" target="_blank" rel="noopener">{_escape_html(title)}</a></h2>
            <p class="meta">
                <span class="source">{_escape_html(top_story.get('source', 'Unknown'))}</span>
                • {_escape_html(top_story.get('category', 'General'))}
            </p>
            <p class="summary">{_escape_html(top_story.get('summary', ''))}</p>
        </section>
'''
    
    # Category Sections
    for category, articles in categorized_articles.items():
        emoji = CATEGORY_EMOJIS.get(category, "📌")
        color = CATEGORY_COLORS.get(category, "#3b82f6")
        
        html += f'''
        <section class="category">
            <div class="category-header">
                <span class="category-emoji">{emoji}</span>
                <h2 class="category-title" style="color: {color}">{_escape_html(category)}</h2>
            </div>
'''
        
        if not articles:
            html += '            <p style="color: var(--text-secondary)">No articles found for this category.</p>\n'
        else:
            for article in articles:
                title = article.get('title', 'Untitled')
                if ' - ' in title:
                    title = title.rsplit(' - ', 1)[0]
                
                html += f'''
            <article class="article">
                <h3 class="article-title">
                    <a href="{article.get('link', '#')}" target="_blank" rel="noopener">{_escape_html(title)}</a>
                </h3>
                <div class="article-meta">
                    <span class="source">{_escape_html(article.get('source', 'Unknown'))}</span>
                </div>
                <p class="article-summary">{_escape_html(article.get('summary', ''))}</p>
            </article>
'''
        
        html += '        </section>\n'
    
    # Footer
    html += f'''
        <footer>
            <p class="update-time">Last updated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} IST</p>
            <p>Powered by <a href="https://github.com">News Digest Agent</a> 🤖</p>
        </footer>
    </div>
</body>
</html>
'''
    
    return html


def _escape_html(text: str) -> str:
    """Escape HTML special characters."""
    if not text:
        return ""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#39;")
    )


def save_html_digest(
    categorized_articles: Dict[str, List[Dict]],
    top_story: Optional[Dict] = None,
    date_str: Optional[str] = None
) -> str:
    """
    Generate and save HTML digest to docs/ folder for GitHub Pages.
    
    Args:
        categorized_articles: Dictionary of category -> articles
        top_story: The most important article of the day
        date_str: Date string
        
    Returns:
        Path to saved HTML file
    """
    ensure_html_directory()
    
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    # Generate HTML
    html_content = generate_html_digest(categorized_articles, top_story, date_str)
    
    # Save as index.html (main page)
    index_path = HTML_DIR / "index.html"
    with open(index_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    # Also save dated version for archive
    archive_path = HTML_DIR / f"{date_str}.html"
    with open(archive_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    logger.info(f"HTML digest saved to {index_path}")
    
    return str(index_path)


def generate_archive_index(days: int = 7) -> str:
    """
    Generate an archive index page listing recent digests.
    
    Args:
        days: Number of recent days to list
        
    Returns:
        Path to archive index
    """
    ensure_html_directory()
    
    # Find all dated HTML files
    html_files = sorted(HTML_DIR.glob("2*.html"), reverse=True)[:days]
    
    html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>News Digest Archive</title>
    <style>
        body {
            font-family: 'Inter', sans-serif;
            background: #0f172a;
            color: #f1f5f9;
            padding: 2rem;
            max-width: 600px;
            margin: 0 auto;
        }
        h1 { color: #3b82f6; }
        ul { list-style: none; padding: 0; }
        li { margin: 1rem 0; }
        a {
            color: #94a3b8;
            text-decoration: none;
            padding: 1rem;
            display: block;
            background: #1e293b;
            border-radius: 8px;
        }
        a:hover { background: #334155; color: #f1f5f9; }
    </style>
</head>
<body>
    <h1>📰 Digest Archive</h1>
    <ul>
'''
    
    for file in html_files:
        date = file.stem
        html += f'        <li><a href="{file.name}">{date}</a></li>\n'
    
    html += '''    </ul>
    <p><a href="index.html">← Latest Digest</a></p>
</body>
</html>
'''
    
    archive_path = HTML_DIR / "archive.html"
    with open(archive_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    return str(archive_path)
