#!/usr/bin/env python3
"""
APK Builder Script - Build V4C Spectrum Analyzer APK
This script prepares the project for APK building using various methods
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_requirements():
    """Check if required tools are installed"""
    tools = {
        'Java': 'java -version',
        'Android SDK': 'sdkmanager --version',
        'Android NDK': 'ndk-build -version',
    }
    
    print("Checking requirements...")
    for tool, cmd in tools.items():
        try:
            subprocess.run(cmd, shell=True, capture_output=True, check=True)
            print(f"✓ {tool} found")
        except:
            print(f"✗ {tool} NOT FOUND - required for APK building")
    print()

def setup_environment():
    """Set up environment variables for Windows"""
    env_vars = {
        'JAVA_HOME': r'C:\Program Files\Java\jdk-21',
        'ANDROID_SDK_ROOT': r'C:\Users\{}\AppData\Local\Android\Sdk'.format(os.getenv('USERNAME')),
        'ANDROID_NDK_ROOT': r'C:\Users\{}\AppData\Local\Android\Sdk\ndk\25.1.8937393'.format(os.getenv('USERNAME')),
    }
    
    print("Setting environment variables...")
    for var, path in env_vars.items():
        if os.path.exists(path):
            os.environ[var] = path
            print(f"✓ {var} = {path}")
        else:
            print(f"⚠ {var} path not found: {path}")
    print()

def build_apk():
    """Build the APK using buildozer"""
    print("Building APK...")
    print("This may take 15-30 minutes on first build")
    print("=" * 60)
    
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'buildozer', 'android', 'debug'],
            cwd=os.getcwd(),
            check=False
        )
        return result.returncode == 0
    except Exception as e:
        print(f"Error building APK: {e}")
        return False

def find_apk():
    """Find the built APK"""
    bin_dir = Path('bin')
    if bin_dir.exists():
        apks = list(bin_dir.glob('*.apk'))
        if apks:
            return apks[0]
    return None

def main():
    """Main entry point"""
    print("=" * 60)
    print("V4-C Spectrum Analyzer - APK Builder")
    print("=" * 60)
    print()
    
    # Check requirements
    check_requirements()
    
    # Setup environment
    setup_environment()
    
    # Build APK
    if build_apk():
        apk = find_apk()
        if apk:
            print()
            print("=" * 60)
            print("SUCCESS! APK built successfully")
            print("=" * 60)
            print(f"Location: {apk.absolute()}")
            print(f"Size: {apk.stat().st_size / (1024*1024):.1f} MB")
            print()
            print("Installation:")
            print(f"  adb install \"{apk.absolute()}\"")
            print()
            return 0
        else:
            print("ERROR: APK file not found after build")
            return 1
    else:
        print("ERROR: APK build failed")
        print()
        print("Common fixes:")
        print("1. Set JAVA_HOME, ANDROID_SDK_ROOT, ANDROID_NDK_ROOT")
        print("2. Install Android SDK 26-30 from Android Studio")
        print("3. Install Android NDK 25b from Android Studio")
        print("4. Clear buildozer cache: buildozer android clean")
        print()
        return 1

if __name__ == '__main__':
    sys.exit(main())
