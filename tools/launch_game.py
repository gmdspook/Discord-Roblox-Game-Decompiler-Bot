import subprocess

# --- Config ---
ADB_PATH = r"D:\platform-tools\adb.exe"
EMULATOR_IP = "127.0.0.1:5555"

# The game to test
PLACE_ID = "9157400082" 
SERVER_ID = None # Just add a Job ID here to test with a specific server

def launch_game():
    print(f"Connecting to emulator at {EMULATOR_IP}...")
    subprocess.run([ADB_PATH, "connect", EMULATOR_IP], capture_output=True)
    
    if SERVER_ID:
        link = f"roblox://experiences/start?placeId={PLACE_ID}&gameInstanceId={SERVER_ID}"
    else:
        link = f"roblox://placeId={PLACE_ID}"
        
    print(f"Launching game {PLACE_ID}...")
    
    # -f 0x10000000 brings the app to the front
    # com.roblox.client forces it to open the Roblox app specifically
    command = [
        ADB_PATH, "-s", EMULATOR_IP, "shell", "am", "start", 
        "-a", "android.intent.action.VIEW", 
        "-f", "0x10000000", 
        "-d", link, 
        "com.roblox.client"
    ]
    
    result = subprocess.run(command, capture_output=True, text=True)
    
    print("\n--- ADB Output ---")
    print(result.stdout.strip())
    print(result.stderr.strip())
    print("------------------\n")
    
    if "Error" in result.stderr or "Exception" in result.stderr:
        print("❌ Failed to launch. Check the ADB output above.")
    else:
        print("Command sent, Check the emulator screen.")

if __name__ == "__main__":
    launch_game()
