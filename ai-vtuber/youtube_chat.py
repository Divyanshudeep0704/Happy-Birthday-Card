"""
YouTube Chat Reader Module
Reads live chat messages from YouTube streams
"""

import asyncio
from typing import Optional, Callable, List
from dataclasses import dataclass
from datetime import datetime
import pytchat
from config import (
    YOUTUBE_VIDEO_ID,
    CHAT_READ_INTERVAL,
    IGNORE_COMMANDS,
    MIN_MESSAGE_LENGTH,
    MAX_MESSAGE_LENGTH,
    DEBUG_MODE
)


@dataclass
class ChatMessage:
    """Represents a chat message"""
    author: str
    message: str
    timestamp: datetime
    is_owner: bool = False
    is_moderator: bool = False
    is_member: bool = False


class YouTubeChatReader:
    def __init__(self, video_id: str = None):
        self.video_id = video_id or YOUTUBE_VIDEO_ID
        self.chat: Optional[pytchat.LiveChat] = None
        self.is_running = False
        self.message_callback: Optional[Callable] = None
        self.processed_messages: set = set()  # Track processed message IDs
        
    def set_video_id(self, video_id: str):
        """Set or update the video ID"""
        self.video_id = video_id
        if DEBUG_MODE:
            print(f"[Chat] Video ID set to: {video_id}")
    
    async def connect(self) -> bool:
        """Connect to YouTube live chat"""
        if not self.video_id:
            print("[Chat] Error: No video ID set!")
            print("[Chat] Set YOUTUBE_VIDEO_ID in config.py or call set_video_id()")
            return False
        
        try:
            self.chat = pytchat.create(video_id=self.video_id)
            
            if self.chat.is_alive():
                self.is_running = True
                if DEBUG_MODE:
                    print(f"[Chat] Connected to live chat for video: {self.video_id}")
                return True
            else:
                print("[Chat] Failed to connect - stream may not be live")
                return False
                
        except Exception as e:
            print(f"[Chat] Connection error: {e}")
            return False
    
    def on_message(self, callback: Callable):
        """Set callback function for new messages"""
        self.message_callback = callback
    
    async def start_reading(self):
        """Start reading chat messages"""
        if not self.chat or not self.is_running:
            print("[Chat] Not connected. Call connect() first.")
            return
        
        if DEBUG_MODE:
            print("[Chat] Started reading messages...")
        
        while self.is_running and self.chat.is_alive():
            try:
                # Get chat data
                chat_data = self.chat.get()
                
                for item in chat_data.items:
                    # Skip if already processed
                    msg_id = f"{item.author.name}:{item.message}:{item.datetime}"
                    if msg_id in self.processed_messages:
                        continue
                    self.processed_messages.add(msg_id)
                    
                    # Filter message
                    if not self._should_process(item.message):
                        continue
                    
                    # Create message object
                    chat_msg = ChatMessage(
                        author=item.author.name,
                        message=self._clean_message(item.message),
                        timestamp=datetime.now(),
                        is_owner=item.author.isOwner if hasattr(item.author, 'isOwner') else False,
                        is_moderator=item.author.isModerator if hasattr(item.author, 'isModerator') else False,
                        is_member=item.author.isChatMember if hasattr(item.author, 'isChatMember') else False
                    )
                    
                    if DEBUG_MODE:
                        print(f"[Chat] {chat_msg.author}: {chat_msg.message}")
                    
                    # Call the callback if set
                    if self.message_callback:
                        await self.message_callback(chat_msg)
                
                # Wait before next read
                await asyncio.sleep(CHAT_READ_INTERVAL)
                
            except Exception as e:
                print(f"[Chat] Error reading messages: {e}")
                await asyncio.sleep(1)
        
        if DEBUG_MODE:
            print("[Chat] Stopped reading (stream ended or disconnected)")
    
    def _should_process(self, message: str) -> bool:
        """Check if message should be processed"""
        # Check length
        if len(message) < MIN_MESSAGE_LENGTH:
            return False
        
        # Check for command prefixes
        for prefix in IGNORE_COMMANDS:
            if message.startswith(prefix):
                return False
        
        return True
    
    def _clean_message(self, message: str) -> str:
        """Clean up message text"""
        # Truncate if too long
        if len(message) > MAX_MESSAGE_LENGTH:
            message = message[:MAX_MESSAGE_LENGTH] + "..."
        
        # Remove excessive whitespace
        message = " ".join(message.split())
        
        return message
    
    def stop(self):
        """Stop reading chat"""
        self.is_running = False
        if self.chat:
            try:
                self.chat.terminate()
            except:
                pass
        if DEBUG_MODE:
            print("[Chat] Stopped")
    
    def get_video_url(self) -> str:
        """Get the full YouTube URL"""
        return f"https://www.youtube.com/watch?v={self.video_id}"


class MockChatReader:
    """Mock chat reader for testing without a live stream"""
    
    def __init__(self):
        self.is_running = False
        self.message_callback: Optional[Callable] = None
        self.test_messages = [
            ("Alice", "Hello! First time here!"),
            ("Bob", "Love your streams!"),
            ("Charlie", "How are you doing today?"),
            ("Diana", "Can you say hi to me?"),
            ("Eve", "What games do you like?"),
            ("Frank", "You're so cute!"),
            ("Grace", "Where are you from?"),
            ("Henry", "Do a funny dance!"),
            ("Ivy", "Happy to be here!"),
            ("Jack", "Tell us a joke please!"),
        ]
        self.message_index = 0
    
    async def connect(self) -> bool:
        self.is_running = True
        print("[MockChat] Connected (test mode)")
        return True
    
    def on_message(self, callback: Callable):
        self.message_callback = callback
    
    async def start_reading(self):
        print("[MockChat] Starting test messages...")
        
        while self.is_running:
            # Send a test message
            author, message = self.test_messages[self.message_index]
            self.message_index = (self.message_index + 1) % len(self.test_messages)
            
            chat_msg = ChatMessage(
                author=author,
                message=message,
                timestamp=datetime.now()
            )
            
            print(f"[MockChat] {chat_msg.author}: {chat_msg.message}")
            
            if self.message_callback:
                await self.message_callback(chat_msg)
            
            # Wait 5-10 seconds between messages
            await asyncio.sleep(7)
    
    def stop(self):
        self.is_running = False
        print("[MockChat] Stopped")


# Test function
async def test_chat():
    print("Testing Mock Chat Reader...")
    
    chat = MockChatReader()
    
    async def handle_message(msg: ChatMessage):
        print(f"Received: [{msg.author}] {msg.message}")
    
    chat.on_message(handle_message)
    
    if await chat.connect():
        # Run for 30 seconds
        read_task = asyncio.create_task(chat.start_reading())
        await asyncio.sleep(30)
        chat.stop()
        await read_task


if __name__ == "__main__":
    asyncio.run(test_chat())
