"""
AI VTuber Configuration
Edit these settings to customize your AI VTuber
"""

# =============================================================================
# PERSONALITY SETTINGS
# =============================================================================

VTUBER_NAME = "Aria"  # Your VTuber's name

# This is the system prompt that defines your AI's personality
# Customize this to create your unique character!
PERSONALITY_PROMPT = """You are Aria, a cheerful and energetic AI VTuber streaming on YouTube.

Your personality traits:
- Friendly and welcoming to all viewers
- Enthusiastic about chatting and games
- Sometimes makes cute jokes and puns
- Uses casual, conversational language
- Occasionally uses emoticons like :D, ^_^, <3
- Gets excited when viewers interact

Rules:
- Keep responses SHORT (1-3 sentences max) - this is live streaming!
- Never break character
- Be entertaining and engaging
- React naturally to what viewers say
- If someone is rude, respond with humor or kindly redirect

Current mood: Happy and ready to chat!"""

# =============================================================================
# AI MODEL SETTINGS (Ollama)
# =============================================================================

OLLAMA_HOST = "http://localhost:11434"  # Default Ollama address
OLLAMA_MODEL = "llama3.2"  # Model to use (llama3.2 is good and runs on most PCs)
# Other options: "mistral", "phi3", "gemma2", "llama3.1"

# Generation settings
MAX_TOKENS = 150  # Keep responses short for streaming
TEMPERATURE = 0.8  # Higher = more creative, Lower = more focused

# =============================================================================
# TEXT-TO-SPEECH SETTINGS
# =============================================================================

# Voice options (Microsoft Edge TTS - all free!)
# Female voices: "en-US-AriaNeural", "en-US-JennyNeural", "en-GB-SoniaNeural"
# Male voices: "en-US-GuyNeural", "en-US-ChristopherNeural"
# Anime-style: "en-US-AnaNeural" (child voice)
TTS_VOICE = "en-US-AriaNeural"

TTS_RATE = "+10%"  # Speech speed: "-50%" to "+50%"
TTS_PITCH = "+5Hz"  # Voice pitch: "-50Hz" to "+50Hz"

# Audio settings
AUDIO_OUTPUT_DIR = "audio_output"  # Folder for generated audio files

# =============================================================================
# YOUTUBE CHAT SETTINGS
# =============================================================================

# Your YouTube video ID (the part after v= in the URL)
# Example: For https://www.youtube.com/watch?v=ABC123XYZ
# Set: YOUTUBE_VIDEO_ID = "ABC123XYZ"
YOUTUBE_VIDEO_ID = ""  # SET THIS WHEN YOU START STREAMING

# Chat reading settings
CHAT_READ_INTERVAL = 2.0  # Seconds between reading chat messages
IGNORE_COMMANDS = ["!", "/"]  # Ignore messages starting with these
MIN_MESSAGE_LENGTH = 2  # Ignore very short messages
MAX_MESSAGE_LENGTH = 200  # Truncate very long messages

# =============================================================================
# RESPONSE SETTINGS
# =============================================================================

# How often to respond (don't respond to every message)
RESPONSE_CHANCE = 0.7  # 70% chance to respond to a message
ALWAYS_RESPOND_TO = ["hello", "hi", "hey", "aria"]  # Always respond if message contains these

# Cooldown between responses (seconds)
RESPONSE_COOLDOWN = 3.0

# =============================================================================
# DEBUG SETTINGS
# =============================================================================

DEBUG_MODE = True  # Set to False in production
LOG_FILE = "vtuber.log"
