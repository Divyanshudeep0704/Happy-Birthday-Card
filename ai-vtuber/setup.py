#!/usr/bin/env python3
"""
Quick Setup Script for AI VTuber
Run this to verify your system is ready
"""

import subprocess
import sys
import os


def print_header():
    print("""
╔═══════════════════════════════════════════════════════════╗
║           🎭 AI VTuber Setup Checker 🎭                   ║
╚═══════════════════════════════════════════════════════════╝
    """)


def check_python_version():
    """Check Python version"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        print(f"  ✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"  ✗ Python {version.major}.{version.minor} - Need 3.9+")
        return False


def check_pip_packages():
    """Check if required packages are installed"""
    print("\nChecking Python packages...")
    
    packages = {
        "ollama": "ollama",
        "edge_tts": "edge-tts",
        "pytchat": "pytchat",
        "pygame": "pygame",
        "aiohttp": "aiohttp",
    }
    
    missing = []
    
    for import_name, pip_name in packages.items():
        try:
            __import__(import_name)
            print(f"  ✓ {pip_name}")
        except ImportError:
            print(f"  ✗ {pip_name} - Not installed")
            missing.append(pip_name)
    
    return missing


def check_ollama():
    """Check if Ollama is running"""
    print("\nChecking Ollama...")
    
    try:
        import urllib.request
        req = urllib.request.urlopen("http://localhost:11434/api/tags", timeout=5)
        if req.status == 200:
            print("  ✓ Ollama is running")
            
            # Check for models
            import json
            data = json.loads(req.read())
            models = [m["name"] for m in data.get("models", [])]
            
            if models:
                print(f"  ✓ Available models: {', '.join(models)}")
                return True
            else:
                print("  ⚠ No models found. Run: ollama pull llama3.2")
                return False
    except Exception as e:
        print("  ✗ Ollama not running")
        print("    To fix: Install from https://ollama.ai and run 'ollama serve'")
        return False


def check_audio():
    """Check audio capability"""
    print("\nChecking audio...")
    
    try:
        import pygame
        pygame.mixer.init()
        pygame.mixer.quit()
        print("  ✓ Audio system working")
        return True
    except Exception as e:
        print(f"  ✗ Audio error: {e}")
        return False


def install_packages(packages):
    """Install missing packages"""
    if not packages:
        return
    
    print(f"\nInstalling missing packages: {', '.join(packages)}")
    
    for pkg in packages:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])
            print(f"  ✓ Installed {pkg}")
        except Exception as e:
            print(f"  ✗ Failed to install {pkg}: {e}")


def main():
    print_header()
    
    all_good = True
    
    # Check Python
    if not check_python_version():
        all_good = False
    
    # Check packages
    missing = check_pip_packages()
    if missing:
        response = input(f"\nInstall missing packages? (y/n): ")
        if response.lower() == 'y':
            install_packages(missing)
            missing = check_pip_packages()
    
    if missing:
        all_good = False
    
    # Check Ollama
    if not check_ollama():
        all_good = False
    
    # Check audio
    if not check_audio():
        all_good = False
    
    # Summary
    print("\n" + "=" * 50)
    
    if all_good:
        print("""
✅ All checks passed! You're ready to go!

Next steps:
  1. Edit config.py to customize your VTuber
  2. Run: python main.py (test mode)
  3. When ready: python main.py live
        """)
    else:
        print("""
⚠️  Some checks failed. Please fix the issues above.

Common fixes:
  - Install packages: pip install -r requirements.txt
  - Start Ollama: ollama serve
  - Pull a model: ollama pull llama3.2
        """)


if __name__ == "__main__":
    main()
