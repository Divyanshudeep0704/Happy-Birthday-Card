"""
Text-to-Speech Engine Module
Uses Microsoft Edge TTS (free and high quality)
"""

import asyncio
import edge_tts
import os
import uuid
from typing import Optional
import pygame
from config import (
    TTS_VOICE,
    TTS_RATE,
    TTS_PITCH,
    AUDIO_OUTPUT_DIR,
    DEBUG_MODE
)


class TTSEngine:
    def __init__(self):
        self.voice = TTS_VOICE
        self.rate = TTS_RATE
        self.pitch = TTS_PITCH
        self.output_dir = AUDIO_OUTPUT_DIR
        self.is_speaking = False
        
        # Initialize pygame mixer for audio playback
        pygame.mixer.init()
        
        # Create output directory
        os.makedirs(self.output_dir, exist_ok=True)
        
        if DEBUG_MODE:
            print(f"[TTS] Initialized with voice: {self.voice}")
    
    async def speak(self, text: str) -> bool:
        """Convert text to speech and play it"""
        if not text or self.is_speaking:
            return False
        
        self.is_speaking = True
        audio_file = None
        
        try:
            # Generate unique filename
            audio_file = os.path.join(self.output_dir, f"speech_{uuid.uuid4().hex[:8]}.mp3")
            
            # Generate speech
            communicate = edge_tts.Communicate(
                text=text,
                voice=self.voice,
                rate=self.rate,
                pitch=self.pitch
            )
            
            await communicate.save(audio_file)
            
            if DEBUG_MODE:
                print(f"[TTS] Generated audio: {audio_file}")
            
            # Play the audio
            await self._play_audio(audio_file)
            
            return True
            
        except Exception as e:
            print(f"[TTS] Error: {e}")
            return False
        
        finally:
            self.is_speaking = False
            # Clean up audio file
            if audio_file and os.path.exists(audio_file):
                try:
                    os.remove(audio_file)
                except:
                    pass
    
    async def _play_audio(self, audio_file: str):
        """Play audio file using pygame"""
        try:
            pygame.mixer.music.load(audio_file)
            pygame.mixer.music.play()
            
            # Wait for audio to finish
            while pygame.mixer.music.get_busy():
                await asyncio.sleep(0.1)
                
        except Exception as e:
            print(f"[TTS] Playback error: {e}")
    
    def stop(self):
        """Stop current speech"""
        try:
            pygame.mixer.music.stop()
        except:
            pass
        self.is_speaking = False
    
    @staticmethod
    async def list_voices() -> list:
        """List all available voices"""
        voices = await edge_tts.list_voices()
        return voices
    
    @staticmethod
    async def print_voices(language_filter: str = "en"):
        """Print available voices for a language"""
        voices = await edge_tts.list_voices()
        
        print(f"\nAvailable {language_filter} voices:\n")
        print("-" * 60)
        
        for voice in voices:
            if voice["Locale"].startswith(language_filter):
                print(f"Name: {voice['ShortName']}")
                print(f"  Gender: {voice['Gender']}")
                print(f"  Locale: {voice['Locale']}")
                print()
    
    def cleanup(self):
        """Clean up resources"""
        pygame.mixer.quit()
        
        # Remove any leftover audio files
        if os.path.exists(self.output_dir):
            for file in os.listdir(self.output_dir):
                if file.startswith("speech_") and file.endswith(".mp3"):
                    try:
                        os.remove(os.path.join(self.output_dir, file))
                    except:
                        pass


# Test function
async def test_tts():
    print("Testing TTS Engine...")
    
    # List some voices
    await TTSEngine.print_voices("en-US")
    
    # Test speech
    tts = TTSEngine()
    
    test_texts = [
        "Hello everyone! Welcome to my stream!",
        "Thanks for stopping by! How are you all doing today?",
        "Oh my gosh, that's so funny! Haha!"
    ]
    
    for text in test_texts:
        print(f"\nSaying: {text}")
        await tts.speak(text)
        await asyncio.sleep(0.5)
    
    tts.cleanup()
    print("\nTTS test complete!")


if __name__ == "__main__":
    asyncio.run(test_tts())
