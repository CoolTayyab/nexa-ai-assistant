import os
import requests
import logging
from dotenv import load_dotenv
from livekit.agents import function_tool
from datetime import datetime

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@function_tool
async def google_search(query: str) -> str:
    logger.info(f"Query प्राप्त हुई।: {query}")

    api_key = os.getenv("SERPAPI_KEY")

    if not api_key:
        logger.error("SERPAPI_KEY missing है।")
        return "Environment variables में SERPAPI_KEY missing है।"

    url = "https://serpapi.com/search"
    params = {
        "engine": "google",
        "q": query,
        "api_key": api_key,
        "num": 3
    }

    logger.info("SerpAPI को request भेजी जा रही है...")
    response = requests.get(url, params=params)

    if response.status_code != 200:
        logger.error(f"SerpAPI में error आया: {response.status_code} - {response.text}")
        return f"Search API में error आया: {response.status_code} - {response.text}"

    data = response.json()
    results = data.get("organic_results", [])

    if not results:
        logger.info("कोई results नहीं मिले।")
        return "कोई results नहीं मिले।"

    formatted = ""
    logger.info("Search results:")
    for i, item in enumerate(results[:3], start=1):
        title = item.get("title", "No title")
        link = item.get("link", "No link")
        snippet = item.get("snippet", "")
        formatted += f"{i}. {title}\n{link}\n{snippet}\n\n"
        logger.info(f"{i}. {title}\n{link}\n{snippet}\n")

    return formatted.strip()

@function_tool
async def get_current_datetime() -> str:
    return datetime.now().isoformat()