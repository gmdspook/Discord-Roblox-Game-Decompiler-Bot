-- Load the terrain-saving USSI fork
local synsaveinstance = loadstring(game:HttpGet("https://raw.githubusercontent.com/verysigmapro/UniversalSynSaveInstance-With-Save-Terrain/refs/heads/main/saveinstance.luau", true), "saveinstance")()

-- Signal the bot that the dump has started
writefile("/sdcard/Pictures/dump_started.txt", "started")

-- Estimate map size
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
    
    local sizeX = 0
    local sizeZ = 0
    if minX ~= math.huge then sizeX = (maxX - minX) / 1000 end
    if minZ ~= math.huge then sizeZ = (maxZ - minZ) / 1000 end
    
    -- Using 'x' instead of '×' so Android doesn't corrupt the text file
    writefile("/sdcard/Pictures/map_size.txt", string.format("%.1fk x %.1fk", sizeX, sizeZ))
end)

-- Dump the map and scripts
local options = {
    noscripts = false,
    NilInstances = true,
    IsolatePlayers = true,
    TreatUnionsAsParts = false,
    IsolateRoots = true,
    IgnoreDefaultProps = true,
    FileName = "/sdcard/Pictures/GameDump.rbxlx"
}
synsaveinstance(options)

-- Extract and save animations
task.wait(2) 
local anims = {}
for _, obj in pairs(game:GetDescendants()) do
    if obj:IsA("Animation") then 
        table.insert(anims, obj) 
    end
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

-- Attempt to recover server scripts
task.wait(2)
local recoveredFolder = Instance.new("Folder")
recoveredFolder.Name = "Recovered ServerScripts"
recoveredFolder.Parent = game:GetService("ServerScriptService")

local notice = Instance.new("StringValue")
notice.Name = "NOTICE"
notice.Value = "This code was recovered from free or creator store models. This may not contain the original modified or unmodified code from the original game."
notice.Parent = recoveredFolder

pcall(function()
    -- Fallback to GetDescendants if getnilinstances isn't supported
    local instances = getnilinstances and getnilinstances() or game:GetDescendants()
    
    for _, obj in pairs(instances) do
        if (obj:IsA("Script") or obj:IsA("ModuleScript")) and obj.Parent == nil then
            local clone = obj:Clone()
            clone.Name = "Recovered_" .. clone.Name
            clone.Parent = recoveredFolder
        end
    end
end)
