import asyncio
import os
import shutil
import subprocess
import time
import uuid
import zipfile

import aiohttp
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

# --- Config ---
ADB_PATH = r"D:\platform-tools\adb.exe"
EMULATOR_IP = "127.0.0.1:5555"
SHARED_FOLDER_DIR = r"D:\LDPlayer_Share" 
AUTOEXECUTE_DIR = "/sdcard/Delta/Autoexecute/"
LUA_SCRIPT_PATH = r"D:\roblox-decompiler-bot\active_dump.lua"

CHECK_EMOJI = "✅"
CROSS_EMOJI = "❌"
INFO_EMOJI = "ℹ️"
DOWNLOAD_EMOJI = "📥"
LOADING_EMOJI = "🔄"
FOLDER_EMOJI = "📁"


# --- Helper Functions ---
def get_error_embed(msg: str) -> discord.Embed:
    return discord.Embed(title=f"{CROSS_EMOJI} Error", description=msg, color=0xFF0000)

def get_warning_embed(msg: str) -> discord.Embed:
    return discord.Embed(title="⚠️ Warning", description=msg, color=0xFFCC00)

def get_info_embed(msg: str) -> discord.Embed:
    return discord.Embed(title=f"{INFO_EMOJI} Information", description=msg, color=0x0099FF)

def get_success_embed(msg: str, thumbnail: str = None) -> discord.Embed:
    embed = discord.Embed(title="Success!", description=msg, color=0x00FF00)
    if thumbnail:
        embed.set_thumbnail(url=thumbnail)
    return embed


async def upload_to_gofile(file_path: str) -> str:
    """Uploads a file to Gofile and returns the download URL."""
    print("[Action] File exceeds 25MB. Uploading to Gofile...")
    url = "https://upload.gofile.io/uploadFile"
    try:
        async with aiohttp.ClientSession() as session:
            with open(file_path, 'rb') as f:
                data = aiohttp.FormData()
                data.add_field('file', f, filename=os.path.basename(file_path))
                async with session.post(url, data=data) as response:
                    if response.status == 200:
                        res_json = await response.json()
                        if res_json.get("status") == "ok":
                            return res_json["data"]["downloadPage"]
    except Exception as e:
        print(f"[Error] Gofile upload failed: {e}")
    return None


async def get_game_info(place_id: str):
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"https://apis.roblox.com/universes/v1/places/{place_id}/universe") as r:
                if r.status != 200: 
                    return "Unknown Game", None, "Could not fetch game data. The Place ID might be invalid."
                universe_id = (await r.json()).get("universeId")
                if not universe_id: 
                    return "Unknown Game", None, "Could not find Universe ID. The game might be private or deleted."

            async with session.get(f"https://games.roblox.com/v1/games?universeIds={universe_id},1") as r:
                data = await r.json()
                if not data.get("data"):
                    return "Unknown Game", None, "Game data is restricted by Roblox."
                game_name = data["data"][0].get("name", "Unknown Game")

            thumbnail = None
            async with session.get(f"https://thumbnails.roblox.com/v1/games/icons?universeIds={universe_id}&size=512x512&format=Png&isCircular=false") as r:
                if r.status == 200:
                    thumb_data = await r.json()
                    if thumb_data.get("data"):
                        thumbnail = thumb_data["data"][0]["imageUrl"]

            return game_name, thumbnail, None
    except Exception as e:
        print(f"[Error] API fetch failed: {e}")
        return "Unknown Game", None, "An unexpected network error occurred."


def connect_adb():
    subprocess.run([ADB_PATH, "connect", EMULATOR_IP], capture_output=True)


def clean_shared_folder():
    if not os.path.exists(SHARED_FOLDER_DIR):
        os.makedirs(SHARED_FOLDER_DIR)
    for filename in os.listdir(SHARED_FOLDER_DIR):
        if filename.endswith((".rbxl", ".rbxlx", ".rbxm", ".txt")):
            try:
                os.remove(os.path.join(SHARED_FOLDER_DIR, filename))
            except Exception as e:
                print(f"[Error] Failed to delete {filename}: {e}")


def kill_roblox():
    print("[Action] Force stopping Roblox & Delta...")
    subprocess.run([ADB_PATH, "-s", EMULATOR_IP, "shell", "am", "force-stop", "com.roblox.client"], capture_output=True)
    subprocess.run([ADB_PATH, "-s", EMULATOR_IP, "shell", "am", "force-stop", "com.deltaexecutor.freegame9"], capture_output=True)


def is_roblox_alive():
    try:
        res = subprocess.run(
            [ADB_PATH, "-s", EMULATOR_IP, "shell", "dumpsys", "window", "windows"],
            capture_output=True, text=True, timeout=5
        )
        if "mCurrentFocus" in res.stdout:
            if "roblox" in res.stdout.lower() or "delta" in res.stdout.lower():
                return True
        return False
    except subprocess.TimeoutExpired:
        return True
    except Exception as e:
        print(f"[Error] Window check failed: {e}")
        return True


def open_roblox(place_id: str, server_id: str = None):
    print(f"[Action] Launching game: {place_id}")
    link = f"roblox://experiences/start?placeId={place_id}&gameInstanceId={server_id}" if server_id else f"roblox://placeId={place_id}"
    
    res = subprocess.run(
        [ADB_PATH, "-s", EMULATOR_IP, "shell", "am", "start", "-a", "android.intent.action.VIEW", "-f", "0x10000000", "-d", link, "com.roblox.client"],
        capture_output=True, text=True
    )
    print(f"[ADB Output] {res.stdout.strip()} {res.stderr.strip()}")


def create_lua_script(settings: dict):
    print("[Action] Generating Lua script...")
    save_scripts = "false" if settings['Script Saving'] else "true"
    better_unions = "true" if settings['Better Unions'] else "false"

    script = f"""
    local synsaveinstance = loadstring(game:HttpGet("https://raw.githubusercontent.com/verysigmapro/UniversalSynSaveInstance-With-Save-Terrain/refs/heads/main/saveinstance.luau", true), "saveinstance")()
    writefile("/sdcard/Pictures/dump_started.txt", "started")

    pcall(function()
        local minX, maxX, minZ, maxZ = math.huge, -math.huge, math.huge, -math.huge
        for _, obj in ipairs(workspace:GetDescendants()) do
            if obj:IsA("BasePart") then
                local pos = obj.Position
                if pos.X < minX then minX = pos.X end
                if pos.X > maxX then maxX = pos.X end
                if pos.Z < minZ then minZ = pos.Z end
                if pos.Z > maxZ then maxZ = pos.Z end
            end
        end
        local sizeX, sizeZ = 0, 0
        if minX ~= math.huge then sizeX = (maxX - minX) / 1000 end
        if minZ ~= math.huge then sizeZ = (maxZ - minZ) / 1000 end
        writefile("/sdcard/Pictures/map_size.txt", string.format("%.1fk x %.1fk", sizeX, sizeZ))
    end)

    local options = {{
        noscripts = {save_scripts},
        NilInstances = {"true" if settings['Nil Instance Saving'] else "false"},
        IsolatePlayers = true,
        TreatUnionsAsParts = {better_unions},
        IsolateRoots = true,
        IgnoreDefaultProps = true,
        FileName = "/sdcard/Pictures/GameDump.rbxlx"
    }}
    synsaveinstance(options)
    """

    if settings['Save Animations']:
        script += """
    task.wait(2) 
    local anims = {}
    for _, obj in pairs(game:GetDescendants()) do
        if obj:IsA("Animation") then table.insert(anims, obj) end
    end
    if #anims > 0 then
        local animFolder = Instance.new("Folder")
        animFolder.Name = "Animations"
        for _, anim in pairs(anims) do
            local clone = anim:Clone()
            clone.Parent = animFolder
        end
        synsaveinstance({ Object = animFolder, IsModel = true, FileName = "/sdcard/Pictures/Animations.rbxm" })
    end
    """

    if settings['Server Recovery']:
        script += """
    task.wait(2)
    local recoveredFolder = Instance.new("Folder")
    recoveredFolder.Name = "Recovered ServerScripts"
    recoveredFolder.Parent = game:GetService("ServerScriptService")
    
    local notice = Instance.new("StringValue")
    notice.Name = "NOTICE"
    notice.Value = "This code was recovered from free or creator store models."
    notice.Parent = recoveredFolder
    
    pcall(function()
        local instances = {}
        if getnilinstances then
            instances = getnilinstances()
        else
            instances = game:GetDescendants()
        end
        
        for _, obj in pairs(instances) do
            if (obj:IsA("Script") or obj:IsA("ModuleScript")) and obj.Parent == nil then
                local clone = obj:Clone()
                clone.Name = "Recovered_" .. clone.Name
                clone.Parent = recoveredFolder
            end
        end
    end)
    """

    with open(LUA_SCRIPT_PATH, "w", encoding="utf-8") as f:
        f.write(script)
        
    subprocess.run([ADB_PATH, "-s", EMULATOR_IP, "shell", "rm", "-f", f"{AUTOEXECUTE_DIR}*.lua"], capture_output=True)
    subprocess.run([ADB_PATH, "-s", EMULATOR_IP, "push", LUA_SCRIPT_PATH, f"{AUTOEXECUTE_DIR}active_dump.lua"], capture_output=True)


# --- Discord UI Views ---
class CancelButtonView(discord.ui.View):
    def __init__(self, job_id: str):
        super().__init__(timeout=None) 
        self.job_id = job_id

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.danger, emoji="❌")
    async def cancel_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        success = await save_manager.cancel_job(self.job_id)
        button.disabled = True
        button.label = "Cancelled"
        await interaction.response.edit_message(view=self)
        
        if success:
            await interaction.followup.send("❌ Your save job has been cancelled.", ephemeral=True)
        else:
            await interaction.followup.send("⚠️ This job was already finished.", ephemeral=True)


class SettingsMenuView(discord.ui.View):
    def __init__(self, main_menu):
        super().__init__(timeout=180)
        self.main_menu = main_menu
        self.settings = main_menu.settings
        self.refresh_buttons()

    def refresh_buttons(self):
        self.clear_items()
        for name, is_enabled in self.settings.items():
            btn = discord.ui.Button(
                label=name,
                style=discord.ButtonStyle.success if is_enabled else discord.ButtonStyle.danger,
                emoji=CHECK_EMOJI if is_enabled else CROSS_EMOJI,
                custom_id=name
            )
            btn.callback = self.make_toggle_callback(name)
            self.add_item(btn)
            
        done_btn = discord.ui.Button(label="Done", style=discord.ButtonStyle.primary)
        done_btn.callback = self.close_menu
        self.add_item(done_btn)

    def make_toggle_callback(self, setting_name: str):
        async def toggle_callback(interaction: discord.Interaction):
            try:
                self.settings[setting_name] = not self.settings[setting_name]
                self.refresh_buttons()
                await interaction.response.edit_message(embed=self.main_menu.build_embed(), view=self)
            except Exception:
                pass
        return toggle_callback

    async def close_menu(self, interaction: discord.Interaction):
        try:
            await interaction.response.edit_message(embed=self.main_menu.build_embed(), view=self.main_menu)
        except Exception:
            pass


class MainMenuView(discord.ui.View):
    def __init__(self, place_id: str, server_id: str, game_name: str, thumbnail: str, api_warning: str = None):
        super().__init__(timeout=180)
        self.place_id = place_id
        self.server_id = server_id
        self.game_name = game_name
        self.thumbnail = thumbnail
        self.api_warning = api_warning
        
        self.settings = {
            "Script Saving": True, 
            "Nil Instance Saving": True, 
            "Better Unions": False, 
            "Save Animations": False, 
            "Server Recovery": True,
            "Long Save": False
        }

    def build_embed(self) -> discord.Embed:
        settings_text = "\n".join([f"{CHECK_EMOJI if status else CROSS_EMOJI} {name}" for name, status in self.settings.items()])
        
        embed = discord.Embed(title="Save game", color=0x2F3136)
        embed.description = (
            f"**Game:** {self.game_name} `[{self.place_id}]`\n\n"
            f"**How this works:**\n• Give the bot the link to the game\n• Start the save and wait 1-4 minutes\n• Download your game file and start developing\n\n"
            f"**Settings:**\n{settings_text}"
        )
        
        if self.api_warning:
            embed.description = f"⚠️ **Warning:** {self.api_warning}\n\n" + embed.description
            
        if self.thumbnail: 
            embed.set_thumbnail(url=self.thumbnail)
        embed.set_footer(text="discord.gg/savegame")
        return embed

    @discord.ui.button(label="Save Game", style=discord.ButtonStyle.primary, emoji=DOWNLOAD_EMOJI)
    async def save_game_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        for child in self.children: 
            child.disabled = True
        await interaction.response.edit_message(view=self)
        
        await save_manager.queue_job(
            interaction, self.place_id, self.server_id, self.game_name, self.thumbnail, self.settings
        )

    @discord.ui.button(label="Settings", style=discord.ButtonStyle.secondary, emoji="⚙️")
    async def settings_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = discord.Embed(title="Settings", description="Turn features on or off, then press Done.", color=0x2F3136)
        await interaction.response.edit_message(embed=embed, view=SettingsMenuView(self))


# --- Save Manager ---
class SaveManager:
    def __init__(self):
        self.queue = asyncio.Queue()
        self.current_job = None
        self.cancelled_jobs = set()

    async def cancel_job(self, job_id: str) -> bool:
        self.cancelled_jobs.add(job_id)
        if self.current_job and self.current_job["id"] == job_id:
            await asyncio.to_thread(kill_roblox)
            return True
        return True

    async def queue_job(self, interaction, place_id, server_id, game_name, thumbnail, settings):
        job_id = str(uuid.uuid4())
        job = {
            "id": job_id, 
            "interaction": interaction,
            "place_id": place_id, 
            "server_id": server_id,
            "game_name": game_name, 
            "thumbnail": thumbnail, 
            "settings": settings
        }
        await self.queue.put(job)
        
        if self.current_job is None:
            asyncio.create_task(self.process_queue())
        else:
            pos = self.queue.qsize()
            embed = get_info_embed(
                f"**{game_name}** is currently in the queue.\n\n"
                f"📌 **Position:** {pos}\n"
                f"⏳ **Estimated Wait:** ~{pos * 3} minutes\n\n"
                f"*You can cancel this job at any time by clicking the button below.*"
            )
            await interaction.edit_original_response(embed=embed, view=CancelButtonView(job_id))

    async def process_queue(self):
        while not self.queue.empty():
            self.current_job = await self.queue.get()
            
            if self.current_job["id"] not in self.cancelled_jobs:
                try:
                    await self.run_job(self.current_job)
                except Exception as e:
                    print(f"[Error] Job failed: {e}")
            else:
                self.cancelled_jobs.discard(self.current_job["id"])
                
            self.queue.task_done()
            self.current_job = None

    async def run_job(self, job: dict):
        interaction = job["interaction"]
        place_id = job["place_id"]
        server_id = job["server_id"]
        settings = job["settings"]
        job_id = job["id"]
        
        await asyncio.to_thread(connect_adb)
        
        timeout = 1200 if settings['Long Save'] else 300
        start_time = time.time()
        
        print(f"[Start] Processing job {job_id}")
        
        progress_embed = discord.Embed(
            title="Game Saver", 
            description=f"{LOADING_EMOJI} Launching Roblox & injecting script...", 
            color=0x0099FF
        )
        await interaction.edit_original_response(embed=progress_embed, view=CancelButtonView(job_id))
        
        await asyncio.to_thread(clean_shared_folder)
        await asyncio.to_thread(create_lua_script, settings)
        await asyncio.to_thread(open_roblox, place_id, server_id)

        dump_started = False
        elapsed = 0
        strikes = 0
        
        while elapsed < timeout:
            await asyncio.sleep(3) 
            elapsed += 3
            
            if job_id in self.cancelled_jobs:
                await interaction.edit_original_response(embed=get_warning_embed("The Decompilation process was cancelled by the user."), view=None)
                return

            signal_file = os.path.join(SHARED_FOLDER_DIR, "dump_started.txt")
            dump_file = os.path.join(SHARED_FOLDER_DIR, "GameDump.rbxlx")
            anim_file = os.path.join(SHARED_FOLDER_DIR, "Animations.rbxm")
            
            has_signal = os.path.exists(signal_file)
            
            if not has_signal and elapsed > 60:
                alive = await asyncio.to_thread(is_roblox_alive)
                
                if not alive:
                    strikes += 1
                    if strikes >= 3:
                        await interaction.edit_original_response(
                            embed=get_error_embed(
                                "**Emulator was kicked or crashed.**\n\n"
                                "**Possible reasons:**\n"
                                "• The game has anti-cheat (Hyperion).\n"
                                "• The game is PC-only and cannot run on Android.\n"
                                "• You were AFK kicked.\n"
                                "• Delta Executor failed to inject."
                            ), view=None
                        )
                        return
                else:
                    strikes = 0

            if has_signal and not dump_started:
                dump_started = True
                progress_embed.description = f"{LOADING_EMOJI} Game loaded! Dumping map and scripts (This may take a few minutes)..."
                await interaction.edit_original_response(embed=progress_embed)
            
            if not has_signal and elapsed > 300:
                await interaction.edit_original_response(
                    embed=get_error_embed(
                        "**Game took too long to load.**\n\n"
                        "The bot waited 5 minutes but the dump never started.\n"
                        "• Try enabling **Long Save** if the game is massive.\n"
                        "• The game might have heavy anti-cheat."
                    ), view=None
                )
                return
            
            map_ready = os.path.exists(dump_file)
            anim_ready = os.path.exists(anim_file) if settings['Save Animations'] else True
            
            if map_ready:
                await asyncio.sleep(2)
                if settings['Save Animations'] and not anim_ready:
                    continue 
                break 
        
        if not os.path.exists(dump_file):
            await interaction.edit_original_response(embed=get_error_embed("**Timeout:** The game took too long to load or Delta failed to execute."), view=None)
            return

        progress_embed.description = f"{LOADING_EMOJI} Dump complete! Compressing files..."
        await interaction.edit_original_response(embed=progress_embed, view=None)

        temp_dir = f"./temp/{uuid.uuid4()}"
        os.makedirs(temp_dir, exist_ok=True)
        zip_path = os.path.join(temp_dir, f"SaveGame_{place_id}.zip")
        files_to_zip = []
        
        map_size = ""
        size_file = os.path.join(SHARED_FOLDER_DIR, "map_size.txt")
        if os.path.exists(size_file):
            with open(size_file, "r") as f:
                map_size = f.read().strip()

        try:
            for filename in os.listdir(SHARED_FOLDER_DIR):
                if filename.endswith((".rbxl", ".rbxlx", ".rbxm")):
                    src = os.path.join(SHARED_FOLDER_DIR, filename)
                    dst = os.path.join(temp_dir, filename)
                    shutil.copy(src, dst)
                    files_to_zip.append(dst)
            
            with zipfile.ZipFile(zip_path, 'w') as z:
                for file_path in files_to_zip:
                    z.write(file_path, arcname=os.path.basename(file_path))
            
            exec_time = round(time.time() - start_time, 2)
            final_settings = "\n".join([f"{CHECK_EMOJI if v else CROSS_EMOJI} {k}" for k, v in settings.items()])
            size_line = f"\n🗺️ About {map_size} studs successfully saved" if map_size else ""
            
            success_embed = get_success_embed(
                f"**Game:** {job['game_name']} `[{place_id}]`\n\n"
                f"**Settings:**\n{final_settings}\n{size_line}\n\n"
                f"Time taken: `{exec_time}s` | discord.gg/savegame",
                job['thumbnail']
            )

            size_mb = os.path.getsize(zip_path) / (1024 * 1024)
            
            # --- GOFILE BACKUP LOGIC ---
            if size_mb > 25.0:
                gofile_url = await upload_to_gofile(zip_path)
                if gofile_url:
                    success_embed.description += f"\n\n{FOLDER_EMOJI} **File exceeds 25MB.** Download via Gofile: [Click Here]({gofile_url})"
                    await interaction.edit_original_response(embed=success_embed)
                else:
                    await interaction.edit_original_response(
                        embed=get_error_embed(f"**File is too large ({round(size_mb, 2)}MB) and Gofile backup failed.**\n\nDiscord's limit is 25MB.")
                    )
            else:
                await interaction.edit_original_response(
                    embed=success_embed, 
                    file=discord.File(zip_path, filename=f"{job['game_name']}.zip")
                )

        except Exception as e:
            await interaction.edit_original_response(embed=get_error_embed(f"**Failed to process files:**\n`{str(e)}`"))
        
        finally:
            if os.path.exists(zip_path): os.remove(zip_path)
            for file in files_to_zip:
                if os.path.exists(file): os.remove(file)
            if os.path.exists(temp_dir): os.rmdir(temp_dir)


# --- Bot Setup ---
save_manager = SaveManager()

class DecompilerBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=discord.Intents.all())

    async def setup_hook(self):
        await self.tree.sync()

bot = DecompilerBot()

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}!")

@bot.tree.command(name="savegame", description="Saves a Roblox game (DM Only).")
@app_commands.describe(
    placeid="The Roblox Place ID to save",
    serverid="Optional specific Server ID to join"
)
async def savegame(interaction: discord.Interaction, placeid: str, serverid: str = None):
    if interaction.guild is not None:
        await interaction.response.send_message(embed=get_warning_embed("This command only works in Direct Messages (DMs)."), ephemeral=True)
        return

    await interaction.response.send_message(f"{LOADING_EMOJI} Fetching game information...")
    await asyncio.sleep(1.0)

    game_name, thumbnail, warning = await get_game_info(placeid)
    main_view = MainMenuView(placeid, serverid, game_name, thumbnail, warning)
    
    await interaction.edit_original_response(content=None, embed=main_view.build_embed(), view=main_view)

bot.run(os.getenv("TOKEN"))
