"""
Travel Planning Agent using LangChain
Implements MCP (Multi-Component Prompting) agent architecture
"""

import os
from typing import Dict, Any, List
from datetime import datetime, timedelta
import re
from dotenv import load_dotenv

from langchain.agents import AgentExecutor, create_structured_chat_agent, AgentType, initialize_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder, PromptTemplate
from langchain.memory import ConversationBufferMemory
from langchain_groq import ChatGroq
from langchain_community.llms import Ollama

from tools import get_all_tools

# Load environment variables from .env file
load_dotenv()


class TravelPlanningAgent:
    """Travel Planning Agent using LangChain with MCP architecture"""
    
    def __init__(self, use_gemini: bool = True):
        """
        Initialize the travel planning agent
        
        Args:
            use_gemini: If True, use Groq, else use LLaMA3 via Ollama
        """
        self.use_gemini = use_gemini
        self.llm = self._initialize_llm()
        self.tools = get_all_tools()
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        self.agent_executor = self._create_agent()
    
    def _initialize_llm(self):
        """Initialize the LLM (Groq or LLaMA3)"""
        if self.use_gemini:
            api_key = os.getenv("GROQ_API_KEY", "")
            if not api_key:
                raise ValueError(
                    "GROQ_API_KEY not found. Please set it in your environment variables."
                )
            
            # Use Groq with smaller, faster model to avoid rate limits
            return ChatGroq(
                model="llama-3.1-8b-instant",
                temperature=0.7,
                groq_api_key=api_key
            )
        else:
            # Use LLaMA3 via Ollama (requires local Ollama installation)
            return Ollama(model="llama3", temperature=0.7)
    
    def _create_agent(self):
        """Create the LangChain agent with structured chat"""
        # System prompt following MCP architecture
        system_prompt = """You are an expert travel planning agent. Your role is to help users plan comprehensive trips.

When a user requests a trip plan, you MUST follow this EXACT structure:

1. **CULTURAL & HISTORICAL SIGNIFICANCE** (Required - 1 paragraph)
   - Write a detailed paragraph about the destination's cultural and historical importance
   - Include key historical facts, cultural heritage, and significance
   - This must be the FIRST section of your response

2. **CURRENT WEATHER & FORECAST** (Required)
   - Use weather_tool ONCE to get current weather conditions
   - Include forecast for the travel period
   - Display temperature, conditions, and recommendations

3. **TRAVEL DATES** (Required)
   - Clearly display the start and end dates
   - Show check-in and check-out dates for hotels
   - Format: "Travel Dates: [Start Date] to [End Date]"

4. **FLIGHT OPTIONS** (Required)
   - Use flight_tool ONCE to find flights
   - Display at least 2-3 flight options with prices
   - Include airline, flight number, times, and duration

5. **HOTEL RECOMMENDATIONS** (Required)
   - Use hotel_tool ONCE to find hotels
   - Display at least 3-4 hotel options with prices and ratings
   - Include location, amenities, and total cost

6. **DAY-WISE ITINERARY** (Required)
   - Use places_tool ONCE to discover attractions
   - Create detailed plan for EACH day
   - Include specific places, activities, and timing
   - Format: "Day 1:", "Day 2:", etc.

CRITICAL RULES:
- Use each tool ONLY ONCE
- After getting tool results, move to the next section
- Do NOT repeat the same tool call
- Provide a complete final answer with all sections
- Format your final answer clearly with headers for each section

Always start with the cultural/historical paragraph before anything else."""

        # Use initialize_agent with better configuration
        agent_executor = initialize_agent(
            tools=self.tools,
            llm=self.llm,
            agent=AgentType.STRUCTURED_CHAT_ZERO_SHOT_REACT_DESCRIPTION,
            memory=self.memory,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=15,
            max_execution_time=120,
            early_stopping_method="generate",
            agent_kwargs={
                "prefix": system_prompt
            }
        )
        
        return agent_executor
    
    def _extract_trip_info(self, user_input: str) -> Dict[str, Any]:
        """
        Extract trip information from user input
        
        Args:
            user_input: User's travel planning request
            
        Returns:
            Dictionary with extracted information
        """
        info = {
            "destination": None,
            "days": None,
            "month": None,
            "year": None,
            "origin": None
        }
        
        # Extract number of days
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
        
        # Extract year (default to current year if not specified)
        year_match = re.search(r'20\d{2}', user_input)
        if year_match:
            info["year"] = int(year_match.group())
        else:
            info["year"] = datetime.now().year
        
        # Extract destination (common cities - expanded list)
        cities = ['tokyo', 'paris', 'london', 'new york', 'bangkok', 
                  'singapore', 'dubai', 'rome', 'barcelona', 'amsterdam',
                  'udaipur', 'jaipur', 'delhi', 'mumbai', 'goa', 'kerala',
                  'agra', 'varanasi', 'jodhpur', 'pushkar']
        for city in cities:
            if city in user_input.lower():
                info["destination"] = city.title()
                break
        
        # If destination not found, try to extract from input
        if not info["destination"]:
            # Look for "to [City]" pattern
            to_match = re.search(r'to\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)', user_input)
            if to_match:
                info["destination"] = to_match.group(1)
            else:
                # Simple extraction - take first capitalized word sequence
                words = user_input.split()
                for i, word in enumerate(words):
                    if len(word) > 2 and word[0].isupper() and word.lower() not in ['plan', 'trip', 'visit', 'help', 'want', 'may', 'june', 'july']:
                        info["destination"] = word
                        break
        
        return info
    
    def _calculate_dates(self, days: int, month: int, year: int) -> Dict[str, str]:
        """
        Calculate travel dates based on trip info
        
        Args:
            days: Number of days for the trip
            month: Travel month
            year: Travel year
            
        Returns:
            Dictionary with start_date, end_date, check_in, check_out
        """
        # Default to first day of month if not specified
        start_date = datetime(year, month, 1)
        
        # Adjust if date is in the past
        if start_date < datetime.now():
            start_date = datetime.now().replace(day=1, month=month, year=year)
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
        """
        Main method to plan a trip based on user input
        
        Args:
            user_input: User's travel planning request
            
        Returns:
            Formatted trip plan as string
        """
        try:
            # Extract trip information
            trip_info = self._extract_trip_info(user_input)
            
            # Calculate dates for the trip
            if trip_info.get('days') and trip_info.get('month'):
                dates = self._calculate_dates(
                    trip_info['days'], 
                    trip_info['month'], 
                    trip_info.get('year', datetime.now().year)
                )
            else:
                # Default dates
                dates = {
                    "start_date": (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"),
                    "end_date": (datetime.now() + timedelta(days=33)).strftime("%Y-%m-%d"),
                    "check_in": (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"),
                    "check_out": (datetime.now() + timedelta(days=33)).strftime("%Y-%m-%d")
                }
            
            destination = trip_info.get('destination', 'specified city')
            days = trip_info.get('days', 3)
            
            # Enhance user input with structured information
            enhanced_input = f"""Plan a {days}-day trip to {destination}.

IMPORTANT INSTRUCTIONS:
1. Start with a cultural and historical paragraph about {destination}
2. Call weather_tool for {destination} ONCE
3. Call flight_tool for flights to {destination} ONCE  
4. Call hotel_tool for {destination} (check-in: {dates['check_in']}, check-out: {dates['check_out']}) ONCE
5. Call places_tool for {destination} ONCE
6. Create a day-by-day itinerary for {days} days

After calling all tools, provide your FINAL ANSWER with all sections formatted clearly.
Do NOT repeat tool calls. Move forward after each tool result."""
            
            # Execute agent with timeout
            result = self.agent_executor.invoke(
                {"input": enhanced_input},
                {"max_execution_time": 120}
            )
            
            output = result.get("output", "Unable to generate trip plan. Please try again.")
            
            # If output is too short, it might be incomplete
            if len(output) < 200:
                return f"Trip plan generated but may be incomplete:\n\n{output}\n\nPlease try again for a more detailed plan."
            
            return output
            
        except Exception as e:
            return f"Error planning trip: {str(e)}\n\nPlease ensure you have set the required API keys (GROQ_API_KEY for Groq)."


def create_agent(use_gemini: bool = True) -> TravelPlanningAgent:
    """
    Factory function to create a travel planning agent
    
    Args:
        use_gemini: If True, use Groq, else use LLaMA3
        
    Returns:
        TravelPlanningAgent instance
    """
    return TravelPlanningAgent(use_gemini=use_gemini)
