import openai
from typing import Dict
import urllib.parse
import re

class TravelPlanner:
    def __init__(self, api_key: str):
        self.client = openai.AsyncOpenAI(api_key=api_key)

    async def generate_itinerary(self, city: str, travelers: str, interests: str) -> Dict[str, str]:
        prompt = f"""
        You are a travel expert. Create a 2-day itinerary for {city}.
        Travelers: {travelers}
        Interests: {interests}

        Format the output as follows:
        1. Start with the detailed itinerary.
        2. At the very end, include the route for Google Maps enclosed in [ROUTE] tags.

        Example:
        ...detailed itinerary text...
        [ROUTE]Colosseum/Pantheon/Trastevere[/ROUTE]
        """

        response = await self.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a concise travel assistant. Provide logical, time-efficient routes."},
                {"role": "user", "content": prompt}
            ]
        )

        content = response.choices[0].message.content

        # Robust extraction using regex
        route_match = re.search(r"\[ROUTE\](.*?)\[/ROUTE\]", content, re.DOTALL)
        if route_match:
            locations_part = route_match.group(1).strip()
            # Clean up the itinerary text to remove the tag part
            itinerary_text = content.replace(route_match.group(0), "").strip()
        else:
             locations_part = city
             itinerary_text = content

        maps_url = self.generate_maps_url(locations_part)

        return {
            "itinerary": itinerary_text,
            "maps_url": maps_url
        }

    def generate_maps_url(self, locations_string: str) -> str:
        base_url = "https://www.google.com/maps/dir/"
        # Split by / and quote each part, then rejoin
        parts = [urllib.parse.quote_plus(p.strip()) for p in locations_string.split("/") if p.strip()]
        return f"{base_url}{'/'.join(parts)}"
