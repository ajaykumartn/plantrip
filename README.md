# Travel Planning Agent - Lab 12 Submission

An AI-powered travel planning application built with Streamlit and LangChain that helps users plan comprehensive trips using real-time data.

## Lab Requirements Compliance

This project fulfills all requirements for **Lab 12 - Agent Development using MCP and Cursor AI**:

### ✅ Framework & Technologies
- **Framework**: LangChain for agent orchestration
- **LLM Engine**: Google Gemini (with LLaMA3 support via Ollama)
- **UX**: Streamlit for interactive web interface
- **Architecture**: MCP (Multi-Component Prompting) agent architecture

### ✅ Tools/APIs Integrated
- **Weather API**: OpenWeather API for current weather and forecasts
- **Flight API**: Mock implementation (ready for Skyscanner integration)
- **Hotel API**: Mock implementation (ready for Booking.com integration)
- **Places API**: Google Places API support (with mock fallback)

### ✅ Sample Prompts Supported
1. "Plan a 3-day trip to Tokyo in May" ✓
2. "Plan a 2-day trip to Udaipur in May" ✓

### ✅ Expected Output Components
The agent provides comprehensive trip plans including:
1. **Cultural & Historical Significance** - 1 paragraph about the destination
2. **Current Weather** - Real-time weather data
3. **Weather Forecast** - Forecast during trip dates
4. **Travel Dates** - Clear display of trip dates
5. **Flight Options** - Multiple flight options with prices
6. **Hotel Options** - Hotel recommendations with ratings and prices
7. **Trip Plan** - Detailed day-wise itinerary with attractions

## Features

- 🤖 **AI-Powered Planning**: Uses Google Gemini or LLaMA3 for intelligent trip planning
- 🌤️ **Real-Time Weather**: Fetches current weather and forecasts using OpenWeather API
- ✈️ **Flight Options**: Displays flight options (with mock data or Skyscanner integration)
- 🏨 **Hotel Recommendations**: Shows hotel options with prices and ratings
- 📍 **Places Discovery**: Finds attractions and places of interest
- 📅 **Day-wise Itinerary**: Generates detailed day-by-day trip plans
- 🏛️ **Cultural Context**: Provides historical and cultural information about destinations

## Architecture

The application follows **MCP (Multi-Component Prompting)** agent architecture:

- **Agent Layer**: LangChain agent orchestrates the planning process
- **Tool Layer**: Specialized tools for weather, flights, hotels, and places
- **LLM Layer**: Google Gemini or LLaMA3 for reasoning and content generation
- **UI Layer**: Streamlit for interactive user interface

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd AgentAI
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   
   Create a `.env` file in the root directory:
   ```env
   # Required for Gemini
   GOOGLE_API_KEY=your_google_api_key_here
   
   # Optional - for real weather data
   OPENWEATHER_API_KEY=your_openweather_api_key_here
   
   # Optional - for real places data
   GOOGLE_PLACES_API_KEY=your_google_places_api_key_here
   ```

   Or set them in your system environment variables.

4. **For LLaMA3 (Optional)**:
   
   If you want to use LLaMA3 instead of Gemini, install Ollama:
   ```bash
   # Visit https://ollama.ai for installation instructions
   ollama pull llama3
   ```

## Getting API Keys

### Google API Key (Required for Gemini)
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy and set it as `GOOGLE_API_KEY`

### OpenWeather API Key (Optional)
1. Sign up at [OpenWeather](https://openweathermap.org/api)
2. Get your free API key
3. Set it as `OPENWEATHER_API_KEY`

### Google Places API Key (Optional)
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable Places API
3. Create an API key
4. Set it as `GOOGLE_PLACES_API_KEY`

## Usage

1. **Run the Streamlit application**:
   ```bash
   streamlit run app.py
   ```

2. **Open your browser**:
   - The app will automatically open at `http://localhost:8501`

3. **Plan your trip**:
   - Enter a trip request like: "Plan a 3-day trip to Tokyo in May"
   - Click "Plan My Trip"
   - Wait for the agent to generate your itinerary

## Example Prompts

- "Plan a 3-day trip to Tokyo in May"
- "I want to visit Paris for 5 days in June"
- "Plan a 4-day vacation to Bangkok in July"
- "Help me plan a 2-day trip to Singapore in August"

## Project Structure

```
AgentAI/
├── app.py              # Streamlit UI application
├── agent.py            # LangChain agent logic
├── tools.py            # API integrations and tools
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## How It Works

1. **User Input**: User provides a trip request
2. **Information Extraction**: Agent extracts destination, dates, duration
3. **Tool Execution**: Agent uses tools to fetch:
   - Weather data
   - Flight options
   - Hotel recommendations
   - Places of interest
4. **Itinerary Generation**: LLM combines all information into a comprehensive plan
5. **Output**: Formatted trip plan with all details

## Features Breakdown

### Weather Tool
- Fetches current weather conditions
- Provides 5-day forecast
- Falls back to mock data if API key not set

### Flight Tool
- Currently uses mock data
- Can be integrated with Skyscanner API
- Shows multiple flight options with prices

### Hotel Tool
- Currently uses mock data
- Can be integrated with Booking.com API
- Displays hotels with ratings and amenities

### Places Tool
- Fetches tourist attractions and places of interest
- Falls back to mock data if API key not set
- Can be integrated with Google Places API

## Troubleshooting

### "GOOGLE_API_KEY not found" Error
- Make sure you've set the `GOOGLE_API_KEY` environment variable
- Or create a `.env` file with the key

### Agent Not Responding
- Check your internet connection
- Verify API keys are correct
- Check the terminal for error messages

### Mock Data Being Used
- This is normal if API keys are not set
- Set the appropriate API keys for real data

## Future Enhancements

- [ ] Integrate Skyscanner API for real flight data
- [ ] Integrate Booking.com API for real hotel data
- [ ] Add budget planning features
- [ ] Support for multiple travelers
- [ ] Export to PDF functionality
- [ ] Integration with calendar apps
- [ ] Multi-language support

---

## Lab 12 Submission Details

### Project URL
GitHub Repository: [Add your repository URL here]

### Screenshots

#### 1. Application Interface
![Application Interface](screenshots/app_interface.png)

#### 2. Tokyo Trip Plan (3 days in May)
![Tokyo Trip](screenshots/tokyo_trip.png)

#### 3. Udaipur Trip Plan (2 days in May)
![Udaipur Trip](screenshots/udaipur_trip.png)

#### 4. Weather & Flight Information
![Weather and Flights](screenshots/weather_flights.png)

#### 5. Hotel Recommendations
![Hotels](screenshots/hotels.png)

#### 6. Day-wise Itinerary
![Itinerary](screenshots/itinerary.png)

### How to Take Screenshots

1. Run the application: `streamlit run app.py`
2. Test with "Plan a 3-day trip to Tokyo in May"
3. Take screenshots of the complete output
4. Test with "Plan a 2-day trip to Udaipur in May"
5. Take screenshots of the complete output
6. Save screenshots in a `screenshots` folder

### Submission Checklist

- [x] Streamlit UX implemented
- [x] LangChain framework integrated
- [x] Google Gemini LLM configured
- [x] Weather API integrated (OpenWeather)
- [x] Flight API implemented (mock with real API ready)
- [x] Hotel API implemented (mock with real API ready)
- [x] Places API integrated (Google Places with mock fallback)
- [x] Cultural & historical paragraph generation
- [x] Current weather display
- [x] Weather forecast for trip dates
- [x] Travel dates clearly shown
- [x] Flight options displayed
- [x] Hotel recommendations provided
- [x] Day-wise trip plan generated
- [x] Tokyo example working
- [x] Udaipur example working
- [x] README documentation complete
- [ ] Screenshots captured
- [ ] GitHub repository URL added

## License

This project is open source and available under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
