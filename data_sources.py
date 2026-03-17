"""
Multi-source data integration for KHEIRIAITrades
Integrates: Alpaca, Finnhub, Coinbase, Polygon.io, NewsAPI, Twitter
"""

import os
import requests
from typing import Dict, List, Optional
from datetime import datetime, timedelta

class DataSources:
    def __init__(self):
        self.alpaca_key = os.getenv("ALPACA_API_KEY")
        self.finnhub_key = os.getenv("FINNHUB_API_KEY")
        self.polygon_key = os.getenv("POLYGON_API_KEY")
        self.newsapi_key = os.getenv("NEWSAPI_API_KEY")
        self.twitter_bearer = os.getenv("TWITTER_BEARER_TOKEN")
        self.coinbase_key = os.getenv("COINBASE_API_KEY")
        
    async def get_stock_price(self, symbol: str) -> Optional[Dict]:
        """Get real-time stock price from Alpaca"""
        try:
            headers = {"APCA-API-KEY-ID": self.alpaca_key}
            url = f"https://data.alpaca.markets/v2/stocks/{symbol}/latest"
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Error fetching stock price from Alpaca: {e}")
        return None
    
    async def get_crypto_price(self, symbol: str) -> Optional[Dict]:
        """Get real-time crypto price from Coinbase"""
        try:
            url = f"https://api.coinbase.com/v2/prices/{symbol}-USD/spot"
            response = requests.get(url)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Error fetching crypto price from Coinbase: {e}")
        return None
    
    async def get_market_data(self, symbol: str) -> Optional[Dict]:
        """Get comprehensive market data from Polygon.io"""
        try:
            url = f"https://api.polygon.io/v3/quotes/latest?ticker={symbol}&apikey={self.polygon_key}"
            response = requests.get(url)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Error fetching market data from Polygon: {e}")
        return None
    
    async def get_news_sentiment(self, symbol: str) -> Optional[Dict]:
        """Get news sentiment from Finnhub and NewsAPI"""
        try:
            # Finnhub
            finnhub_url = f"https://finnhub.io/api/v1/news?symbol={symbol}&token={self.finnhub_key}"
            finnhub_response = requests.get(finnhub_url)
            
            # NewsAPI
            newsapi_url = f"https://newsapi.org/v2/everything?q={symbol}&sortBy=publishedAt&language=en&apiKey={self.newsapi_key}"
            newsapi_response = requests.get(newsapi_url)
            
            return {
                "finnhub": finnhub_response.json() if finnhub_response.status_code == 200 else None,
                "newsapi": newsapi_response.json() if newsapi_response.status_code == 200 else None
            }
        except Exception as e:
            print(f"Error fetching news sentiment: {e}")
        return None
    
    async def get_social_sentiment(self, symbol: str) -> Optional[Dict]:
        """Get social sentiment from Twitter"""
        try:
            headers = {"Authorization": f"Bearer {self.twitter_bearer}"}
            query = f"#{symbol} OR ${symbol} -is:retweet"
            url = f"https://api.twitter.com/2/tweets/search/recent?query={query}&max_results=100&tweet.fields=public_metrics,created_at"
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Error fetching social sentiment from Twitter: {e}")
        return None
    
    async def get_all_data(self, symbol: str) -> Dict:
        """Get all available data for a symbol from all 6 sources"""
        return {
            "symbol": symbol,
            "timestamp": datetime.now().isoformat(),
            "stock_price": await self.get_stock_price(symbol),
            "crypto_price": await self.get_crypto_price(symbol),
            "market_data": await self.get_market_data(symbol),
            "news_sentiment": await self.get_news_sentiment(symbol),
            "social_sentiment": await self.get_social_sentiment(symbol)
        }

# Initialize data sources
data_sources = DataSources()
