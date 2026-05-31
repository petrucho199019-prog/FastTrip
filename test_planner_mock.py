import asyncio
from planner import TravelPlanner
import unittest
from unittest.mock import MagicMock, AsyncMock

class TestTravelPlanner(unittest.TestCase):
    def setUp(self):
        self.planner = TravelPlanner(api_key="fake_key")

    def test_generate_maps_url(self):
        locations = "Colosseum/Pantheon/Trastevere"
        # quote_plus turns spaces into +
        expected_url = "https://www.google.com/maps/dir/Colosseum/Pantheon/Trastevere"
        url = self.planner.generate_maps_url(locations)
        self.assertEqual(url, expected_url)

    def test_generate_maps_url_with_spaces(self):
        locations = "The Colosseum / Vatican Museums"
        # Each part is stripped then quote_plus'd
        # "The Colosseum" -> "The+Colosseum"
        # "Vatican Museums" -> "Vatican+Museums"
        expected_url = "https://www.google.com/maps/dir/The+Colosseum/Vatican+Museums"
        url = self.planner.generate_maps_url(locations)
        self.assertEqual(url, expected_url)

    def test_regex_extraction(self):
        # We need to test the extraction logic in generate_itinerary but it's async and calls OpenAI
        # We can test it by mocking the client
        pass

async def test_async_extraction():
    planner = TravelPlanner(api_key="fake_key")
    mock_response = MagicMock()
    mock_response.choices = [MagicMock(message=MagicMock(content="Here is your plan:\n[ROUTE]A/B/C[/ROUTE]\nEnjoy!"))]

    planner.client.chat.completions.create = AsyncMock(return_value=mock_response)

    result = await planner.generate_itinerary("Rome", "Solo", "Food")
    assert result['maps_url'] == "https://www.google.com/maps/dir/A/B/C"
    assert "[ROUTE]" not in result['itinerary']
    print("Async extraction test passed!")

if __name__ == "__main__":
    # Run sync tests
    suite = unittest.TestLoader().loadTestsFromTestCase(TestTravelPlanner)
    unittest.TextTestRunner().run(suite)

    # Run async test
    asyncio.run(test_async_extraction())
