"""
JARVIS AI - News Service
Fetches news from NewsAPI.
"""

import os
import requests
from typing import Dict, Any, List, Optional


class NewsService:
    """Handles news fetching and formatting."""

    def __init__(self):
        self.api_key = os.getenv("NEWS_API_KEY", "demo_mode")
        self.base_url = "https://newsapi.org/v2"
        self.is_configured = self.api_key and self.api_key != "demo_mode"

    def get_news(self, topic: str = "general", count: int = 5) -> Dict[str, Any]:
        """
        Get latest news articles.
        
        Args:
            topic: News topic/category or search query
            count: Number of articles to return
            
        Returns:
            Dict with news data
        """
        if not self.is_configured:
            return self._demo_news(topic)

        try:
            # Use top-headlines for categories, everything for search
            categories = ["general", "technology", "science", "business", 
                         "health", "sports", "entertainment"]
            
            if topic.lower() in categories:
                params = {
                    "category": topic.lower(),
                    "country": "in",
                    "pageSize": count,
                    "apiKey": self.api_key
                }
                url = f"{self.base_url}/top-headlines"
            else:
                params = {
                    "q": topic,
                    "pageSize": count,
                    "sortBy": "publishedAt",
                    "language": "en",
                    "apiKey": self.api_key
                }
                url = f"{self.base_url}/everything"

            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                articles = []
                for article in data.get("articles", [])[:count]:
                    articles.append({
                        "title": article.get("title", "No Title"),
                        "description": article.get("description", "No description available"),
                        "source": article.get("source", {}).get("name", "Unknown"),
                        "url": article.get("url", ""),
                        "image": article.get("urlToImage", ""),
                        "published": article.get("publishedAt", ""),
                    })
                return {"success": True, "articles": articles, "topic": topic}
            else:
                return {"success": False, "error": f"Could not fetch news (Status: {response.status_code})"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}

    def format_news(self, data: Dict[str, Any]) -> str:
        """Format news data into a readable string."""
        if not data.get("success"):
            return f"⚠️ {data.get('error', 'News data unavailable')}"

        articles = data.get("articles", [])
        if not articles:
            return "📰 No news articles found for this topic."

        result = f"📰 **Latest News — {data.get('topic', 'General').title()}**\n\n"
        for i, article in enumerate(articles, 1):
            result += (
                f"**{i}. {article['title']}**\n"
                f"   📌 {article['source']}\n"
                f"   {article['description'][:120] + '...' if len(article.get('description', '')) > 120 else article.get('description', '')}\n\n"
            )

        if data.get("demo"):
            result += "\n_📌 Demo data. Add your NewsAPI key for real news._"

        return result

    def _demo_news(self, topic: str) -> Dict[str, Any]:
        """Demo news data when API key is not configured."""
        demo_articles = [
            {
                "title": "AI Revolution: New Breakthroughs in Language Models",
                "description": "Researchers have made significant advances in AI language models, promising more natural human-computer interactions.",
                "source": "TechCrunch",
                "url": "https://techcrunch.com",
                "image": "",
                "published": "2026-05-09"
            },
            {
                "title": "India's Tech Sector Sees Record Growth in 2026",
                "description": "The Indian technology sector has reported unprecedented growth, with startups leading innovation across multiple domains.",
                "source": "Economic Times",
                "url": "https://economictimes.com",
                "image": "",
                "published": "2026-05-09"
            },
            {
                "title": "SpaceX Successfully Launches New Satellite Constellation",
                "description": "SpaceX has launched another batch of satellites, expanding global internet coverage and connectivity.",
                "source": "Space.com",
                "url": "https://space.com",
                "image": "",
                "published": "2026-05-08"
            },
            {
                "title": "New Android Features Coming This Summer",
                "description": "Google announces exciting new features for Android, including enhanced AI integration and improved privacy controls.",
                "source": "The Verge",
                "url": "https://theverge.com",
                "image": "",
                "published": "2026-05-08"
            },
            {
                "title": "Climate Tech Startups Receive Billion-Dollar Funding",
                "description": "Climate technology startups have collectively raised over $1 billion in funding, driving sustainable innovation.",
                "source": "Bloomberg",
                "url": "https://bloomberg.com",
                "image": "",
                "published": "2026-05-07"
            }
        ]
        return {"success": True, "articles": demo_articles, "topic": topic, "demo": True}
