## null gram 1.20.4 (Android 10)

Android 10 compatible build of **null gram**, based on Telegram 13.4.0. This is a separate build for devices that cannot install the Android 12+ build (null gram 1.21.0).

### Build

- Full production build: `arm64-v8a` and `armeabi-v7a`
- R8 (full mode) with resource shrinking enabled
- Signed with the project's release key
- Android 6.0 (API 23) and newer, including Android 10 (API 29); target SDK 36
- Built with the fork's own Telegram API credentials from the repository secrets

### Changes in this fork

- Rebranded the app to **null gram** (visible branding, launcher icons, splash screen and store icon)
- Replaced the launcher, notification and badge artwork with the new silver paper-plane logo
- Disabled all in-app update checks, update UI and update prompts
- Added a **Winter Look** switch (Settings → null gram Preferences → Appearance → Animations) that turns off snow, garlands, New Year decorations, the header countdown and the winter icon offer; turning it off restores the previous app icon
- Kept the package ID `com.glassgram.messenger` and all existing functionality and layout unchanged

### Notes

- The Android 10 build uses the older 1.20.x code line, so it may differ slightly in features and glass rendering from null gram 1.21.0.
- Python plugins require Android 7.0 or newer.
