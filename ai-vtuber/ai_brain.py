"""
AI Brain Module
Handles communication with Ollama for generating responses
"""

import asyncio
import aiohttp
import json
from typing import Optional, List, Dict
from config import (
    OLLAMA_HOST,
    OLLAMA_MODEL,
    MAX_TOKENS,
    TEMPERATURE,
    PERSONALITY_PROMPT,
    VTUBER_NAME,
    DEBUG_MODE
)


class AIBrain:
    def __init__(self):
        self.host = OLLAMA_HOST
        self.model = OLLAMA_MODEL
        self.conversation_history: List[Dict[str, str]] = []
        self.max_history = 20  # Keep last 20 exchanges for context
        
    async def check_connection(self) -> bool:
        """Check if Ollama is running and accessible"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.host}/api/tags") as response:
                    if response.status == 200:
                        data = await response.json()
                        models = [m["name"] for m in data.get("models", [])]
                        if DEBUG_MODE:
                            print(f"[AI] Connected to Ollama. Available models: {models}")
                        return True
        except Exception as e:
            print(f"[AI] Failed to connect to Ollama: {e}")
            print(f"[AI] Make sure Ollama is running: ollama serve")
        return False
    
    async def generate_response(self, user_name: str, message: str) -> Optional[str]:
        """Generate a response to a chat message"""
        
        # Build the prompt with conversation context
        prompt = self._build_prompt(user_name, message)
        
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "num_predict": MAX_TOKENS,
                        "temperature": TEMPERATURE,
                    }
                }
                
                async with session.post(
                    f"{self.host}/api/generate",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        ai_response = data.get("response", "").strip()
                        
                        # Clean up the response
                        ai_response = self._clean_response(ai_response)
                        
                        # Add to conversation history
                        self._add_to_history(user_name, message, ai_response)
                        
                        if DEBUG_MODE:
                            print(f"[AI] Generated: {ai_response}")
                        
                        return ai_response
                    else:
                        print(f"[AI] Error: Status {response.status}")
                        return None
                        
        except asyncio.TimeoutError:
            print("[AI] Request timed out")
            return None
        except Exception as e:
            print(f"[AI] Error generating response: {e}")
            return None
    
    def _build_prompt(self, user_name: str, message: str) -> str:
        """Build the full prompt with personality and context"""
        
        # Start with personality
        prompt_parts = [PERSONALITY_PROMPT, "\n\n"]
        
        # Add recent conversation history for context
        if self.conversation_history:
            prompt_parts.append("Recent chat history:\n")
            for entry in self.conversation_history[-10:]:  # Last 10 exchanges
                prompt_parts.append(f"Viewer ({entry['user']}): {entry['message']}\n")
                prompt_parts.append(f"{VTUBER_NAME}: {entry['response']}\n")
            prompt_parts.append("\n")
        
        # Add current message
        prompt_parts.append(f"New message from viewer {user_name}: {message}\n")
        prompt_parts.append(f"\n{VTUBER_NAME}'s response (keep it short and natural):")
        
        return "".join(prompt_parts)
    
    def _clean_response(self, response: str) -> str:
        """Clean up the AI response"""
        # Remove any accidental name prefixes
        prefixes_to_remove = [f"{VTUBER_NAME}:", f"{VTUBER_NAME} :", "AI:", "Assistant:"]
        for prefix in prefixes_to_remove:
            if response.startswith(prefix):
                response = response[len(prefix):].strip()
        
        # Remove quotes if the whole response is quoted
        if response.startswith('"') and response.endswith('"'):
            response = response[1:-1]
        
        # Limit length (for TTS)
        if len(response) > 300:
            response = response[:297] + "..."
        
        return response
    
    def _add_to_history(self, user_name: str, message: str, response: str):
        """Add exchange to conversation history"""
        self.conversation_history.append({
            "user": user_name,
            "message": message,
            "response": response
        })
        
        # Trim history if too long
        if len(self.conversation_history) > self.max_history:
            self.conversation_history = self.conversation_history[-self.max_history:]
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        if DEBUG_MODE:
            print("[AI] Conversation history cleared")


# Simple test
async def test_brain():
    brain = AIBrain()
    
    if await brain.check_connection():
        response = await brain.generate_response("TestUser", "Hello! How are you today?")
        print(f"Response: {response}")
    else:
        print("Could not connect to Ollama")


if __name__ == "__main__":
    asyncio.run(test_brain())
