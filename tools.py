"""
Travel Planning Agent Tools
Implements various tools for fetching travel-related data
"""

import os
import json
from typing import Optional, Dict, List, Any, Type
from datetime import datetime, timedelta
import requests
from dotenv import load_dotenv
from langchain.tools import BaseTool
from pydantic import BaseModel, Field

# Load environment variables from .env file
load_dotenv()


class WeatherToolInput(BaseModel):
    """Input schema for WeatherTool"""
    city: str = Field(description="City name for weather information")
    country_code: Optional[str] = Field(default=None, description="Country code (e.g., 'JP' for Japan)")
    start_date: Optional[str] = Field(default=None, description="Start date in YYYY-MM-DD format")
    end_date: Optional[str] = Field(default=None, description="End date in YYYY-MM-DD format")


class WeatherTool(BaseTool):
    """Tool to fetch current weather and forecast using OpenWeather API"""
    name: str = "weather_tool"
    description: str = """
    Fetches current weather and forecast for a city.
    Input should be a city name, optionally with country code and dates.
    Returns current weather conditions and 5-day forecast.
    """
    args_schema: Type[BaseModel] = WeatherToolInput

    def _run(self, city: str, country_code: Optional[str] = None, 
             start_date: Optional[str] = None, end_date: Optional[str] = None) -> str:
        """Execute the weather tool"""
        try:
            api_key = os.getenv("OPENWEATHER_API_KEY", "")
            base_url = "https://api.openweathermap.org/data/2.5"
            
            if not api_key:
                return self._mock_weather(city, start_date, end_date)
            
            # Build location query
            location = f"{city},{country_code}" if country_code else city
            
            # Get current weather
            current_url = f"{base_url}/weather"
            current_params = {
                "q": location,
                "appid": api_key,
                "units": "metric"
            }
            
            current_response = requests.get(current_url, params=current_params, timeout=10)
            
            if current_response.status_code != 200:
                return self._mock_weather(city, start_date, end_date)
            
            current_data = current_response.json()
            
            # Get forecast
            forecast_url = f"{base_url}/forecast"
            forecast_params = {
                "q": location,
                "appid": api_key,
                "units": "metric"
            }
            
            forecast_response = requests.get(forecast_url, params=forecast_params, timeout=10)
            forecast_data = forecast_response.json() if forecast_response.status_code == 200 else None
            
            # Format response
            result = {
                "current": {
                    "temperature": current_data["main"]["temp"],
                    "feels_like": current_data["main"]["feels_like"],
                    "humidity": current_data["main"]["humidity"],
                    "description": current_data["weather"][0]["description"],
                    "wind_speed": current_data.get("wind", {}).get("speed", 0)
                },
                "forecast": []
            }
            
            if forecast_data and "list" in forecast_data:
                for item in forecast_data["list"][:5]:  # Next 5 forecasts
                    result["forecast"].append({
                        "datetime": item["dt_txt"],
                        "temperature": item["main"]["temp"],
                        "description": item["weather"][0]["description"],
                        "humidity": item["main"]["humidity"]
                    })
            
            return json.dumps(result, indent=2)
            
        except Exception as e:
            return self._mock_weather(city, start_date, end_date)
    
    def _mock_weather(self, city: str, start_date: Optional[str] = None, 
                     end_date: Optional[str] = None) -> str:
        """Mock weather data when API is unavailable"""
        result = {
            "current": {
                "temperature": 22,
                "feels_like": 24,
                "humidity": 65,
                "description": "partly cloudy",
                "wind_speed": 3.5
            },
            "forecast": [
                {"datetime": "2024-05-15 12:00:00", "temperature": 23, "description": "sunny", "humidity": 60},
                {"datetime": "2024-05-16 12:00:00", "temperature": 25, "description": "clear sky", "humidity": 55},
                {"datetime": "2024-05-17 12:00:00", "temperature": 24, "description": "partly cloudy", "humidity": 62}
            ]
        }
        return json.dumps(result, indent=2)


class FlightToolInput(BaseModel):
    """Input schema for FlightTool"""
    origin: str = Field(description="Origin city/code (e.g., 'New York' or 'NYC')")
    destination: str = Field(description="Destination city/code (e.g., 'Tokyo' or 'NRT')")
    departure_date: str = Field(description="Departure date in YYYY-MM-DD format")
    return_date: Optional[str] = Field(default=None, description="Return date in YYYY-MM-DD format (optional)")


class FlightTool(BaseTool):
    """Tool to fetch flight options (mock implementation)"""
    name: str = "flight_tool"
    description: str = """
    Fetches flight options between two cities.
    Input should include origin, destination, and departure date.
    Returns available flight options with prices and times.
    """
    args_schema: Type[BaseModel] = FlightToolInput

    def _run(self, origin: str, destination: str, departure_date: str, 
             return_date: Optional[str] = None) -> str:
        """Execute the flight tool"""
        try:
            # Mock flight data - In production, integrate with Skyscanner API
            flights = [
                {
                    "airline": "Japan Airlines",
                    "flight_number": "JL61",
                    "departure_time": "10:30",
                    "arrival_time": "14:45",
                    "duration": "12h 15m",
                    "price": 850,
                    "currency": "USD",
                    "stops": 0
                },
                {
                    "airline": "ANA",
                    "flight_number": "NH5",
                    "departure_time": "14:20",
                    "arrival_time": "18:30",
                    "duration": "11h 10m",
                    "price": 920,
                    "currency": "USD",
                    "stops": 0
                },
                {
                    "airline": "United Airlines",
                    "flight_number": "UA881",
                    "departure_time": "08:15",
                    "arrival_time": "13:20",
                    "duration": "13h 5m",
                    "price": 780,
                    "currency": "USD",
                    "stops": 1
                }
            ]
            
            if return_date:
                return_flights = [
                    {
                        "airline": "Japan Airlines",
                        "flight_number": "JL62",
                        "departure_time": "16:00",
                        "arrival_time": "12:30",
                        "duration": "11h 30m",
                        "price": 850,
                        "currency": "USD",
                        "stops": 0
                    }
                ]
                result = {
                    "outbound": flights,
                    "return": return_flights,
                    "total_price_range": {"min": 1560, "max": 1840, "currency": "USD"}
                }
            else:
                result = {
                    "flights": flights,
                    "price_range": {"min": 780, "max": 920, "currency": "USD"}
                }
            
            return json.dumps(result, indent=2)
            
        except Exception as e:
            return json.dumps({"error": str(e), "note": "Mock data returned due to error"})


class HotelToolInput(BaseModel):
    """Input schema for HotelTool"""
    city: str = Field(description="City name for hotel search")
    check_in: str = Field(description="Check-in date in YYYY-MM-DD format")
    check_out: str = Field(description="Check-out date in YYYY-MM-DD format")
    guests: Optional[int] = Field(default=2, description="Number of guests")


class HotelTool(BaseTool):
    """Tool to fetch hotel options (mock implementation)"""
    name: str = "hotel_tool"
    description: str = """
    Fetches hotel options in a city.
    Input should include city, check-in date, check-out date, and number of guests.
    Returns available hotels with prices and ratings.
    """
    args_schema: Type[BaseModel] = HotelToolInput

    def _run(self, city: str, check_in: str, check_out: str, guests: int = 2) -> str:
        """Execute the hotel tool"""
        try:
            # Calculate nights
            nights = (datetime.strptime(check_out, "%Y-%m-%d") - 
                     datetime.strptime(check_in, "%Y-%m-%d")).days
            
            # City-specific hotel data
            city_hotels = {
                "tokyo": [
                    {"name": "Park Hyatt Tokyo", "rating": 4.8, "price_per_night": 450,
                     "location": "Shinjuku", "amenities": ["WiFi", "Spa", "Restaurant", "Gym"]},
                    {"name": "The Ritz-Carlton Tokyo", "rating": 4.9, "price_per_night": 520,
                     "location": "Roppongi", "amenities": ["WiFi", "Pool", "Spa", "Restaurant", "Gym"]},
                    {"name": "Shibuya Excel Hotel Tokyu", "rating": 4.3, "price_per_night": 180,
                     "location": "Shibuya", "amenities": ["WiFi", "Restaurant"]},
                    {"name": "Hotel Gracery Shinjuku", "rating": 4.2, "price_per_night": 150,
                     "location": "Shinjuku", "amenities": ["WiFi", "Restaurant", "Concierge"]}
                ],
                "paris": [
                    {"name": "Le Meurice", "rating": 4.9, "price_per_night": 650,
                     "location": "1st Arrondissement", "amenities": ["WiFi", "Spa", "Restaurant", "Gym", "Concierge"]},
                    {"name": "Hotel Plaza Athénée", "rating": 4.8, "price_per_night": 720,
                     "location": "8th Arrondissement", "amenities": ["WiFi", "Pool", "Spa", "Restaurant", "Gym"]},
                    {"name": "Hotel Le Bristol", "rating": 4.9, "price_per_night": 680,
                     "location": "8th Arrondissement", "amenities": ["WiFi", "Spa", "Restaurant", "Gym", "Pool"]},
                    {"name": "Pullman Paris Tour Eiffel", "rating": 4.4, "price_per_night": 280,
                     "location": "15th Arrondissement", "amenities": ["WiFi", "Restaurant", "Gym"]},
                    {"name": "Hotel Eiffel Turenne", "rating": 4.2, "price_per_night": 180,
                     "location": "7th Arrondissement", "amenities": ["WiFi", "Breakfast"]}
                ],
                "udaipur": [
                    {"name": "Taj Lake Palace", "rating": 4.9, "price_per_night": 450,
                     "location": "Lake Pichola", "amenities": ["WiFi", "Spa", "Restaurant", "Pool", "Boat Service"]},
                    {"name": "The Oberoi Udaivilas", "rating": 4.9, "price_per_night": 520,
                     "location": "Lake Pichola", "amenities": ["WiFi", "Spa", "Restaurant", "Pool", "Gym"]},
                    {"name": "Trident Udaipur", "rating": 4.5, "price_per_night": 180,
                     "location": "Haridasji Ki Magri", "amenities": ["WiFi", "Pool", "Restaurant"]},
                    {"name": "Hotel Lakend", "rating": 4.2, "price_per_night": 120,
                     "location": "Near City Palace", "amenities": ["WiFi", "Restaurant", "Rooftop"]}
                ]
            }
            
            city_lower = city.lower()
            hotels_data = city_hotels.get(city_lower, city_hotels["tokyo"])
            
            # Add calculated fields
            hotels = []
            for hotel in hotels_data:
                hotel_copy = hotel.copy()
                hotel_copy["currency"] = "USD"
                hotel_copy["total_price"] = hotel["price_per_night"] * nights
                hotel_copy["nights"] = nights
                hotels.append(hotel_copy)
            
            result = {
                "hotels": hotels,
                "price_range": {
                    "min": min(h["total_price"] for h in hotels),
                    "max": max(h["total_price"] for h in hotels),
                    "currency": "USD"
                },
                "check_in": check_in,
                "check_out": check_out,
                "nights": nights
            }
            
            return json.dumps(result, indent=2)
            
        except Exception as e:
            return json.dumps({"error": str(e), "note": "Mock data returned due to error"})


class PlacesToolInput(BaseModel):
    """Input schema for PlacesTool"""
    city: str = Field(description="City name to search for places")
    place_type: Optional[str] = Field(default="tourist_attraction", 
                                     description="Type of place (e.g., 'tourist_attraction', 'restaurant', 'museum')")
    max_results: Optional[int] = Field(default=10, description="Maximum number of results")


class PlacesTool(BaseTool):
    """Tool to fetch places of interest using Google Places API"""
    name: str = "places_tool"
    description: str = """
    Fetches popular places, attractions, restaurants in a city.
    Input should include city name and optionally place type.
    Returns list of places with descriptions and ratings.
    """
    args_schema: Type[BaseModel] = PlacesToolInput

    def _run(self, city: str, place_type: str = "tourist_attraction", 
             max_results: int = 10) -> str:
        """Execute the places tool"""
        try:
            api_key = os.getenv("GOOGLE_PLACES_API_KEY", "")
            
            if not api_key:
                return self._mock_places(city, place_type)
            
            # In production, use Google Places API
            # For now, return mock data
            return self._mock_places(city, place_type)
            
        except Exception as e:
            return self._mock_places(city, place_type)
    
    def _mock_places(self, city: str, place_type: str) -> str:
        """Mock places data when API is unavailable"""
        # City-specific mock data
        city_places = {
            "tokyo": [
                {"name": "Senso-ji Temple", "type": "temple", "rating": 4.5, 
                 "description": "Tokyo's oldest temple, dating back to 628 AD"},
                {"name": "Tokyo Skytree", "type": "observation_tower", "rating": 4.6,
                 "description": "World's tallest tower at 634 meters"},
                {"name": "Shibuya Crossing", "type": "landmark", "rating": 4.4,
                 "description": "World's busiest pedestrian crossing"},
                {"name": "Tsukiji Outer Market", "type": "market", "rating": 4.3,
                 "description": "Famous fish market with fresh seafood and street food"},
                {"name": "Meiji Shrine", "type": "shrine", "rating": 4.7,
                 "description": "Dedicated to Emperor Meiji and Empress Shoken"},
                {"name": "Tokyo National Museum", "type": "museum", "rating": 4.5,
                 "description": "Japan's oldest and largest museum"},
                {"name": "Harajuku", "type": "neighborhood", "rating": 4.3,
                 "description": "Fashion and youth culture district"},
                {"name": "Imperial Palace", "type": "palace", "rating": 4.4,
                 "description": "Residence of the Emperor of Japan"}
            ],
            "paris": [
                {"name": "Eiffel Tower", "type": "landmark", "rating": 4.7,
                 "description": "Iconic iron lattice tower, symbol of Paris"},
                {"name": "Louvre Museum", "type": "museum", "rating": 4.8,
                 "description": "World's largest art museum, home to the Mona Lisa"},
                {"name": "Notre-Dame Cathedral", "type": "cathedral", "rating": 4.6,
                 "description": "Medieval Catholic cathedral with Gothic architecture"},
                {"name": "Arc de Triomphe", "type": "monument", "rating": 4.6,
                 "description": "Iconic monument honoring French soldiers"},
                {"name": "Champs-Élysées", "type": "avenue", "rating": 4.5,
                 "description": "Famous avenue with shops, cafes, and theaters"},
                {"name": "Sacré-Cœur", "type": "basilica", "rating": 4.7,
                 "description": "White-domed basilica on Montmartre hill"},
                {"name": "Versailles Palace", "type": "palace", "rating": 4.8,
                 "description": "Opulent royal palace with stunning gardens"},
                {"name": "Musée d'Orsay", "type": "museum", "rating": 4.7,
                 "description": "Museum featuring Impressionist masterpieces"}
            ],
            "udaipur": [
                {"name": "City Palace", "type": "palace", "rating": 4.7,
                 "description": "Magnificent palace complex overlooking Lake Pichola"},
                {"name": "Lake Pichola", "type": "lake", "rating": 4.6,
                 "description": "Artificial freshwater lake with stunning sunset views"},
                {"name": "Jag Mandir", "type": "palace", "rating": 4.5,
                 "description": "Island palace on Lake Pichola, also known as Lake Garden Palace"},
                {"name": "Jagdish Temple", "type": "temple", "rating": 4.4,
                 "description": "Large Hindu temple in the middle of Udaipur"},
                {"name": "Saheliyon Ki Bari", "type": "garden", "rating": 4.3,
                 "description": "Historic garden with fountains, kiosks, marble elephants"},
                {"name": "Fateh Sagar Lake", "type": "lake", "rating": 4.5,
                 "description": "Artificial lake with three islands and boat rides"},
                {"name": "Bagore Ki Haveli", "type": "museum", "rating": 4.4,
                 "description": "Historic haveli with museum and cultural performances"},
                {"name": "Monsoon Palace", "type": "palace", "rating": 4.3,
                 "description": "Hilltop palace offering panoramic views of the city"}
            ],
            "jaipur": [
                {"name": "Hawa Mahal", "type": "palace", "rating": 4.5,
                 "description": "Palace of Winds with 953 small windows"},
                {"name": "Amber Fort", "type": "fort", "rating": 4.7,
                 "description": "Magnificent fort with stunning architecture"},
                {"name": "City Palace", "type": "palace", "rating": 4.6,
                 "description": "Royal residence with museums and courtyards"},
                {"name": "Jantar Mantar", "type": "observatory", "rating": 4.4,
                 "description": "UNESCO World Heritage astronomical observatory"}
            ],
            "default": [
                {"name": "City Center", "type": "landmark", "rating": 4.0,
                 "description": "Main city center area"},
                {"name": "Local Museum", "type": "museum", "rating": 4.2,
                 "description": "City's main museum"},
                {"name": "Historic District", "type": "neighborhood", "rating": 4.3,
                 "description": "Historic city district"}
            ]
        }
        
        city_lower = city.lower()
        places = city_places.get(city_lower, city_places["default"])
        
        result = {
            "city": city,
            "places": places[:8]
        }
        
        return json.dumps(result, indent=2)


def get_all_tools() -> List[BaseTool]:
    """Returns a list of all available tools"""
    return [
        WeatherTool(),
        FlightTool(),
        HotelTool(),
        PlacesTool()
    ]
