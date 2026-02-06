"""
Streamlit Travel Planning Agent Application
Main UI for the travel planning agent
"""

import streamlit as st
import os
from dotenv import load_dotenv
from simple_agent import create_simple_agent

# Load environment variables from .env file
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI Travel Planner",
    page_icon="✈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern dark mode UI
st.markdown("""
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main container - Dark background */
    .main {
        background: #0f172a;
        padding: 2rem;
    }
    
    /* Streamlit default backgrounds */
    .stApp {
        background: #0f172a;
    }
    
    /* All text to light color */
    .stApp, .stMarkdown, p, span, label {
        color: #e2e8f0 !important;
    }
    
    /* Header */
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.5rem;
        letter-spacing: -1px;
    }
    
    .sub-header {
        font-size: 1.1rem;
        color: #94a3b8;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 400;
    }
    
    /* Buttons */
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: 600;
        padding: 0.75rem 1.5rem;
        border-radius: 12px;
        border: none;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        transition: all 0.3s ease;
        font-size: 1rem;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
    }
    
    /* Text input and textarea */
    .stTextArea textarea, .stTextInput input {
        background: #1e293b !important;
        border-radius: 12px;
        border: 2px solid #334155 !important;
        padding: 1rem;
        font-size: 1rem;
        color: #e2e8f0 !important;
        transition: all 0.3s ease;
    }
    
    .stTextArea textarea:focus, .stTextInput input:focus {
        border-color: #667eea !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.2) !important;
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #1e293b !important;
    }
    
    section[data-testid="stSidebar"] .stMarkdown {
        color: #e2e8f0 !important;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: #1e293b !important;
        border-radius: 10px;
        font-weight: 600;
        color: #e2e8f0 !important;
        border: 1px solid #334155;
    }
    
    .streamlit-expanderContent {
        background: #1e293b !important;
        border: 1px solid #334155;
        border-top: none;
    }
    
    /* Success/Error messages */
    .stSuccess {
        background: #064e3b !important;
        color: #6ee7b7 !important;
        border-radius: 10px;
        padding: 1rem;
        border: 1px solid #065f46;
    }
    
    .stError {
        background: #7f1d1d !important;
        color: #fca5a5 !important;
        border-radius: 10px;
        padding: 1rem;
        border: 1px solid #991b1b;
    }
    
    .stWarning {
        background: #78350f !important;
        color: #fcd34d !important;
        border-radius: 10px;
        padding: 1rem;
        border: 1px solid #92400e;
    }
    
    .stInfo {
        background: #1e3a8a !important;
        color: #93c5fd !important;
        border-radius: 10px;
        padding: 1rem;
        border: 1px solid #1e40af;
    }
    
    /* Info card */
    .info-card {
        background: #1e293b;
        padding: 1.5rem;
        border-radius: 15px;
        border: 1px solid #334155;
        border-left: 4px solid #667eea;
        margin: 1rem 0;
    }
    
    /* Trip plan output */
    .trip-output {
        background: #1e293b;
        padding: 2rem;
        border-radius: 15px;
        border: 1px solid #334155;
        margin-top: 2rem;
    }
    
    /* Example prompts */
    .example-prompt {
        background: #1e293b;
        border: 2px solid #334155;
        border-radius: 10px;
        padding: 0.75rem;
        margin: 0.5rem 0;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .example-prompt:hover {
        border-color: #667eea;
        background: #334155;
    }
    
    /* Status indicators */
    .status-active {
        color: #10b981;
        font-weight: 600;
    }
    
    .status-inactive {
        color: #ef4444;
        font-weight: 600;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Divider */
    hr {
        margin: 2rem 0;
        border: none;
        border-top: 2px solid #334155;
    }
    
    /* Download button */
    .stDownloadButton>button {
        background: #1e293b !important;
        border: 2px solid #667eea !important;
        color: #667eea !important;
    }
    
    .stDownloadButton>button:hover {
        background: #667eea !important;
        color: white !important;
    }
    
    /* Markdown in dark mode */
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, 
    .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {
        color: #e2e8f0 !important;
    }
    
    /* Code blocks */
    code {
        background: #1e293b !important;
        color: #e2e8f0 !important;
        padding: 0.2rem 0.4rem;
        border-radius: 4px;
    }
    
    /* Spinner */
    .stSpinner > div {
        border-top-color: #667eea !important;
    }
    </style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables"""
    if "agent" not in st.session_state:
        st.session_state.agent = None
    if "trip_plan" not in st.session_state:
        st.session_state.trip_plan = None
    if "messages" not in st.session_state:
        st.session_state.messages = []


def check_api_keys():
    """Check if required API keys are set"""
    groq_key = os.getenv("GROQ_API_KEY", "")
    openweather_key = os.getenv("OPENWEATHER_API_KEY", "")
    
    return {
        "groq": bool(groq_key),
        "openweather": bool(openweather_key)
    }


def main():
    """Main application function"""
    initialize_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">AI Travel Planner</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Plan your perfect trip with AI-powered recommendations</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("### ⚙ Configuration")
        
        # API Keys Status
        st.markdown("#### API Status")
        api_keys = check_api_keys()
        
        if api_keys["groq"]:
            st.markdown('<p class="status-active">● Groq API - Active</p>', unsafe_allow_html=True)
        else:
            st.markdown('<p class="status-inactive">● Groq API - Inactive</p>', unsafe_allow_html=True)
        
        if api_keys["openweather"]:
            st.markdown('<p class="status-active">● Weather API - Active</p>', unsafe_allow_html=True)
        else:
            st.markdown('<p class="status-inactive">● Weather API - Using Mock Data</p>', unsafe_allow_html=True)
        
        st.divider()
        
        # API Keys Configuration
        with st.expander("🔑 Configure API Keys"):
            groq_key_input = st.text_input(
                "Groq API Key",
                value=os.getenv("GROQ_API_KEY", ""),
                type="password",
                help="Get your key from https://console.groq.com"
            )
            
            openweather_key_input = st.text_input(
                "OpenWeather API Key (Optional)",
                value=os.getenv("OPENWEATHER_API_KEY", ""),
                type="password",
                help="Get your key from https://openweathermap.org/api"
            )
            
            if st.button("💾 Save Keys"):
                if groq_key_input:
                    os.environ["GROQ_API_KEY"] = groq_key_input
                if openweather_key_input:
                    os.environ["OPENWEATHER_API_KEY"] = openweather_key_input
                
                try:
                    env_content = f"""GROQ_API_KEY={groq_key_input}
OPENWEATHER_API_KEY={openweather_key_input}
GOOGLE_PLACES_API_KEY={os.getenv("GOOGLE_PLACES_API_KEY", "")}
FLIGHT_API_KEY={os.getenv("FLIGHT_API_KEY", "")}
"""
                    with open(".env", "w") as f:
                        f.write(env_content)
                    st.success("✓ Keys saved successfully!")
                    st.rerun()
                except Exception as e:
                    st.warning(f"Keys saved for this session only: {e}")
        
        st.divider()
        
        # Instructions
        st.markdown("#### 📖 How to Use")
        st.markdown("""
        1. Enter your trip details in the text area
        2. Click "Plan My Trip" button
        3. Wait for AI to generate your itinerary
        4. Download or share your trip plan
        """)
        
        st.divider()
        
        # Example prompts
        st.markdown("#### 💡 Example Prompts")
        examples = [
            "Plan a 3-day trip to Tokyo in May",
            "Plan a 2-day trip to Udaipur in May",
            "Plan a 5-day trip to Paris in June",
            "Plan a 4-day trip to Bangkok in July"
        ]
        
        for prompt in examples:
            if st.button(prompt, key=f"ex_{prompt}"):
                st.session_state.example_prompt = prompt
                st.rerun()
        
        st.divider()
        
        # About
        st.markdown("#### ℹ About")
        st.markdown("""
        **Technology Stack:**
        - LangChain Framework
        - Groq LLaMA AI
        - Real-time Weather API
        - MCP Architecture
        """)
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 🗺 Plan Your Trip")
        
        # Text input for trip planning
        default_prompt = st.session_state.get("example_prompt", "")
        user_input = st.text_area(
            "Describe your trip",
            value=default_prompt,
            height=120,
            placeholder="Example: Plan a 3-day trip to Tokyo in May",
            help="Include destination, duration, and travel dates"
        )
        
        # Action buttons
        col_btn1, col_btn2 = st.columns([1, 1])
        with col_btn1:
            plan_button = st.button("🚀 Plan My Trip", type="primary")
        with col_btn2:
            clear_button = st.button("🗑 Clear")
        
        if clear_button:
            st.session_state.trip_plan = None
            st.session_state.messages = []
            st.session_state.example_prompt = ""
            st.rerun()
        
        # Initialize agent if needed
        if plan_button and user_input:
            if not api_keys["groq"]:
                st.error("⚠ Groq API Key is required. Please configure it in the sidebar.")
            else:
                with st.spinner("✈ Planning your trip... This may take a minute."):
                    try:
                        if st.session_state.agent is None:
                            st.session_state.agent = create_simple_agent()
                    except Exception as e:
                        st.error(f"Error initializing agent: {str(e)}")
                        st.stop()
                
                # Generate trip plan
                with st.spinner("🌍 Generating your personalized itinerary..."):
                    try:
                        trip_plan = st.session_state.agent.plan_trip(user_input)
                        st.session_state.trip_plan = trip_plan
                        st.session_state.messages.append({
                            "role": "user",
                            "content": user_input
                        })
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": trip_plan
                        })
                    except Exception as e:
                        st.error(f"Error planning trip: {str(e)}")
        
        # Display trip plan
        if st.session_state.trip_plan:
            st.divider()
            st.markdown("### 📋 Your Trip Plan")
            
            # Display in expandable sections
            with st.expander("📄 View Full Trip Plan", expanded=True):
                st.markdown(st.session_state.trip_plan)
            
            # Download button
            st.download_button(
                label="💾 Download Trip Plan",
                data=st.session_state.trip_plan,
                file_name="trip_plan.txt",
                mime="text/plain"
            )
    
    with col2:
        st.markdown("### 💬 Recent Requests")
        
        # Display chat messages
        if st.session_state.messages:
            for i, message in enumerate(reversed(st.session_state.messages[-6:])):
                if message["role"] == "user":
                    st.markdown(f"""
                    <div class="info-card">
                        <strong>Request:</strong><br>
                        {message["content"][:100]}...
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.info("No recent requests. Start planning your trip!")


if __name__ == "__main__":
    main()
