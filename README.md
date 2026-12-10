# Roblox Game Decompiler Bot

A completely automated Discord bot that allows users to decompile Roblox games directly in their DMs. Built in Python, this bot bridges Discord and a local Android emulator to extract `.rbxl` map files and readable scripts.

## 📋 Requirements

Before running the bot, you **must** have the following installed and set up:

1. **Python 3.10+** (Ensure "Add Python to PATH" is checked during installation).
2. **LDPlayer 9** (Android Emulator). *Highly recommend installing to a secondary drive (e.g., D:).*
3. **Delta Executor** (Installed inside LDPlayer).
4. **Google Android Platform Tools (ADB)**. *Do not use LDPlayer's built-in ADB.*
5. **Discord Bot Token**.

### 🛠️ Setup Guide

Clone the repository and install the required dependencies:
```bash
pip install -r requirements.txt
```
## ⚙️ Features & Settings

When you run the command, you can click the **Settings** button to toggle exactly what the bot saves:

*   **Script Saving:** If disabled, the map will not contain any scripts (saves only geometry).
*   **Nil Instance Saving:** Saves unparented scripts hiding in client memory (useful for free models).
*   **Better Unions Save:** Converts complex, invisible unions into blocky parts so they are visible. (Experimental).
*   **Save Animations:** Extracts all `Animation` instances and saves them into a separate `.rbxm` file.
*   **Server Recovery:** Attempts to create a `Recovered ServerScripts` folder with a notice.
*   **Long Save:** Extends the timeout from 5 minutes to 20 minutes. Use this for massive maps.

**Other Features:**
*   **Queue System:** Handles multiple requests gracefully with a dynamic position tracker and a cancellation button.
*   **Map Size Estimation:** Calculates and displays the approximate size of the map in studs before sending the file.

## ⚠️ Warnings & Troubleshooting

- **"Emulator was kicked or crashed":** The game has anti-cheat (Hyperion), is PC-only, or requires a specific device. The bot will abort the save.
- **File too large (25MB Limit):** Discord's standard upload limit is 25MB. Massive games will exceed this. You will need to modify the code to use a file host like Gofile to bypass this.
- **Missing Terrain/Unions:** Ensure `Treat Unions As Parts` is toggled on for games with complex geometry.
- **Emulator is slow:** Ensure LDPlayer is allocated at least 4 Cores and 4GB RAM in its settings.
- **Bot says "Game failed to load":** This means the game never loaded. The game might have a heavy anti-cheat, or the emulator froze.

## 🙏 Credits

This project would not be possible without the incredible work of the open-source reverse-engineering community:

*   **[UniversalSynSaveInstance (USSI)](https://github.com/luauations/USSI)**: The core script used to dump the Roblox map and scripts.
*   **[USSI Terrain Fork](https://github.com/verysigmapro/UniversalSynSaveInstance-With-Save-Terrain)**: The specialized fork used to ensure terrain geometry is saved.
*   **Delta Executor**: The Android executor used to inject the scripts into Roblox.
*   **Google Android Platform Tools (ADB)**: Used to automate the Android emulator.

## ⚖️ Disclaimer
This tool is built for **educational and testing purposes**. Attempting to inspect a game by decompiling violates Roblox Terms of Service (ToS) and may result in termination or ban of account.
```
