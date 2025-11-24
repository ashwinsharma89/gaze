"""
Quick setup checker - verifies basic project structure.
"""

import os
import sys
from pathlib import Path

def check_structure():
    """Check project structure."""
    print("🔍 Checking project structure...\n")
    
    required_dirs = [
        "src",
        "src/agents",
        "src/core",
        "src/models",
        "src/integrations",
        "src/config",
        "src/utils",
        "tests",
        "docs",
        "data",
    ]
    
    required_files = [
        "requirements.txt",
        "pyproject.toml",
        ".env.example",
        "README.md",
        "main.py",
        "demo.py",
    ]
    
    all_good = True
    
    # Check directories
    for dir_path in required_dirs:
        if Path(dir_path).exists():
            print(f"✅ {dir_path}/")
        else:
            print(f"❌ {dir_path}/ - MISSING")
            all_good = False
    
    print()
    
    # Check files
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - MISSING")
            all_good = False
    
    return all_good

def check_env():
    """Check environment configuration."""
    print("\n🔍 Checking environment configuration...\n")
    
    if not Path(".env").exists():
        print("⚠️  .env file not found")
        print("   Run: cp .env.example .env")
        print("   Then add your API keys")
        return False
    
    print("✅ .env file exists")
    
    # Try to load config
    try:
        # Simple check without importing everything
        with open(".env", "r") as f:
            content = f.read()
            
        has_anthropic = "ANTHROPIC_API_KEY=" in content and "your_" not in content
        has_openai = "OPENAI_API_KEY=" in content and "your_" not in content
        
        if has_anthropic:
            print("✅ Anthropic API key configured")
        elif has_openai:
            print("✅ OpenAI API key configured")
        else:
            print("⚠️  No AI API keys configured")
            print("   Add ANTHROPIC_API_KEY or OPENAI_API_KEY to .env")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error reading .env: {e}")
        return False

def check_python_version():
    """Check Python version."""
    print("\n🔍 Checking Python version...\n")
    
    version = sys.version_info
    required = (3, 11)
    
    if version >= required:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro}")
        print(f"   Required: Python {required[0]}.{required[1]}+")
        return False

def main():
    """Run all checks."""
    print("\n" + "="*60)
    print("GUARDIAN GAZE - SETUP VERIFICATION")
    print("="*60 + "\n")
    
    checks = {
        "Project Structure": check_structure(),
        "Python Version": check_python_version(),
        "Environment Config": check_env(),
    }
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60 + "\n")
    
    for check_name, result in checks.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{check_name}: {status}")
    
    all_passed = all(checks.values())
    
    print("\n" + "="*60)
    if all_passed:
        print("✅ ALL CHECKS PASSED!")
        print("="*60)
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Run system test: python test_system.py")
        print("3. Run demo: python demo.py")
    else:
        print("⚠️  SOME CHECKS FAILED")
        print("="*60)
        print("\nPlease fix the issues above before proceeding.")
    
    print()
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
