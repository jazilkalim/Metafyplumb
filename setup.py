#!/usr/bin/env python3
"""
MetafyPlumb Setup Script
Automates the initial setup process for the MetafyPlumb AI Assistant
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def print_banner():
    """Print the project banner"""
    print("🔧" * 50)
    print("🔧 MetafyPlumb AI Assistant - Setup Script 🔧")
    print("🔧" * 50)
    print()

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 12):
        print("❌ Python 3.12+ is required. Current version:", sys.version)
        print("Please upgrade Python and try again.")
        sys.exit(1)
    print(f"✅ Python version: {sys.version.split()[0]}")

def check_docker():
    """Check if Docker is available"""
    try:
        result = subprocess.run(['docker', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Docker: {result.stdout.strip()}")
            return True
        else:
            print("❌ Docker not found or not working")
            return False
    except FileNotFoundError:
        print("❌ Docker not installed")
        return False

def check_uv():
    """Check if uv is available"""
    try:
        result = subprocess.run(['uv', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ uv: {result.stdout.strip()}")
            return True
        else:
            print("❌ uv not found or not working")
            return False
    except FileNotFoundError:
        print("❌ uv not installed")
        return False

def install_uv():
    """Install uv package manager"""
    print("📦 Installing uv package manager...")
    try:
        if sys.platform == "win32":
            subprocess.run([sys.executable, "-m", "pip", "install", "uv"], check=True)
        else:
            subprocess.run(["curl", "-LsSf", "https://astral.sh/uv/install.sh", "|", "sh"], shell=True, check=True)
        print("✅ uv installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install uv")
        return False

def setup_environment():
    """Set up the environment file"""
    env_template = Path("env_template.txt")
    env_file = Path(".env")
    
    if env_file.exists():
        print("⚠️  .env file already exists")
        overwrite = input("Do you want to overwrite it? (y/N): ").lower().strip()
        if overwrite != 'y':
            print("Keeping existing .env file")
            return
    
    if env_template.exists():
        shutil.copy(env_template, env_file)
        print("✅ Created .env file from template")
        print("📝 Please edit .env file with your API keys")
    else:
        print("❌ env_template.txt not found")

def install_dependencies():
    """Install project dependencies"""
    print("📦 Installing project dependencies...")
    try:
        # Create virtual environment
        subprocess.run(["uv", "venv", ".venv"], check=True)
        print("✅ Created virtual environment")
        
        # Install dependencies
        subprocess.run(["uv", "pip", "install", "-e", "."], check=True)
        print("✅ Installed project dependencies")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def run_docker_setup():
    """Run Docker setup"""
    print("🐳 Setting up with Docker...")
    try:
        subprocess.run(["make", "metafyplumb-build"], check=True)
        print("✅ Docker images built successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to build Docker images")
        return False

def print_next_steps():
    """Print next steps for the user"""
    print("\n" + "="*60)
    print("🎉 Setup Complete! Next Steps:")
    print("="*60)
    print()
    print("1. 📝 Edit .env file with your API keys:")
    print("   - GROQ_API_KEY or OPENAI_API_KEY")
    print("   - ELEVENLABS_API_KEY (for voice features)")
    print("   - TOGETHER_API_KEY (for image features)")
    print("   - QDRANT_API_KEY and QDRANT_URL")
    print()
    print("2. 🚀 Start the application:")
    print("   # Option 1: Docker (recommended)")
    print("   make metafyplumb-run")
    print()
    print("   # Option 2: Local development")
    print("   .venv\\Scripts\\activate  # Windows")
    print("   source .venv/bin/activate  # macOS/Linux")
    print("   chainlit run src/ai_companion/interfaces/chainlit/app.py --port 8000")
    print()
    print("3. 🌐 Access the application:")
    print("   - Chainlit Web Interface: http://localhost:8000")
    print("   - Qdrant Dashboard: http://localhost:6333/dashboard")
    print()
    print("📖 For detailed instructions, see README.md and docs/GETTING_STARTED.md")
    print("🆘 For help, check the troubleshooting section in the README")

def main():
    """Main setup function"""
    print_banner()
    
    # Check prerequisites
    print("🔍 Checking prerequisites...")
    check_python_version()
    
    docker_available = check_docker()
    uv_available = check_uv()
    
    if not uv_available:
        print("\n📦 uv package manager is required")
        install = input("Install uv now? (Y/n): ").lower().strip()
        if install != 'n':
            if install_uv():
                uv_available = True
            else:
                print("❌ Cannot continue without uv")
                sys.exit(1)
        else:
            print("❌ Cannot continue without uv")
            sys.exit(1)
    
    # Setup environment
    print("\n🔧 Setting up environment...")
    setup_environment()
    
    # Install dependencies
    print("\n📦 Installing dependencies...")
    if not install_dependencies():
        print("❌ Failed to install dependencies")
        sys.exit(1)
    
    # Docker setup (optional)
    if docker_available:
        print("\n🐳 Docker setup (optional)...")
        docker_setup = input("Set up Docker environment? (Y/n): ").lower().strip()
        if docker_setup != 'n':
            run_docker_setup()
    
    # Print next steps
    print_next_steps()

if __name__ == "__main__":
    main()
