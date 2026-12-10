# Changelog

## v1.0 - Initial Release [Beta - Expect Bugs]

### Added
- **Gofile Backup:** Files over 25MB automatically upload to Gofile and send a link.
- **Server Recovery:** Actively scans and recovers unparented scripts into a `Recovered ServerScripts` folder.
- **Better Unions:** Renamed from `Treat Unions As Parts`. Converts invisible unions into visible blocky parts.

### Changed
- **Code Refactor:** Cleaned up the Python code to be human-readable and removed AI-style comments.
- **Default Emojis:** Replaced custom emojis with standard Unicode (✅, ❌, 📥) so it works without custom uploads.
- **Isolate Players:** Removed the toggle. It is now always enabled by default.
- **AI Mode:** Completely removed the placeholder toggle.

### Fixed
- **Lua Crash:** Fixed the UTF-8 encoding bug where the `×` symbol crashed the script. Changed to `x`.
- **Missing Filename:** Fixed the path so it saves as `GameDump.rbxlx` instead of just the folder path.
- **App Launch:** Added `0x10000000` flag to force Roblox to open in the foreground.
- **False Kicks:** Replaced `pidof` with `dumpsys window` to accurately check if the game is running.
