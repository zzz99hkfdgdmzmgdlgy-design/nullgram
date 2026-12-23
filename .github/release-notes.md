## null gram 1.21.0

Production release of **null gram**, based on Telegram 13.4.6.

### Build

- Full production build: `arm64-v8a` and `armeabi-v7a`
- R8 (full mode) with resource shrinking enabled
- Signed with the project's release key
- Android 12 (API 31) and newer; target SDK 36

### Changes in this fork

- Rebranded the app to **null gram** (visible branding, launcher icons, splash screen and store icon)
- Replaced the launcher, notification and badge artwork with the new silver paper-plane logo
- Disabled all in-app update checks, update UI and update prompts
- Kept the package ID `com.glassgram.messenger` and all existing functionality and layout unchanged

### Notes

- Python plugins require Android 7.0 or newer on builds where they are enabled; this build's minimum supported Android version is set by the current Glasmio/Compose glass UI (API 31).
