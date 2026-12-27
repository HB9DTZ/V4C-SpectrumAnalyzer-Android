# Docker-based APK Builder for V4C Spectrum Analyzer

## Overview

Building Android APK on Windows is complex due to Java, Android SDK, and NDK requirements. 
Docker provides a clean, reproducible build environment.

## Prerequisites

1. **Install Docker Desktop for Windows**
   - Download: https://www.docker.com/products/docker-desktop
   - Install and start Docker

2. **Verify Docker works**
   ```bash
   docker --version
   docker run hello-world
   ```

## Method 1: Using Ubuntu-based Docker Image (Recommended)

Create this Dockerfile in the project directory:

```dockerfile
FROM ubuntu:22.04

RUN apt-get update && apt-get install -y \
    openjdk-11-jdk \
    android-sdk \
    android-sdk-build-tools \
    android-sdk-platform-tools \
    android-ndk-r25b \
    python3 python3-pip \
    git wget curl \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install kivy buildozer cython numpy

WORKDIR /app
COPY . .

RUN buildozer android debug

CMD ["bash"]
```

Build and run:
```bash
docker build -t v4c-builder .
docker run -it -v %cd%:/app v4c-builder
```

## Method 2: Using Kivy Docker Image

```dockerfile
FROM kivy/kivy:latest

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

RUN buildozer android debug
```

Build:
```bash
docker build -t v4c-apk .
docker run --rm -v %cd%\bin:/app/bin v4c-apk buildozer android debug
```

## Method 3: Use Online Build Service

Several cloud services can build Android APKs without local setup:

### Option A: Appetize.io
- Not suitable for SCPI socket apps

### Option B: Microsoft App Center
- Free Android build service
- https://appcenter.ms/

Setup:
1. Create account at appcenter.ms
2. Upload project to GitHub
3. Create new app build
4. Configure Python/Kivy build

### Option C: Bitrise
- Professional CI/CD for mobile
- 200 free builds/month
- https://www.bitrise.io/

## Linux/Mac Build Instructions

If you have access to a Linux machine or Mac with Homebrew:

### Linux (Ubuntu)
```bash
sudo apt-get install openjdk-11-jdk
sudo apt-get install android-sdk android-ndk
export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
export ANDROID_SDK_ROOT=$HOME/.android/sdk
export ANDROID_NDK_ROOT=$ANDROID_SDK_ROOT/ndk/25.1.8937393

pip install kivy buildozer cython numpy
buildozer android debug
```

### macOS (with Homebrew)
```bash
brew install java android-sdk android-ndk
export JAVA_HOME=$(/usr/libexec/java_home)
export ANDROID_SDK_ROOT=$HOME/Library/Android/sdk
export ANDROID_NDK_ROOT=$ANDROID_SDK_ROOT/ndk/25.1.8937393

pip install kivy buildozer cython numpy
buildozer android debug
```

## Remote Build Script

Execute on a Linux build server:

```bash
#!/bin/bash
cd /home/builder

# Install dependencies (one-time)
# sudo apt-get install openjdk-11-jdk android-sdk android-ndk
# export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
# export ANDROID_SDK_ROOT=$HOME/.android/sdk

# Clone/pull project
git clone https://github.com/HB9DTZ/V4C-SpectrumAnalyzer-Android.git
cd V4C-SpectrumAnalyzer-Android

# Build APK
buildozer android debug

# Copy result
cp bin/*.apk /shared/builds/
```

Then download from `/shared/builds/` or via rsync:
```bash
rsync -avz builder@linux-host:/shared/builds/*.apk ./bin/
```

## Expected Output

Successful build produces:
```
bin/
├── v4canalyzer-0.2.0-debug.apk          (~60-80 MB)
└── v4canalyzer-0.2.0-debug-unaligned.apk
```

## Troubleshooting

### "Command not found: buildozer"
```bash
pip3 install buildozer --upgrade
```

### "ANDROID_SDK_ROOT not set"
```bash
export ANDROID_SDK_ROOT=/path/to/android/sdk
```

### "Failed to download Android SDK"
Check internet connection and ensure no proxy blocking SDK downloads.

### "NDK version mismatch"
Verify NDK 25.1.8937393 is installed:
```bash
ls -la $ANDROID_NDK_ROOT
```

## CI/CD Integration

### GitHub Actions

Create `.github/workflows/build-apk.yml`:

```yaml
name: Build Android APK

on:
  push:
    tags:
      - 'v*'

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up JDK
        uses: actions/setup-java@v3
        with:
          java-version: '11'
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install kivy buildozer cython numpy
          sudo apt-get update
          sudo apt-get install -y android-sdk-platform-tools
      
      - name: Build APK
        run: buildozer android debug
      
      - name: Upload APK
        uses: actions/upload-artifact@v3
        with:
          name: apk
          path: bin/*.apk
```

## Next Steps

1. Choose a build method above
2. Build the APK
3. Download the APK file
4. Install on Android device: `adb install path/to/apk`
5. Test with V4-C analyzer

## Support

For buildozer issues:
- https://github.com/kivy/buildozer/issues
- https://github.com/kivy/buildozer/discussions

For Kivy issues:
- https://github.com/kivy/kivy/issues
- https://kivy.org/doc/stable/

