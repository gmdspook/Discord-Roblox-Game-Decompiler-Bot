# Roblox Game Decompiler Bot

A completely automated Discord bot that allows users to decompile Roblox games directly in their DMs. Built in Python, this bot bridges Discord and a local Android emulator to extract `.rbxl` map files and readable scripts.

## 📋 Requirements

Before running the bot, you **must** have the following installed and set up:

1. **Python 3.10+** (Ensure "Add Python to PATH" is checked during installation).
2. **Emulator** (LDPlayer9 is highly recommended. Install it to a secondary drive if possible).
3. **Delta Executor** (Installed inside LDPlayer, logged into a throwaway Roblox account).
4. **Google Android Platform Tools (ADB)**. *Do not use LDPlayer's built-in ADB.*
5. **Discord Bot Token**.

## 🛠️ Setup Guide

**1. Install Dependencies**
Clone the repository and install the required Python packages:
```bash
pip install -r requirements.txt
```

**2. Configure the bot token**
Rename `.env.example` to `.env` and paste your discord bot token inside:
```bash
TOKEN=TheTokenOfYourDiscordBotGoesHere
```

**3. Emulator & Shared Folder Setup (Must)**
The bot relies on a Windows Shared Folder to transfer files instantly from Android.
Open LDPlayer.
Click the Shared Folder icon on the right toolbar.
Set the PC Shared Folder to D:\LDPlayer_Share (Create this folder if it doesn't exist).

**4. ADB Connection**
Open your terminal/powershell and connect Google ADB to the emulator:
```bash
D:\platform-tools\adb.exe connect 127.0.0.1:5555
```

**5. Run The Bot:**
```bash
py main.py
```
## ⚙️ Features & Settings

When you run the `/savegame` command in DMs, you can click the **Settings** button to toggle exactly what the bot saves:

*   **Script Saving:** If disabled, the map will not contain any scripts (saves only geometry and parts).
*   **Nil Instance Saving:** Saves stuff parented to Nil in a folder.
*   **Better Unions:** Converts complex, invisible unions into blocky parts so they are visible in Roblox Studio. (Experimental).
*   **Save Animations:** Extracts all `Animation` instances and saves them into a separate `Animations.rbxm` file.
*   **Server Recovery:** Attempts to create a `Recovered ServerScripts` folder inside `ServerScriptService` with a notice. It pulls unparented scripts from the client to try and reconstruct server logic. (Experimental & Beta)
*   **Long Save:** Extends the dump timeout from 5 minutes to 20 minutes. Use this for massive maps or games with slow streaming. (Beta)

**Other Features:**
*   **DMs Only Interaction:** Runs entirely via Direct Messages to avoid server spam.
*   **Queue System:** Handles multiple requests gracefully. If the bot is busy, it shows your position in the queue and provides a **Cancel** button.
*   **Map Size Estimation:** Calculates and displays the approximate size of the map in studs (e.g., `12.8k x 12.8k`) before sending the file.
*   **Gofile Backup:** If the final `.zip` file exceeds Discord's 25MB upload limit, the bot automatically uploads it to Gofile and provides a direct download link.

## ⚠️ Warnings & Troubleshooting

- **"Emulator was kicked or crashed":** The game has heavy anti-cheat (Hyperion), is PC-only, or needs a specific device. The bot will automatically abort the save if it detects Roblox is no longer on the screen.
- **"Player took too long to load":** The player never loaded the map in time. Enable the **Long Save** setting for massive maps, or check if the game has a heavy anti-cheat that prevents injection.
- **Missing Terrain/Invis Parts:** Toggle on the **Better Unions** setting in the menu. This converts complex, invisible unions into visible blocky parts (Note: this is experimental).
- **"ADB is not connected" / Bot fails to launch the game:** Ensure you have downloaded Google Android Platform Tools (not LDPlayer's built-in ADB).
- **Emulator is lagging or freezing:** Open LDPlayer settings and ensure it is allocated at least **4 Cores** and **4GB of RAM**. Close other heavy applications on your PC while the dump is running.
- **Server Recovery is empty:** The bot can only recover scripts that are unparented and stored in the client's memory. If the game uses strict server-side architecture, the `Recovered ServerScripts` folder may be empty or incomplete.

## 🚨 Disclaimer
This tool is built for learning and testing purposes. Attempting to inspect or decompile a game violates Roblox's Terms of Service (ToS) and may result in the termination or ban of your account.

The authors of this repository are not responsible for any account bans, terminations, or legal actions taken against you. Use this software entirely at your own risk.

## 📬 Contact & Contributions

If you find a bug, have a suggestion, or want to contribute to the project, please **[Open an Issue](https://github.com/gmdspook/Discord-Roblox-Game-Decompiler-Bot/issues)** on GitHub.

For direct inquiries, feel free to DM me on Discord: **[Spook](https://discord.com/users/1509150914974584854)**.

*Free to hire & contribute to any project.*
