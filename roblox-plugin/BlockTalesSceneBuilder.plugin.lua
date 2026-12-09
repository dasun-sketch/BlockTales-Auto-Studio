-- BlockTales Auto Studio · Roblox Studio Scene Builder
-- Install as a local Studio plugin. Enable HTTP Requests in Game Settings > Security.
local HttpService = game:GetService("HttpService")
local Selection = game:GetService("Selection")
local ChangeHistoryService = game:GetService("ChangeHistoryService")
local toolbar = plugin:CreateToolbar("BlockTales")
local button = toolbar:CreateButton("Build Story", "Generate staged Roblox scenes from a BlockTales project", "rbxassetid://4458901886")
button.ClickableWhenViewportHidden = true

local API = "http://127.0.0.1:8000"
local COLORS = {
    ["BT-001"] = {hair=Color3.fromRGB(235,235,229), shirt=Color3.fromRGB(25,27,31), accent=Color3.fromRGB(194,54,63)},
    ["BT-002"] = {hair=Color3.fromRGB(112,72,43), shirt=Color3.fromRGB(20,125,133), accent=Color3.fromRGB(235,235,229)},
    ["BT-003"] = {hair=Color3.fromRGB(35,32,31), shirt=Color3.fromRGB(180,43,52), accent=Color3.fromRGB(20,20,22)},
    ["BT-004"] = {hair=Color3.fromRGB(55,48,45), shirt=Color3.fromRGB(55,110,190), accent=Color3.fromRGB(60,60,65)},
}
local function part(parent, name, size, cf, color, material)
    local p=Instance.new("Part"); p.Name=name; p.Size=size; p.CFrame=cf
    p.Anchored=true; p.TopSurface=Enum.SurfaceType.Smooth; p.BottomSurface=Enum.SurfaceType.Smooth
    p.Color=color; p.Material=material or Enum.Material.SmoothPlastic; p.Parent=parent
    return p
end
local function label(parent, text, offset)
    local gui=Instance.new("BillboardGui"); gui.Name="SceneLabel"; gui.Size=UDim2.fromOffset(360,64)
    gui.StudsOffset=offset or Vector3.new(0,8,0); gui.AlwaysOnTop=true; gui.Parent=parent
    local t=Instance.new("TextLabel"); t.Size=UDim2.fromScale(1,1); t.BackgroundColor3=Color3.fromRGB(15,18,25)
    t.BackgroundTransparency=.18; t.TextColor3=Color3.new(1,1,1); t.TextScaled=true
    t.Font=Enum.Font.GothamBold; t.TextWrapped=true; t.Text=text; t.Parent=gui
end
local function makeCharacter(parent, castId, position, emotion)
    local palette=COLORS[castId] or COLORS["BT-001"]
    local model=Instance.new("Model"); model.Name=castId; model.Parent=parent
    local root=part(model,"HumanoidRootPart",Vector3.new(2,2,1),CFrame.new(position),Color3.fromRGB(45,45,50))
    root.Transparency=1; model.PrimaryPart=root
    local torso=part(model,"Torso",Vector3.new(2,2.2,1),CFrame.new(position+Vector3.new(0,2.1,0)),palette.shirt)
    local head=part(model,"Head",Vector3.new(1.65,1.5,1.4),CFrame.new(position+Vector3.new(0,4,0)),Color3.fromRGB(231,207,181))
    part(model,"Hair",Vector3.new(1.8,.45,1.5),head.CFrame*CFrame.new(0,.82,0),palette.hair)
    part(model,"LeftArm",Vector3.new(.65,2,.7),CFrame.new(position+Vector3.new(-1.32,2.1,0)),palette.shirt)
    part(model,"RightArm",Vector3.new(.65,2,.7),CFrame.new(position+Vector3.new(1.32,2.1,0)),palette.shirt)
    part(model,"LeftLeg",Vector3.new(.75,1.8,.8),CFrame.new(position+Vector3.new(-.48,.3,0)),Color3.fromRGB(48,50,55))
    part(model,"RightLeg",Vector3.new(.75,1.8,.8),CFrame.new(position+Vector3.new(.48,.3,0)),Color3.fromRGB(48,50,55))
    local face=Instance.new("Decal"); face.Name="face"; face.Face=Enum.NormalId.Front
    face.Texture="rbxasset://textures/face.png"; face.Parent=head
    model:PivotTo(CFrame.new(position))
    return model
end
local function buildScene(root, scene, cast, index)
    local origin=Vector3.new((index-1)*115,0,0)
    local folder=Instance.new("Folder"); folder.Name=string.format("Scene_%02d_%s",index,string.gsub(scene.beat or "Beat","%W","")); folder.Parent=root
    local base=part(folder,"Stage",Vector3.new(100,1,80),CFrame.new(origin),Color3.fromRGB(47,61,74),Enum.Material.Concrete)
    local sky=part(folder,"Backdrop",Vector3.new(100,45,2),CFrame.new(origin+Vector3.new(0,23,-36)),Color3.fromRGB(86,121,151),Enum.Material.SmoothPlastic)
    sky.Transparency=.08
    local road=part(folder,"Road",Vector3.new(100,.2,18),CFrame.new(origin+Vector3.new(0,.62,15)),Color3.fromRGB(48,49,54),Enum.Material.Asphalt)
    for x=-42,42,12 do
        part(folder,"RoadMark",Vector3.new(5,.08,.35),CFrame.new(origin+Vector3.new(x,.78,15)),Color3.fromRGB(238,222,170))
    end
    -- Distinct lightweight location dressing from natural-language location cues.
    local loc=string.lower(scene.location or "")
    if string.find(loc,"school") or string.find(loc,"classroom") then
        for x=-28,28,14 do
            part(folder,"SchoolWindow",Vector3.new(10,8,.4),CFrame.new(origin+Vector3.new(x,8,-34)),Color3.fromRGB(91,166,192),Enum.Material.Glass).Transparency=.25
        end
        part(folder,"Blackboard",Vector3.new(24,10,.6),CFrame.new(origin+Vector3.new(0,12,-31)),Color3.fromRGB(28,68,58))
        part(folder,"TeacherDesk",Vector3.new(12,3,5),CFrame.new(origin+Vector3.new(0,2,0)),Color3.fromRGB(115,78,51),Enum.Material.Wood)
    elseif string.find(loc,"house") or string.find(loc,"bedroom") then
        part(folder,"House",Vector3.new(34,22,24),CFrame.new(origin+Vector3.new(0,11,-25)),Color3.fromRGB(177,143,111),Enum.Material.Brick)
        part(folder,"Roof",Vector3.new(38,3,28),CFrame.new(origin+Vector3.new(0,23,-25)),Color3.fromRGB(80,52,49),Enum.Material.Slate)
    else
        for x=-35,35,18 do
            part(folder,"TownBuilding",Vector3.new(12,18,12),CFrame.new(origin+Vector3.new(x,9,-29)),Color3.fromRGB(116+(x%2)*8,126,139),Enum.Material.Concrete)
        end
        part(folder,"StreetLamp",Vector3.new(.5,14,.5),CFrame.new(origin+Vector3.new(38,7,5)),Color3.fromRGB(35,38,42),Enum.Material.Metal)
    end
    local castIds=scene.characters or {"BT-001"}
    local positions={Vector3.new(-8,1,2),Vector3.new(8,1,2),Vector3.new(-18,1,7),Vector3.new(18,1,7),Vector3.new(0,1,-10)}
    for i,id in ipairs(castIds) do
        makeCharacter(folder,id,origin+positions[((i-1)%#positions)+1],nil)
    end
    local anchor=part(folder,"CameraAnchor",Vector3.new(1,1,1),CFrame.lookAt(origin+Vector3.new(0,8,35),origin+Vector3.new(0,4,0)),Color3.new(1,1,1))
    anchor.Transparency=1; anchor.CanCollide=false
    label(anchor,string.format("%02d · %s\n%s",index,scene.beat or "Scene",scene.location or ""),Vector3.new(0,5,0))
    local action=Instance.new("StringValue"); action.Name="ActionDirection"; action.Value=scene.action or ""; action.Parent=folder
    local narration=Instance.new("StringValue"); narration.Name="Narration"; narration.Value=scene.narration or ""; narration.Parent=folder
    local duration=Instance.new("NumberValue"); duration.Name="Duration"; duration.Value=scene.duration or 8; duration.Parent=folder
    return folder
end
local function installDirector(root)
    local scripts=game:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts")
    if not scripts then scripts=Instance.new("StarterPlayerScripts"); scripts.Parent=game:GetService("StarterPlayer") end
    local old=scripts:FindFirstChild("BlockTalesCameraDirector"); if old then old:Destroy() end
    local source=[[
local TweenService=game:GetService("TweenService")
local RunService=game:GetService("RunService")
local Players=game:GetService("Players")
local player=Players.LocalPlayer
local camera=workspace.CurrentCamera
local root=workspace:WaitForChild("BlockTalesGenerated",30)
if not root then return end
local scenes={}
for _,item in ipairs(root:GetChildren()) do if item:IsA("Folder") then table.insert(scenes,item) end end
table.sort(scenes,function(a,b) return a.Name<b.Name end)
camera.CameraType=Enum.CameraType.Scriptable
for _,scene in ipairs(scenes) do
    local anchor=scene:FindFirstChild("CameraAnchor")
    local duration=scene:FindFirstChild("Duration")
    if anchor then
        local seconds=duration and duration.Value or 8
        camera.CFrame=anchor.CFrame*CFrame.new(0,0,0)
        task.wait(.4)
        local target=anchor.CFrame*CFrame.new(0,0,-2)
        TweenService:Create(camera,TweenInfo.new(math.max(2,seconds-.5),Enum.EasingStyle.Sine,Enum.EasingDirection.InOut),{CFrame=target}):Play()
        task.wait(seconds)
    end
end
camera.CameraType=Enum.CameraType.Custom
]]
    local scriptObj=Instance.new("LocalScript"); scriptObj.Name="BlockTalesCameraDirector"; scriptObj.Source=source; scriptObj.Parent=scripts
end

local widget=plugin:CreateDockWidgetPluginGui("BlockTalesBuilder",DockWidgetPluginGuiInfo.new(Enum.InitialDockState.Float,false,false,360,220,300,180))
widget.Title="BlockTales Scene Builder"
local frame=Instance.new("Frame"); frame.Size=UDim2.fromScale(1,1); frame.BackgroundColor3=Color3.fromRGB(22,27,36); frame.Parent=widget
local idBox=Instance.new("TextBox"); idBox.PlaceholderText="BlockTales project ID"; idBox.Text="1"; idBox.Size=UDim2.new(1,-24,0,38); idBox.Position=UDim2.fromOffset(12,14); idBox.TextSize=16; idBox.Parent=frame
local status=Instance.new("TextLabel"); status.Size=UDim2.new(1,-24,0,58); status.Position=UDim2.fromOffset(12,60); status.BackgroundTransparency=1; status.TextColor3=Color3.new(1,1,1); status.TextWrapped=true; status.Text="Start BlockTales Studio first, then enter a project ID."; status.Parent=frame
local build=Instance.new("TextButton"); build.Size=UDim2.new(1,-24,0,42); build.Position=UDim2.fromOffset(12,130); build.Text="GENERATE ROBLOX SCENES"; build.TextSize=15; build.Font=Enum.Font.GothamBold; build.BackgroundColor3=Color3.fromRGB(155,45,58); build.TextColor3=Color3.new(1,1,1); build.Parent=frame
local function generate()
    local projectId=tonumber(idBox.Text)
    if not projectId or projectId<1 then status.Text="Enter a valid numeric project ID."; return end
    status.Text="Connecting to BlockTales…"
    local ok,response=pcall(function()
        return HttpService:RequestAsync({Url=API.."/api/roblox/manifest/"..tostring(math.floor(projectId)),Method="GET",Headers={["Accept"]="application/json"}})
    end)
    if not ok or not response.Success then status.Text="Could not load story. Check BlockTales is running and HTTP Requests are enabled. "..tostring(response and response.StatusCode or ""); return end
    local decodedOk,data=pcall(function() return HttpService:JSONDecode(response.Body) end)
    if not decodedOk or type(data.scenes)~="table" or #data.scenes==0 then status.Text="The project has no valid scene manifest."; return end
    local old=workspace:FindFirstChild("BlockTalesGenerated"); if old then old:Destroy() end
    local root=Instance.new("Folder"); root.Name="BlockTalesGenerated"; root.Parent=workspace
    local previous=ChangeHistoryService:GetWaypoint("Before BlockTales generation")
    for index,scene in ipairs(data.scenes) do buildScene(root,scene,data.cast or {},index) end
    installDirector(root)
    Selection:Set({root})
    ChangeHistoryService:SetWaypoint("BlockTales scenes generated")
    status.Text=string.format("Built %d scenes for “%s”. Press Play to preview the camera sequence.",#data.scenes,data.title or "your story")
end
build.MouseButton1Click:Connect(generate)
button.Click:Connect(function() widget.Enabled=not widget.Enabled end)
