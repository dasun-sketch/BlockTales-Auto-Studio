-- BlockTales Auto Studio · Cinematic Roblox Builder (experimental)
-- Builds articulated R6-style actors and plays a data-driven scene/action/camera timeline.
-- Requires the local BlockTales API and Studio HTTP Requests permission.
local HttpService = game:GetService("HttpService")
local Selection = game:GetService("Selection")
local ChangeHistoryService = game:GetService("ChangeHistoryService")
local Players = game:GetService("Players")

local API = "http://127.0.0.1:8000"
local toolbar = plugin:CreateToolbar("BlockTales Cinematic")
local button = toolbar:CreateButton("Build Cinematic", "Build articulated story scenes with action and camera cues", "rbxassetid://4458901886")
button.ClickableWhenViewportHidden = true

local PALETTES = {
    ["BT-001"] = {hair=Color3.fromRGB(235,235,229), shirt=Color3.fromRGB(25,27,31), accent=Color3.fromRGB(194,54,63)},
    ["BT-002"] = {hair=Color3.fromRGB(112,72,43), shirt=Color3.fromRGB(20,125,133), accent=Color3.fromRGB(235,235,229)},
    ["BT-003"] = {hair=Color3.fromRGB(35,32,31), shirt=Color3.fromRGB(180,43,52), accent=Color3.fromRGB(20,20,22)},
    ["BT-004"] = {hair=Color3.fromRGB(55,48,45), shirt=Color3.fromRGB(55,110,190), accent=Color3.fromRGB(60,60,65)},
}
local function paletteFor(id, index)
    if PALETTES[id] then return PALETTES[id] end
    local colors = {
        {hair=Color3.fromRGB(60,45,38),shirt=Color3.fromRGB(80,130,180),accent=Color3.fromRGB(235,220,190)},
        {hair=Color3.fromRGB(30,30,35),shirt=Color3.fromRGB(160,75,70),accent=Color3.fromRGB(240,220,180)},
        {hair=Color3.fromRGB(190,170,130),shirt=Color3.fromRGB(70,125,85),accent=Color3.fromRGB(240,230,210)},
    }
    return colors[((index-1)%#colors)+1]
end
local function makePart(parent, name, size, cf, color, material, anchored)
    local p=Instance.new("Part")
    p.Name=name; p.Size=size; p.CFrame=cf; p.Color=color
    p.Material=material or Enum.Material.SmoothPlastic
    p.Anchored=(anchored ~= false); p.CanCollide=false
    p.TopSurface=Enum.SurfaceType.Smooth; p.BottomSurface=Enum.SurfaceType.Smooth
    p.Parent=parent
    return p
end
local function addMotor(parent, name, part0, part1, c0, c1)
    local m=Instance.new("Motor6D")
    m.Name=name; m.Part0=part0; m.Part1=part1; m.C0=c0; m.C1=c1; m.Parent=parent
    return m
end
local function makeR6(parent, actorId, actorName, position, palette)
    local model=Instance.new("Model"); model.Name=actorName or actorId; model:SetAttribute("ActorId",actorId); model.Parent=parent
    local rootCF=CFrame.new(position+Vector3.new(0,3,0))
    local root=makePart(model,"HumanoidRootPart",Vector3.new(2,2,1),rootCF,Color3.fromRGB(35,35,38),Enum.Material.SmoothPlastic,true)
    root.Transparency=1; root.CanCollide=false
    local torso=makePart(model,"Torso",Vector3.new(2,2,1),rootCF,palette.shirt,Enum.Material.SmoothPlastic,false)
    local head=makePart(model,"Head",Vector3.new(2,1,1),rootCF*CFrame.new(0,1.5,0),Color3.fromRGB(231,207,181),Enum.Material.SmoothPlastic,false)
    local leftArm=makePart(model,"Left Arm",Vector3.new(1,2,1),rootCF*CFrame.new(-1.5,0,0),palette.shirt,Enum.Material.SmoothPlastic,false)
    local rightArm=makePart(model,"Right Arm",Vector3.new(1,2,1),rootCF*CFrame.new(1.5,0,0),palette.shirt,Enum.Material.SmoothPlastic,false)
    local leftLeg=makePart(model,"Left Leg",Vector3.new(1,2,1),rootCF*CFrame.new(-0.5,-2,0),Color3.fromRGB(48,50,55),Enum.Material.SmoothPlastic,false)
    local rightLeg=makePart(model,"Right Leg",Vector3.new(1,2,1),rootCF*CFrame.new(0.5,-2,0),Color3.fromRGB(48,50,55),Enum.Material.SmoothPlastic,false)
    for _,p in ipairs({torso,head,leftArm,rightArm,leftLeg,rightLeg}) do p.Massless=true end
    addMotor(root,"RootJoint",root,torso,CFrame.new(),CFrame.new())
    local joints=Instance.new("Folder"); joints.Name="Joints"; joints.Parent=model
    addMotor(joints,"Neck",torso,head,CFrame.new(0,1,0),CFrame.new(0,-0.5,0))
    addMotor(joints,"LeftShoulder",torso,leftArm,CFrame.new(-1,0.5,0),CFrame.new(0,0.5,0))
    addMotor(joints,"RightShoulder",torso,rightArm,CFrame.new(1,0.5,0),CFrame.new(0,0.5,0))
    addMotor(joints,"LeftHip",torso,leftLeg,CFrame.new(-0.5,-1,0),CFrame.new(0,1,0))
    addMotor(joints,"RightHip",torso,rightLeg,CFrame.new(0.5,-1,0),CFrame.new(0,1,0))
    local hair=makePart(model,"Hair",Vector3.new(2.05,0.35,1.1),rootCF*CFrame.new(0,2.05,0),palette.hair,Enum.Material.SmoothPlastic,false)
    hair.Massless=true
    local hairWeld=Instance.new("WeldConstraint"); hairWeld.Part0=head; hairWeld.Part1=hair; hairWeld.Parent=hair
    local face=Instance.new("Decal"); face.Name="face"; face.Face=Enum.NormalId.Front
    face.Texture="rbxasset://textures/face.png"; face.Parent=head
    local emblem=makePart(model,"ChestEmblem",Vector3.new(0.28,0.35,0.05),rootCF*CFrame.new(0,0.25,-0.53),palette.accent,Enum.Material.Neon,false)
    emblem.Massless=true
    local emblemWeld=Instance.new("WeldConstraint"); emblemWeld.Part0=torso; emblemWeld.Part1=emblem; emblemWeld.Parent=emblem
    local hum=Instance.new("Humanoid"); hum.DisplayDistanceType=Enum.HumanoidDisplayDistanceType.None
    hum.WalkSpeed=0; hum.JumpPower=0; hum.AutoRotate=false; hum.BreakJointsOnDeath=false; hum.Parent=model
    model.PrimaryPart=root
    return model
end
local function buildEnvironment(folder, location, origin)
    local loc=string.lower(location or "")
    makePart(folder,"Ground",Vector3.new(100,1,80),CFrame.new(origin),Color3.fromRGB(92,105,100),Enum.Material.Grass,true)
    local wallColor=Color3.fromRGB(205,197,176)
    if string.find(loc,"school") or string.find(loc,"classroom") then
        makePart(folder,"SchoolWall",Vector3.new(72,24,2),CFrame.new(origin+Vector3.new(0,12,-28)),Color3.fromRGB(190,194,187),Enum.Material.Brick,true)
        makePart(folder,"Blackboard",Vector3.new(22,9,0.5),CFrame.new(origin+Vector3.new(0,10,-26.8)),Color3.fromRGB(30,72,60),Enum.Material.SmoothPlastic,true)
        makePart(folder,"TeacherDesk",Vector3.new(10,2.5,4),CFrame.new(origin+Vector3.new(0,1.75,-18)),Color3.fromRGB(116,78,49),Enum.Material.Wood,true)
        for row=1,3 do for col=-2,2 do
            makePart(folder,"StudentDesk",Vector3.new(5,1.5,3),CFrame.new(origin+Vector3.new(col*9,1.25,4+row*7)),Color3.fromRGB(125,88,56),Enum.Material.Wood,true)
        end end
    elseif string.find(loc,"bedroom") or string.find(loc,"house") or string.find(loc,"living") or string.find(loc,"home") then
        makePart(folder,"InteriorWall",Vector3.new(72,24,2),CFrame.new(origin+Vector3.new(0,12,-28)),wallColor,Enum.Material.SmoothPlastic,true)
        makePart(folder,"BedOrSofa",Vector3.new(18,3,7),CFrame.new(origin+Vector3.new(0,2,-12)),Color3.fromRGB(72,94,125),Enum.Material.Fabric,true)
        makePart(folder,"SideTable",Vector3.new(4,3,4),CFrame.new(origin+Vector3.new(13,1.8,-12)),Color3.fromRGB(105,72,49),Enum.Material.Wood,true)
        makePart(folder,"Lamp",Vector3.new(1,5,1),CFrame.new(origin+Vector3.new(13,5.5,-12)),Color3.fromRGB(230,202,130),Enum.Material.Neon,true)
    elseif string.find(loc,"forest") or string.find(loc,"woods") then
        for x=-36,36,12 do for z=-25,25,16 do
            makePart(folder,"TreeTrunk",Vector3.new(2,10,2),CFrame.new(origin+Vector3.new(x,5,z-15)),Color3.fromRGB(93,67,45),Enum.Material.Wood,true)
            local crown=makePart(folder,"TreeCrown",Vector3.new(10,10,10),CFrame.new(origin+Vector3.new(x,12,z-15)),Color3.fromRGB(69,125,76),Enum.Material.Grass,true)
            crown.Shape=Enum.PartType.Ball
        end end
    elseif string.find(loc,"prison") or string.find(loc,"basement") or string.find(loc,"cell") then
        makePart(folder,"CellWall",Vector3.new(72,24,2),CFrame.new(origin+Vector3.new(0,12,-28)),Color3.fromRGB(76,82,89),Enum.Material.Concrete,true)
        for x=-18,18,4 do makePart(folder,"CellBar",Vector3.new(0.35,12,0.35),CFrame.new(origin+Vector3.new(x,6,-10)),Color3.fromRGB(105,112,120),Enum.Material.Metal,true) end
    else
        makePart(folder,"Backdrop",Vector3.new(100,36,2),CFrame.new(origin+Vector3.new(0,18,-36)),Color3.fromRGB(126,158,180),Enum.Material.SmoothPlastic,true)
        for x=-35,35,18 do
            makePart(folder,"TownBuilding",Vector3.new(12,18,12),CFrame.new(origin+Vector3.new(x,9,-27)),Color3.fromRGB(171,151,126),Enum.Material.Brick,true)
            makePart(folder,"Roof",Vector3.new(14,3,14),CFrame.new(origin+Vector3.new(x,19,-27)),Color3.fromRGB(92,64,59),Enum.Material.Slate,true)
        end
    end
end
local function installDirector(root)
    local scripts=game:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts")
    if not scripts then scripts=Instance.new("StarterPlayerScripts"); scripts.Parent=game:GetService("StarterPlayer") end
    local old=scripts:FindFirstChild("BlockTalesCinematicDirector"); if old then old:Destroy() end
    local source=[[
local HttpService=game:GetService("HttpService")
local RunService=game:GetService("RunService")
local TweenService=game:GetService("TweenService")
local camera=workspace.CurrentCamera
local root=workspace:WaitForChild("BlockTalesCinematicGenerated",30)
if not root then return end
local scenes=root:GetChildren()
table.sort(scenes,function(a,b) return a.Name<b.Name end)
local offsets={
 WIDE=Vector3.new(0,8,27), MEDIUM=Vector3.new(0,6,17), CLOSE_UP=Vector3.new(0,4.5,9),
 LOW_ANGLE=Vector3.new(0,3,19), OVERHEAD=Vector3.new(0,24,0), OTS=Vector3.new(5,6,13)
}
local function getActorMap(scene)
 local map={}
 for _,item in ipairs(scene:GetChildren()) do
  if item:IsA("Model") and item:GetAttribute("ActorId") then map[item:GetAttribute("ActorId")]=item end
 end
 return map
end
local function setPose(actor,action,elapsed,intensity)
 local joints=actor:FindFirstChild("Joints"); if not joints then return end
 local ls=joints:FindFirstChild("LeftShoulder"); local rs=joints:FindFirstChild("RightShoulder")
 local lh=joints:FindFirstChild("LeftHip"); local rh=joints:FindFirstChild("RightHip")
 local neck=joints:FindFirstChild("Neck")
 for _,m in ipairs(joints:GetChildren()) do if m:IsA("Motor6D") then m.Transform=CFrame.new() end end
 local amp=intensity or 1
 local phase=elapsed*7
 if action=="WALK" or action=="RUN" then
  local speed=action=="RUN" and 13 or 8
  local swing=math.sin(phase*(action=="RUN" and 1.35 or 1))*amp
  if ls then ls.Transform=CFrame.Angles(swing*0.75,0,0.12) end
  if rs then rs.Transform=CFrame.Angles(-swing*0.75,0,-0.12) end
  if lh then lh.Transform=CFrame.Angles(-swing*0.9,0,0) end
  if rh then rh.Transform=CFrame.Angles(swing*0.9,0,0) end
 elseif action=="POINT" then
  if rs then rs.Transform=CFrame.Angles(-1.1,0,-0.85) end
  if neck then neck.Transform=CFrame.Angles(-0.12,0,0) end
 elseif action=="SHOCK" then
  if ls then ls.Transform=CFrame.Angles(0,0,-2.25) end
  if rs then rs.Transform=CFrame.Angles(0,0,2.25) end
  if neck then neck.Transform=CFrame.Angles(-0.25,0,0) end
 elseif action=="CHEER" or action=="WAVE" then
  if ls then ls.Transform=CFrame.Angles(0,0,-2.0) end
  if rs then rs.Transform=CFrame.Angles(0,0,2.0+math.sin(phase)*0.25) end
 elseif action=="CRY" then
  if neck then neck.Transform=CFrame.Angles(0.35,0,0) end
  if ls then ls.Transform=CFrame.Angles(0.4,0,-0.25) end
  if rs then rs.Transform=CFrame.Angles(0.4,0,0.25) end
 elseif action=="PUNCH" then
  if rs then rs.Transform=CFrame.Angles(-1.7,0,-0.2) end
 elseif action=="TALK" then
  if rs then rs.Transform=CFrame.Angles(math.sin(phase)*0.18,0,-0.22) end
  if neck then neck.Transform=CFrame.Angles(math.sin(phase*0.5)*0.06,0,0) end
 elseif action=="SIT" then
  if lh then lh.Transform=CFrame.Angles(-1.25,0,0) end
  if rh then rh.Transform=CFrame.Angles(-1.25,0,0) end
  if ls then ls.Transform=CFrame.Angles(0,0,-0.15) end
  if rs then rs.Transform=CFrame.Angles(0,0,0.15) end
 elseif action=="JUMP" then
  if ls then ls.Transform=CFrame.Angles(0,0,-2.3) end
  if rs then rs.Transform=CFrame.Angles(0,0,2.3) end
  if lh then lh.Transform=CFrame.Angles(-0.55,0,0) end
  if rh then rh.Transform=CFrame.Angles(0.55,0,0) end
 elseif action=="FALL" then
  if ls then ls.Transform=CFrame.Angles(0,0,-1.5) end
  if rs then rs.Transform=CFrame.Angles(0,0,1.5) end
  if lh then lh.Transform=CFrame.Angles(0.8,0,0) end
  if rh then rh.Transform=CFrame.Angles(-0.8,0,0) end
  if neck then neck.Transform=CFrame.Angles(0.5,0,0) end
 elseif action=="HUG" then
  if ls then ls.Transform=CFrame.Angles(-0.35,0,-1.05) end
  if rs then rs.Transform=CFrame.Angles(-0.35,0,1.05) end
 elseif action=="PICK_UP" or action=="OPEN" then
  if ls then ls.Transform=CFrame.Angles(-1.0,0,-0.25) end
  if rs then rs.Transform=CFrame.Angles(-1.0,0,0.25) end
 elseif action=="LOOK" or action=="TURN" then
  if neck then neck.Transform=CFrame.Angles(0,math.sin(phase*0.35)*0.5,0) end
 elseif action=="SHRUG" then
  if ls then ls.Transform=CFrame.Angles(0,0,-1.1) end
  if rs then rs.Transform=CFrame.Angles(0,0,1.1) end
 elseif action=="DODGE" then
  if ls then ls.Transform=CFrame.Angles(-0.8,0,-0.65) end
  if rs then rs.Transform=CFrame.Angles(-0.8,0,0.65) end
  if neck then neck.Transform=CFrame.Angles(0,0,0.35) end
 elseif action=="LAUGH" then
  if ls then ls.Transform=CFrame.Angles(math.sin(phase)*0.2,0,-0.25) end
  if rs then rs.Transform=CFrame.Angles(-math.sin(phase)*0.2,0,0.25) end
  if neck then neck.Transform=CFrame.Angles(math.sin(phase)*0.12,0,0) end
 elseif action=="FEAR" then
  if ls then ls.Transform=CFrame.Angles(0,0,-1.4) end
  if rs then rs.Transform=CFrame.Angles(0,0,1.4) end
  if neck then neck.Transform=CFrame.Angles(-0.18,0,0) end
 elseif action=="STAND" then
  if neck then neck.Transform=CFrame.Angles(-0.08,0,0) end
 else
  if ls then ls.Transform=CFrame.Angles(math.sin(phase)*0.035,0,0.05) end
  if rs then rs.Transform=CFrame.Angles(-math.sin(phase)*0.035,0,-0.05) end
  if neck then neck.Transform=CFrame.Angles(math.sin(phase*0.5)*0.025,0,0) end
 end
end
local function shotCFrame(actor,shot)
 local rootPart=actor and actor:FindFirstChild("HumanoidRootPart")
 local head=actor and actor:FindFirstChild("Head")
 local focus=(head and head.Position) or (rootPart and rootPart.Position) or Vector3.new()
 local framing=shot.framing or "MEDIUM"
 local offset=offsets[framing] or offsets.MEDIUM
 local move=shot.camera_action or "LOCKED"
 if move=="PUSH_IN" then offset=offset*0.72 elseif move=="PULL_OUT" then offset=offset*1.35 end
 if move=="ORBIT" then offset=Vector3.new(offset.Z,offset.Y,0) end
 return CFrame.lookAt(focus+offset,focus)
end
camera.CameraType=Enum.CameraType.Scriptable
for _,scene in ipairs(scenes) do
 local actorMap=getActorMap(scene)
 local dataValue=scene:FindFirstChild("DirectorData")
 local data={}
 if dataValue then pcall(function() data=HttpService:JSONDecode(dataValue.Value) end) end
 local actors=data.actors or {}
 local mainId=(data.actions and data.actions[1] and data.actions[1].actor_id) or (actors[1] and actors[1].actor_id)
 local mainActor=actorMap[mainId] or actorMap[next(actorMap)]
 local duration=data.duration_seconds or 8
 local start=os.clock()
 local connection=RunService.RenderStepped:Connect(function()
  local elapsed=os.clock()-start
  for actorId,actor in pairs(actorMap) do
   local active=nil
   for _,event in ipairs(data.actions or {}) do
    if event.actor_id==actorId and elapsed >= (event.start_seconds or 0) and elapsed <= ((event.start_seconds or 0)+(event.duration_seconds or duration)) then active=event; break end
   end
   local action=active and active.action or ((data.audio and #data.audio.dialogue>0) and "TALK" or "IDLE")
   setPose(actor,action,elapsed,active and active.intensity or 1)
   if action=="WALK" or action=="RUN" then
    local base=actor:GetAttribute("BaseCFrame")
    if typeof(base)=="CFrame" then
     local progress=math.clamp((elapsed-(active.start_seconds or 0))/math.max(0.1,active.duration_seconds or 1),0,1)
     local distance=action=="RUN" and 9 or 5
     actor.HumanoidRootPart.CFrame=base*CFrame.new(0,0,-distance*progress)
    end
   end
  end
 end)
 local shots=data.shots or {}
 if #shots==0 then shots={{framing="WIDE",camera_action="LOCKED",duration_seconds=duration}} end
 for _,shot in ipairs(shots) do
  local focusActor=mainActor
  local target=shotCFrame(focusActor,shot)
  local move=shot.camera_action or "LOCKED"
  local seconds=math.max(0.5,math.min(8,shot.duration_seconds or duration))
  local tracking=nil
  if move=="LOCKED" then
   camera.CFrame=target
  elseif move=="TRACKING" then
   camera.CFrame=target
   tracking=RunService.RenderStepped:Connect(function()
    camera.CFrame=shotCFrame(focusActor,shot)
   end)
  elseif move=="ORBIT" then
   local began=os.clock()
   tracking=RunService.RenderStepped:Connect(function()
    local t=math.clamp((os.clock()-began)/seconds,0,1)
    local pivot=focusActor and focusActor:GetPivot().Position or target.Position
    local angle=t*math.rad(48)
    local radius=18
    local position=pivot+Vector3.new(math.sin(angle)*radius,5,math.cos(angle)*radius)
    camera.CFrame=CFrame.lookAt(position,pivot+Vector3.new(0,2,0))
   end)
  elseif move=="PAN" or move=="TILT" then
   local finish=target
   if move=="PAN" then finish=target*CFrame.new(8,0,0)
   elseif move=="TILT" then finish=target*CFrame.new(0,5,0) end
   camera.CFrame=target
   TweenService:Create(camera,TweenInfo.new(seconds,Enum.EasingStyle.Sine,Enum.EasingDirection.InOut),{CFrame=finish}):Play()
  else
   local finish=target
   if move=="PUSH_IN" then camera.CFrame=target*CFrame.new(0,0,-8)
   elseif move=="PULL_OUT" then camera.CFrame=target*CFrame.new(0,0,8) end
   TweenService:Create(camera,TweenInfo.new(math.min(1.5,seconds*0.3),Enum.EasingStyle.Sine,Enum.EasingDirection.Out),{CFrame=finish}):Play()
  end
  task.wait(seconds)
  if tracking then tracking:Disconnect() end
 end
 connection:Disconnect()
end
camera.CameraType=Enum.CameraType.Custom
]]
    local localScript=Instance.new("LocalScript"); localScript.Name="BlockTalesCinematicDirector"
    localScript.Source=source; localScript.Parent=scripts
end

local widget=plugin:CreateDockWidgetPluginGui("BlockTalesCinematicBuilder",DockWidgetPluginGuiInfo.new(Enum.InitialDockState.Float,false,false,380,240,320,190))
widget.Title="BlockTales Cinematic Builder"
local frame=Instance.new("Frame"); frame.Size=UDim2.fromScale(1,1); frame.BackgroundColor3=Color3.fromRGB(22,27,36); frame.Parent=widget
local idBox=Instance.new("TextBox"); idBox.PlaceholderText="BlockTales project ID"; idBox.Text="1"; idBox.Size=UDim2.new(1,-24,0,38); idBox.Position=UDim2.fromOffset(12,14); idBox.TextSize=16; idBox.Parent=frame
local status=Instance.new("TextLabel"); status.Size=UDim2.new(1,-24,0,72); status.Position=UDim2.fromOffset(12,60); status.BackgroundTransparency=1; status.TextColor3=Color3.new(1,1,1); status.TextWrapped=true; status.Text="Start BlockTales Studio, enable HTTP Requests, then enter a project ID."; status.Parent=frame
local build=Instance.new("TextButton"); build.Size=UDim2.new(1,-24,0,42); build.Position=UDim2.fromOffset(12,150); build.Text="BUILD CINEMATIC SCENES"; build.TextSize=15; build.Font=Enum.Font.GothamBold; build.BackgroundColor3=Color3.fromRGB(155,45,58); build.TextColor3=Color3.new(1,1,1); build.Parent=frame
local function generate()
    local projectId=tonumber(idBox.Text)
    if not projectId or projectId<1 then status.Text="Enter a valid numeric project ID."; return end
    status.Text="Connecting to BlockTales…"
    local ok,response=pcall(function()
        return HttpService:RequestAsync({Url=API.."/api/roblox/manifest/"..tostring(math.floor(projectId)),Method="GET",Headers={["Accept"]="application/json"}})
    end)
    if not ok or not response.Success then status.Text="Could not load story. Check BlockTales and HTTP Requests. "..tostring(response and response.StatusCode or ""); return end
    local decodedOk,data=pcall(function() return HttpService:JSONDecode(response.Body) end)
    if not decodedOk or type(data.scenes)~="table" or #data.scenes==0 then status.Text="The project has no valid scene manifest."; return end
    local old=workspace:FindFirstChild("BlockTalesCinematicGenerated"); if old then old:Destroy() end
    local root=Instance.new("Folder"); root.Name="BlockTalesCinematicGenerated"; root.Parent=workspace
    for index,scene in ipairs(data.scenes) do
        local origin=Vector3.new((index-1)*130,0,0)
        local folder=Instance.new("Folder"); folder.Name=string.format("Scene_%02d_%s",index,string.gsub(scene.beat or "Beat","%W","")); folder.Parent=root
        buildEnvironment(folder,scene.location or "Blocktown",origin)
        local castById={}
        for _,entry in ipairs(data.cast or {}) do castById[entry.id]=entry end
        local actorIds=scene.characters or {"BT-001"}
        local positions={Vector3.new(-7,0,2),Vector3.new(7,0,2),Vector3.new(-17,0,7),Vector3.new(17,0,7),Vector3.new(0,0,-8)}
        for actorIndex,actorId in ipairs(actorIds) do
            local info=castById[actorId] or {name=actorId}
            local actor=makeR6(folder,actorId,info.name,origin+positions[((actorIndex-1)%#positions)+1],paletteFor(actorId,actorIndex))
            actor:SetAttribute("BaseCFrame",actor.HumanoidRootPart.CFrame)
        end
        local director=scene.director or {duration_seconds=scene.duration or 8,actors={},actions={},shots={{framing="WIDE",camera_action="LOCKED",duration_seconds=scene.duration or 8}},audio={dialogue=scene.dialogue or {},sfx=scene.sfx or {}}}
        local value=Instance.new("StringValue"); value.Name="DirectorData"; value.Value=HttpService:JSONEncode(director); value.Parent=folder
        local nameplate=Instance.new("BillboardGui"); nameplate.Size=UDim2.fromOffset(320,48); nameplate.StudsOffset=Vector3.new(0,8,0); nameplate.AlwaysOnTop=true; nameplate.Parent=folder:FindFirstChildWhichIsA("Model") and folder:FindFirstChildWhichIsA("Model"):FindFirstChild("Head")
        if nameplate.Parent then
            local label=Instance.new("TextLabel"); label.Size=UDim2.fromScale(1,1); label.BackgroundTransparency=1; label.TextColor3=Color3.new(1,1,1); label.TextStrokeTransparency=0.2; label.Font=Enum.Font.GothamBold; label.TextScaled=true; label.Text=scene.beat or ("SCENE "..index); label.Parent=nameplate
        else nameplate:Destroy() end
    end
    installDirector(root)
    Selection:Set({root})
    ChangeHistoryService:SetWaypoint("BlockTales cinematic scenes generated")
    status.Text=string.format("Built %d scenes with articulated R6 actors and timeline cues. Press Play to preview.",#data.scenes)
end
build.MouseButton1Click:Connect(generate)
button.Click:Connect(function() widget.Enabled=not widget.Enabled end)
