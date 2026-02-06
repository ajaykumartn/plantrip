"""
Simplified Travel Planning Agent - Direct approach without LangChain agent loops
"""

import os
from datetime import datetime, timedelta
import re
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from tools import WeatherTool, FlightTool, HotelTool, PlacesTool
import json

load_dotenv()


class SimpleTravelAgent:
    """Simplified travel planning agent with direct tool calls"""
    
    def __init__(self):
        """Initialize the agent"""
        api_key = os.getenv("GROQ_API_KEY", "")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found")
        
        self.llm = ChatGroq(
            model="llama-3.1-8b-instant",
            temperature=0.7,
            groq_api_key=api_key
        )
        
        self.weather_tool = WeatherTool()
        self.flight_tool = FlightTool()
        self.hotel_tool = HotelTool()
        self.places_tool = PlacesTool()
    
    def extract_trip_info(self, user_input: str):
        """Extract trip information from user input"""
        info = {
            "destination": None,
            "days": 3,
            "month": None,
            "year": datetime.now().year
        }
        
        # Extract days
        days_match = re.search(r'(\d+)\s*day', user_input.lower())
        if days_match:
            info["days"] = int(days_match.group(1))
        
        # Extract month
        months = {
            'january': 1, 'february': 2, 'march': 3, 'april': 4,
            'may': 5, 'june': 6, 'july': 7, 'august': 8,
            'september': 9, 'october': 10, 'november': 11, 'december': 12
        }
        for month_name, month_num in months.items():
            if month_name in user_input.lower():
                info["month"] = month_num
                break
        
        # Extract destination
        cities = ['tokyo', 'paris', 'london', 'bangkok', 'singapore', 
                  'udaipur', 'jaipur', 'delhi', 'mumbai']
        for city in cities:
            if city in user_input.lower():
                info["destination"] = city.title()
                break
        
        if not info["destination"]:
            to_match = re.search(r'to\s+([A-Z][a-z]+)', user_input)
            if to_match:
                info["destination"] = to_match.group(1)
        
        return info
    
    def calculate_dates(self, days: int, month: int, year: int):
        """Calculate travel dates"""
        start_date = datetime(year, month, 1)
        if start_date < datetime.now():
            start_date = datetime.now() + timedelta(days=30)
        
        end_date = start_date + timedelta(days=days - 1)
        
        return {
            "start_date": start_date.strftime("%Y-%m-%d"),
            "end_date": end_date.strftime("%Y-%m-%d"),
            "check_in": start_date.strftime("%Y-%m-%d"),
            "check_out": end_date.strftime("%Y-%m-%d")
        }
    
    def plan_trip(self, user_input: str) -> str:
        """Plan a trip based on user input"""
        try:
            # Extract info
            trip_info = self.extract_trip_info(user_input)
            destination = trip_info.get('destination', 'Bangkok')
            days = trip_info.get('days', 3)
            month = trip_info.get('month', 5)
            year = trip_info.get('year', datetime.now().year)
            
            dates = self.calculate_dates(days, month, year)
            
            # Get cultural paragraph from LLM
            cultural_prompt = f"Write a detailed paragraph (100-150 words) about the cultural and historical significance of {destination}. Include key historical facts, cultural heritage, and what makes it special."
            cultural_response = self.llm.invoke(cultural_prompt)
            cultural_text = cultural_response.content
            
            # Call tools directly
            weather_data = self.weather_tool._run(destination, start_date=dates['start_date'], end_date=dates['end_date'])
            weather = json.loads(weather_data)
            
            flight_data = self.flight_tool._run("Delhi", destination, dates['start_date'], dates['end_date'])
            flights = json.loads(flight_data)
            
            hotel_data = self.hotel_tool._run(destination, dates['check_in'], dates['check_out'], 2)
            hotels = json.loads(hotel_data)
            
            places_data = self.places_tool._run(destination, "tourist_attraction", 10)
            places = json.loads(places_data)
            
            # Generate itinerary with LLM
            itinerary_prompt = f"""Create a detailed {days}-day itinerary for {destination} using these attractions:
{json.dumps(places['places'], indent=2)}

Format each day as:
Day X: [Date]
Morning (9:00 AM - 12:00 PM): [Activity at Place]
Afternoon (12:00 PM - 5:00 PM): [Activity at Place]
Evening (5:00 PM - 9:00 PM): [Activity at Place]

Be specific and include the actual place names from the list."""
            
            itinerary_response = self.llm.invoke(itinerary_prompt)
            itinerary_text = itinerary_response.content
            
            # Format final output
            output = f"""**CULTURAL & HISTORICAL SIGNIFICANCE**

{cultural_text}

**CURRENT WEATHER & FORECAST**

Current Weather in {destination}:
- Temperature: {weather['current']['temperature']}°C
- Feels Like: {weather['current']['feels_like']}°C
- Conditions: {weather['current']['description']}
- Humidity: {weather['current']['humidity']}%
- Wind Speed: {weather['current']['wind_speed']} m/s

5-Day Forecast:
"""
            for forecast in weather['forecast'][:5]:
                output += f"- {forecast['datetime']}: {forecast['temperature']}°C, {forecast['description']}\n"
            
            output += f"""
**TRAVEL DATES**

Travel Dates: {dates['start_date']} to {dates['end_date']}
Check-in: {dates['check_in']}
Check-out: {dates['check_out']}
Duration: {days} days

**FLIGHT OPTIONS**

"""
            if 'outbound' in flights:
                output += "Outbound Flights:\n"
                for i, flight in enumerate(flights['outbound'][:3], 1):
                    output += f"{i}. {flight['airline']} ({flight['flight_number']})\n"
                    output += f"   Departure: {flight['departure_time']} | Arrival: {flight['arrival_time']}\n"
                    output += f"   Duration: {flight['duration']} | Stops: {flight['stops']}\n"
                    output += f"   Price: ${flight['price']} {flight['currency']}\n\n"
            
            output += "\n**HOTEL RECOMMENDATIONS**\n\n"
            for i, hotel in enumerate(hotels['hotels'][:4], 1):
                output += f"{i}. {hotel['name']} - Rating: {hotel['rating']}/5\n"
                output += f"   Location: {hotel['location']}\n"
                output += f"   Price: ${hotel['price_per_night']}/night (Total: ${hotel['total_price']} for {hotel['nights']} nights)\n"
                output += f"   Amenities: {', '.join(hotel['amenities'])}\n\n"
            
            output += f"\n**DAY-WISE ITINERARY**\n\n{itinerary_text}\n"
            
            return output
            
        except Exception as e:
            return f"Error planning trip: {str(e)}"


def create_simple_agent():
    """Create a simple travel agent"""
    return SimpleTravelAgent()
