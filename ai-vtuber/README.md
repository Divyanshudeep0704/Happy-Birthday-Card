# 🎭 AI VTuber Starter Kit

Create your own AI-powered VTuber for YouTube streaming! This kit provides the backend brains for an AI character that can read chat, respond intelligently, and speak with text-to-speech.

## 🌟 Features

- 🧠 **AI Brain** - Powered by local LLM (Ollama) for free, private AI responses
- 🎙️ **Text-to-Speech** - High-quality voices using Microsoft Edge TTS (free!)
- 💬 **YouTube Chat** - Real-time chat reading from your live streams
- 🎭 **Customizable Personality** - Define your character's unique traits
- 🆓 **100% Free** - No API costs, runs entirely on your computer

## 📋 Requirements

### Hardware
- **Minimum**: 8GB RAM, any modern CPU
- **Recommended**: 16GB RAM, GPU with 6GB+ VRAM for faster AI responses

### Software
- Python 3.9 or higher
- Ollama (for AI)
- VRoid Studio (for 3D avatar - optional)
- VSeeFace (for avatar animation - optional)
- OBS Studio (for streaming)

## 🚀 Quick Start

### Step 1: Install Ollama (AI Engine)

1. Download and install Ollama from: https://ollama.ai
2. Open a terminal and run:
   ```bash
   # Start Ollama service
   ollama serve
   ```
3. In another terminal, pull an AI model:
   ```bash
   # Recommended for most PCs (4GB)
   ollama pull llama3.2
   
   # Lighter alternative (2GB)
   ollama pull phi3
   
   # Better quality if you have GPU (8GB)
   ollama pull llama3.1
   ```

### Step 2: Install Python Dependencies

```bash
# Navigate to the project folder
cd ai-vtuber

# Create virtual environment (recommended)
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configure Your VTuber

Edit `config.py` to customize your AI VTuber:

```python
# Give your VTuber a name
VTUBER_NAME = "Aria"

# Define their personality (be creative!)
PERSONALITY_PROMPT = """You are Aria, a cheerful AI VTuber..."""

# Choose a voice
TTS_VOICE = "en-US-AriaNeural"  # See voice options below
```

### Step 4: Test Mode (No Stream Required)

```bash
python main.py
```

This runs in test mode with simulated chat messages. Perfect for testing!

### Step 5: Live Mode (YouTube Stream)

1. Start your YouTube stream
2. Copy the video ID from the URL (e.g., `https://www.youtube.com/watch?v=ABC123XYZ` → `ABC123XYZ`)
3. Set it in `config.py`:
   ```python
   YOUTUBE_VIDEO_ID = "ABC123XYZ"
   ```
4. Run:
   ```bash
   python main.py live
   ```

## 🎨 Setting Up Your Avatar

### Option 1: VRoid Studio + VSeeFace (Recommended for 3D)

1. **Create Avatar with VRoid Studio** (Free)
   - Download: https://vroid.com/en/studio
   - Create your 3D character
   - Export as `.vrm` file

2. **Animate with VSeeFace** (Free)
   - Download: https://www.vseeface.icu/
   - Load your `.vrm` file
   - Set up face tracking (webcam) or use auto-animation

3. **Add to OBS**
   - In VSeeFace, enable virtual camera or use spout
   - In OBS, add VSeeFace as a source
   - Use chroma key to remove background

### Option 2: Live2D (For 2D Avatars)

1. Get or create a Live2D model
2. Use VTube Studio: https://denchisoft.com/
3. Connect to OBS

## 🎙️ Available TTS Voices

Some popular English voices:

| Voice Name | Gender | Style |
|------------|--------|-------|
| `en-US-AriaNeural` | Female | Friendly, warm |
| `en-US-JennyNeural` | Female | Professional |
| `en-US-AnaNeural` | Female | Young, cute |
| `en-GB-SoniaNeural` | Female | British |
| `en-US-GuyNeural` | Male | Casual |
| `en-US-ChristopherNeural` | Male | Professional |

To see all voices:
```bash
python tts_engine.py
```

## 📺 Streaming Setup with OBS

### Audio Setup

1. **Install VB-Cable** (Virtual Audio Cable)
   - Download: https://vb-audio.com/Cable/
   
2. **Route Audio**
   - Set Python/TTS output to VB-Cable
   - In OBS, add VB-Cable as audio source

### Scene Setup

```
┌─────────────────────────────────────┐
│                                     │
│     ┌─────────────┐                 │
│     │             │                 │
│     │   Avatar    │    Background   │
│     │  (VSeeFace) │                 │
│     │             │                 │
│     └─────────────┘                 │
│                                     │
│  ┌─────────────────────────────┐    │
│  │     Chat Display            │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

## 🛠️ Troubleshooting

### "Cannot connect to Ollama"
- Make sure Ollama is running: `ollama serve`
- Check if model is downloaded: `ollama list`

### "No audio output"
- Check pygame is installed: `pip install pygame`
- Try running `python tts_engine.py` to test TTS

### "Chat not connecting"
- Make sure your stream is LIVE (not just scheduled)
- Check video ID is correct
- Stream must have chat enabled

### "AI responses are slow"
- Try a smaller model: `ollama pull phi3`
- Make sure no other heavy apps are running
- Consider getting a GPU

## 📁 Project Structure

```
ai-vtuber/
├── main.py           # Main orchestrator
├── ai_brain.py       # AI/LLM integration
├── tts_engine.py     # Text-to-speech
├── youtube_chat.py   # Chat reading
├── config.py         # Configuration
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

## 🎯 Tips for Better Streams

1. **Personality is Key** - Spend time crafting a unique personality prompt
2. **Keep it Short** - AI responses should be 1-2 sentences for natural conversation
3. **Interact Often** - Increase `RESPONSE_CHANCE` for more engagement
4. **Test First** - Always test in mock mode before going live
5. **Have Backup** - Know what to do if the AI fails during stream

## 🔮 Future Improvements

Ideas to expand your AI VTuber:

- [ ] Add game integration (play games while chatting)
- [ ] Implement memory/database for remembering viewers
- [ ] Add expressions/emotions to avatar based on sentiment
- [ ] Create custom commands (!dance, !joke, etc.)
- [ ] Add music/sound effects
- [ ] Multi-language support

## 📜 License

This project is open source. Feel free to modify and use it for your streams!

## 🤝 Credits

- [Ollama](https://ollama.ai) - Local LLM runtime
- [Edge-TTS](https://github.com/rany2/edge-tts) - Microsoft Edge TTS
- [pytchat](https://github.com/taizan-hokuto/pytchat) - YouTube chat API
- [VSeeFace](https://www.vseeface.icu/) - Avatar animation
- [VRoid Studio](https://vroid.com/) - Avatar creation

---

**Good luck with your AI VTuber! Have fun streaming! 🎉**
