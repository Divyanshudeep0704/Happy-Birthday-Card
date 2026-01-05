"""
AI VTuber Main Orchestrator
Brings together AI, TTS, and Chat components
"""

import asyncio
import random
import signal
import sys
import time
from typing import Optional

from ai_brain import AIBrain
from tts_engine import TTSEngine
from youtube_chat import YouTubeChatReader, MockChatReader, ChatMessage
from config import (
    VTUBER_NAME,
    YOUTUBE_VIDEO_ID,
    RESPONSE_CHANCE,
    ALWAYS_RESPOND_TO,
    RESPONSE_COOLDOWN,
    DEBUG_MODE
)


class AIVTuber:
    def __init__(self, use_mock_chat: bool = False):
        self.brain = AIBrain()
        self.tts = TTSEngine()
        self.chat = MockChatReader() if use_mock_chat else YouTubeChatReader()
        
        self.is_running = False
        self.last_response_time = 0
        self.message_queue: asyncio.Queue = asyncio.Queue()
        
        print(f"""
╔══════════════════════════════════════════════════════════╗
║                    AI VTuber System                      ║
║                                                          ║
║  Character: {VTUBER_NAME:<43} ║
║  Mode: {'TEST (Mock Chat)' if use_mock_chat else 'LIVE (YouTube Chat)':<47} ║
╚══════════════════════════════════════════════════════════╝
        """)
    
    async def initialize(self) -> bool:
        """Initialize all components"""
        print("\n[System] Initializing components...")
        
        # Check AI connection
        print("[System] Checking Ollama connection...")
        if not await self.brain.check_connection():
            print("\n❌ ERROR: Cannot connect to Ollama!")
            print("Please make sure Ollama is running:")
            print("  1. Install Ollama from https://ollama.ai")
            print("  2. Run: ollama serve")
            print("  3. Pull a model: ollama pull llama3.2")
            return False
        print("✓ Ollama connected!")
        
        # Connect to chat
        print("[System] Connecting to chat...")
        if await self.chat.connect():
            print("✓ Chat connected!")
        else:
            print("❌ Failed to connect to chat")
            return False
        
        print("\n✓ All systems ready!\n")
        return True
    
    async def start(self):
        """Start the AI VTuber"""
        if not await self.initialize():
            return
        
        self.is_running = True
        
        # Set up message handler
        self.chat.on_message(self._on_chat_message)
        
        # Start greeting
        await self._say_greeting()
        
        # Start tasks
        tasks = [
            asyncio.create_task(self.chat.start_reading()),
            asyncio.create_task(self._process_message_queue()),
        ]
        
        print(f"[{VTUBER_NAME}] Now live! Listening for chat messages...\n")
        print("-" * 50)
        
        try:
            await asyncio.gather(*tasks)
        except asyncio.CancelledError:
            pass
        finally:
            await self.shutdown()
    
    async def _on_chat_message(self, message: ChatMessage):
        """Handle incoming chat message"""
        # Check if we should respond
        if self._should_respond(message):
            await self.message_queue.put(message)
    
    def _should_respond(self, message: ChatMessage) -> bool:
        """Decide whether to respond to a message"""
        msg_lower = message.message.lower()
        
        # Always respond to certain keywords
        for keyword in ALWAYS_RESPOND_TO:
            if keyword.lower() in msg_lower:
                return True
        
        # Always respond to moderators/members
        if message.is_moderator or message.is_member:
            return True
        
        # Random chance for other messages
        return random.random() < RESPONSE_CHANCE
    
    async def _process_message_queue(self):
        """Process messages from the queue"""
        while self.is_running:
            try:
                # Get message from queue
                message = await asyncio.wait_for(
                    self.message_queue.get(),
                    timeout=1.0
                )
                
                # Check cooldown
                current_time = time.time()
                if current_time - self.last_response_time < RESPONSE_COOLDOWN:
                    wait_time = RESPONSE_COOLDOWN - (current_time - self.last_response_time)
                    await asyncio.sleep(wait_time)
                
                # Generate and speak response
                await self._respond_to_message(message)
                self.last_response_time = time.time()
                
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                print(f"[System] Error processing message: {e}")
    
    async def _respond_to_message(self, message: ChatMessage):
        """Generate and speak a response to a message"""
        print(f"\n💬 {message.author}: {message.message}")
        
        # Generate AI response
        response = await self.brain.generate_response(
            message.author,
            message.message
        )
        
        if response:
            print(f"🤖 {VTUBER_NAME}: {response}")
            
            # Speak the response
            await self.tts.speak(response)
        else:
            print(f"[System] Failed to generate response")
    
    async def _say_greeting(self):
        """Say opening greeting"""
        greetings = [
            f"Hello everyone! Welcome to the stream! I'm {VTUBER_NAME}, nice to meet you all!",
            f"Hey hey! {VTUBER_NAME} here! Thanks for joining today's stream!",
            f"Hi friends! It's {VTUBER_NAME}! So excited to chat with you all today!",
        ]
        
        greeting = random.choice(greetings)
        print(f"🎙️ {VTUBER_NAME}: {greeting}\n")
        await self.tts.speak(greeting)
    
    async def shutdown(self):
        """Clean shutdown"""
        print("\n[System] Shutting down...")
        self.is_running = False
        
        # Say goodbye
        goodbye = f"Thanks for watching everyone! This was so much fun! See you next time!"
        print(f"🎙️ {VTUBER_NAME}: {goodbye}")
        await self.tts.speak(goodbye)
        
        # Cleanup
        self.chat.stop()
        self.tts.cleanup()
        
        print("[System] Goodbye! 👋")


def handle_exit(signum, frame):
    """Handle Ctrl+C"""
    print("\n\n[System] Received shutdown signal...")
    sys.exit(0)


async def main():
    """Main entry point"""
    # Handle Ctrl+C
    signal.signal(signal.SIGINT, handle_exit)
    signal.signal(signal.SIGTERM, handle_exit)
    
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║           🎭 AI VTuber Starter Kit 🎭                     ║
    ║                                                           ║
    ║  Commands:                                                ║
    ║    python main.py          - Test mode (mock chat)        ║
    ║    python main.py live     - Live mode (YouTube chat)     ║
    ║    python main.py --help   - Show help                    ║
    ║                                                           ║
    ║  Press Ctrl+C to stop                                     ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    # Parse arguments
    use_mock = True  # Default to test mode
    
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        if arg == "live":
            use_mock = False
            if not YOUTUBE_VIDEO_ID:
                print("❌ ERROR: No YouTube video ID set!")
                print("Edit config.py and set YOUTUBE_VIDEO_ID to your stream's video ID")
                print("Example: YOUTUBE_VIDEO_ID = 'dQw4w9WgXcQ'")
                return
        elif arg in ["--help", "-h", "help"]:
            print("Usage: python main.py [mode]")
            print("")
            print("Modes:")
            print("  (none)   Run in test mode with simulated chat")
            print("  live     Run in live mode connected to YouTube")
            print("")
            print("Before running live mode:")
            print("  1. Start your YouTube stream")
            print("  2. Copy the video ID from the URL")
            print("  3. Set YOUTUBE_VIDEO_ID in config.py")
            return
    
    # Create and start VTuber
    vtuber = AIVTuber(use_mock_chat=use_mock)
    await vtuber.start()


if __name__ == "__main__":
    asyncio.run(main())
