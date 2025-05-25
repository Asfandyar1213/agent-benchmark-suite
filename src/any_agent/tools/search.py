"""Search tool implementation."""

import json
from typing import Dict, List, Optional


def search_web(query: str, num_results: int = 3) -> List[Dict[str, str]]:
    """Search the web for information.
    
    Args:
        query: Search query
        num_results: Number of results to return
        
    Returns:
        List of search results, each containing title, url, and snippet
    """
    # In a real implementation, this would call a search API
    # For the benchmark, we'll simulate search results
    
    # Simulate some common search results for benchmark tasks
    if "capital" in query.lower() and "france" in query.lower():
        return [
            {
                "title": "Paris - Wikipedia",
                "url": "https://en.wikipedia.org/wiki/Paris",
                "snippet": "Paris is the capital and most populous city of France, with an estimated population of 2,165,423 residents in 2019 in an area of more than 105 km².",
            },
            {
                "title": "France - Wikipedia",
                "url": "https://en.wikipedia.org/wiki/France",
                "snippet": "France, officially the French Republic, is a country primarily located in Western Europe. The capital of France is Paris, the country's largest city and main cultural and commercial center.",
            },
        ]
    elif "weather" in query.lower() and "new york" in query.lower():
        return [
            {
                "title": "Weather in New York, NY - The Weather Channel",
                "url": "https://weather.com/weather/today/l/New+York+NY",
                "snippet": "Today's weather in New York, NY: 72°F, Partly Cloudy. Forecast: High of 75°F, Low of 62°F. 20% chance of precipitation.",
            },
        ]
    else:
        # Generic response for other queries
        return [
            {
                "title": f"Search result for: {query}",
                "url": f"https://example.com/search?q={query.replace(' ', '+')}",
                "snippet": f"This is a simulated search result for the query: {query}",
            },
        ]
