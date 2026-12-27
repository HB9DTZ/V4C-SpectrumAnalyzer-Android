[app]

# (str) Title of your application
title = V4-C Spectrum Analyzer

# (str) Package name
package.name = v4canalyzer

# (str) Package domain (needed for android/ios packaging)
package.domain = org.v4c

# (source.dir) Source directory (where the main.py is)
source.dir = .

# (list) Source includes patterns, e.g. for include raw files in your source disk
source.include_exts = py,png,jpg,kv,atlas

# (str) Application versioning (method 1)
version = 0.2.0

# (str) Application versioning (method 2)
version.filename = version.txt

# (list) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
requirements = python3,kivy,numpy,android

# (str) Supported orientation (landscape, portrait or all)
orientation = landscape

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (string) Android API level (minimum supported)
android.minapi = 26

# (string) Android API level (maximum supported)
android.api = 30

# (string) Android NDK version to use
android.ndk = 25b

# (bool) Copy library instead of making a libpymodules.so
android.copy_libs = 1

# (bool) Enable AndroidX support
android.enable_androidx = True

# (list) Pattern matched against the manifest's android:name attribute
android.add_src = 

# (str) Android app theme, default is ok for Kivy-based app
android.theme = "@android:style/Theme.NoTitleBar"

# (bool) Copy library instead of making a libpymodules.so
android.copy_libs = 1

# (bool) Enable AndroidX support
android.enable_androidx = True

# (list) Pattern matched against the manifest's android:name attribute
android.add_src = 

# (list) Android permissions
android.permissions = INTERNET,ACCESS_NETWORK_STATE

# (str) Android logcat filters to use
android.logcat_filters = *:S python:D

# (bool) Copy library instead of making a libpymodules.so
android.copy_libs = 1

# (str) The Android arch to build for, choices: armeabi-v7a, arm64-v8a, x86, x86_64
android.archs = armeabi-v7a,arm64-v8a

# (bool) enables Android auto backup feature (Android API >=23)
android.allow_backup = True

# (str) XML file for custom backup agent configuration
android.backup_agent = None

# (str) Android application meta-data to set (key=value format)
android.meta_data = 

# (str) Presplash of the application
p4a.bootstrap = sdl2

# (str) Android logcat filters to use
android.logcat_filters = *:S python:D

# (bool) Copy library instead of making a libpymodules.so
android.copy_libs = 1

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning on each InvalidUpdate
warn_on_update = 1

# (str) Path to build artifact storage, absolute or relative to spec file
build_dir = .buildozer

# (str) Path to build output (i.e. .apk, .ipa) storage
bin_dir = ./bin

