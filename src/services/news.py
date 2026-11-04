import os
import sys
import requests
import xml.etree.ElementTree as ET
import logging

# Ensure root project path is included in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from config import config

logger = logging.getLogger("NewsService")

VALID_CATEGORIES = {
    "general", "business", "entertainment", "health",
    "science", "sports", "technology",
}

# BBC has per-topic RSS feeds, so the fallback can respect the category too
BBC_FEEDS = {
    "general": "http://feeds.bbci.co.uk/news/rss.xml",
    "business": "http://feeds.bbci.co.uk/news/business/rss.xml",
    "entertainment": "http://feeds.bbci.co.uk/news/entertainment_and_arts/rss.xml",
    "health": "http://feeds.bbci.co.uk/news/health/rss.xml",
    "science": "http://feeds.bbci.co.uk/news/science_and_environment/rss.xml",
    "sports": "http://feeds.bbci.co.uk/sport/rss.xml",
    "technology": "http://feeds.bbci.co.uk/news/technology/rss.xml",
}

def get_news(limit: int = 5, category: str = "general") -> str:
    """
    Fetch top news headlines for a category.
    Uses NewsAPI if API key is set, otherwise falls back to RSS feed.
    """
    category = (category or "general").lower().strip()
    if category not in VALID_CATEGORIES:
        logger.warning(f"Unknown category '{category}', using 'general'")
        category = "general"

    api_key = config.NEWS_API_KEY
    if api_key:
        try:
            res = requests.get(
                "https://newsapi.org/v2/top-headlines",
                params={
                    "country": "us",
                    "category": category,
                    "pageSize": limit,
                    "apiKey": api_key,
                },
                timeout=5,
            )
            data = res.json()
            if data.get("status") == "ok":
                articles = data.get("articles", [])[:limit]
                headlines = [f"{i+1}. {art['title']}" for i, art in enumerate(articles)]
                return f"Here are the top {category} news headlines:\n" + "\n".join(headlines)
        except Exception as e:
            logger.warning(f"NewsAPI failed: {e}. Trying fallback...")

    # Fallback to BBC RSS feed (matching the category)
    try:
        res = requests.get(BBC_FEEDS[category], timeout=5)
        if res.status_code == 200:
            root = ET.fromstring(res.content)
            headlines = []
            for i, item in enumerate(root.findall(".//item")[:limit]):
                title = item.find("title").text
                headlines.append(f"{i+1}. {title}")
            return f"Here are the top {category} headlines from BBC News:\n" + "\n".join(headlines)
    except Exception as e:
        logger.error(f"RSS News fallback failed: {e}")

    return "Sorry, I couldn't fetch news updates right now."