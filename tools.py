
from langchain_community.tools.tavily_search import TavilySearchResults

def get_travel_tools(tavily_api_key: str):
    """
    Returns a list of tools for the agent to use.
    Includes Tavily for searching live travel data.
    """
    search_tool = TavilySearchResults(
        max_results=5,
        tavily_api_key=tavily_api_key,
        description=(
            "A search engine optimized for comprehensive, accurate, and trusted results. "
            "Useful for when you need to answer questions about current events, "
            "travel prices, weather, and local activities."
        )
    )
    return [search_tool]