-- Simulated frame hierarchy. Also exports draw commands for a preview of the actual callbacks.
local nodes,byName={},{}
local methods={}
local noop=function()end
for _,k in ipairs({"SetMovable","EnableMouse","SetClampedToScreen","RegisterForDrag","SetFrameStrata",
"SetJustifyV","SetWordWrap","SetAutoFocus","SetTextInsets","SetFocus","SetMaxLetters","ClearFocus","HighlightText",
"StartMoving","StopMovingOrSizing","SetOwner","AddLine","SetFontObject","ClearAllPoints"}) do methods[k]=noop end
function methods:RegisterEvent(e) self.events[e]=true end
function methods:UnregisterEvent(e) self.events[e]=nil end
function methods:SetSize(w,h) self.w=w self.h=h end
function methods:SetWidth(w) assert(w>0) self.w=w end
function methods:GetWidth() return self.w end
function methods:GetHeight() return self.h end
function methods:GetCenter() return 900,490 end
function methods:SetScript(k,cb) self.scripts[k]=cb end
function methods:run(k,...) if self.scripts[k] then return self.scripts[k](self,...) end end
function methods:SetPoint(a,rel,b,x,y) self.x=x self.y=-y self.point=a end
function methods:Show() self.shown=true end
function methods:IsShown() return self.shown end
function methods:Hide() if self.shown then self.shown=false self:run("OnHide") end end
function methods:SetJustifyH(v) self.align=v end
function methods:SetText(v) self.text=v end
function methods:GetText() return self.text or "" end
local failArt=false
function methods:SetTexture(v) self.asset=v:match("Art\\(.*)%.tga");assert(self.asset,v);return true end
function methods:IsObjectLoaded() return not (failArt and self.asset=="Vale") end
function methods:SetTexCoord(l,r,t,b) self.uvx=r self.uvy=b self.uvl=l self.uvt=t end
function methods:SetAlpha(v) self.alpha=v end
local function color(r,g,b) return ("%02x%02x%02x"):format(math.floor(r*255+.5),math.floor(g*255+.5),math.floor(b*255+.5)) end
function methods:SetTextColor(...) self.color=color(...) end
function methods:SetColorTexture(...) self.color=color(...) end
local function new(kind,parent,layer,font)
    local o=setmetatable({kind=kind,parent=parent,layer=layer or "",font=font,events={},scripts={},shown=true,
        x=0,y=0,order=#nodes+1,children={}}, {__index=methods})
    nodes[#nodes+1]=o
    if parent then parent.children[#parent.children+1]=o end
    return o
end
function methods:CreateTexture(_,layer,template,sublevel)
    assert((sublevel or 0)>=-8 and (sublevel or 0)<=7)
    local o=new("img",self,layer)
    o.sub=sublevel or 0
    return o
end
function methods:CreateFontString(_,layer,font) return new("text",self,layer,font) end
function CreateFrame(kind,name,parent)
    local o=new(kind,parent)
    if name then assert(not byName[name]);byName[name]=o end
    return o
end
UIParent=new("Frame")
UIParent:SetSize(1920,1080)
GameTooltip=new("Frame")
SlashCmdList={}
GameFontNormal="GameFontNormal"
local now,onTaxi,fighting,ticker=0,false,false
function GetTime() return now end
function UnitOnTaxi(unit) assert(unit=="player");return onTaxi end
function InCombatLockdown() return fighting end
C_Timer={NewTicker=function(dt,cb) assert(dt==.35);ticker=cb return {} end}
local ns={}
for _,file in ipairs({"Core","Trail","Scenery","Companion"}) do
    assert(loadfile("PocketCompanion/"..file..".lua"))("PocketCompanion",ns)
end
local function emit(e,...)
    for _,o in ipairs(nodes) do if o.events[e] then o:run("OnEvent",e,...) end end
end
local function check(v,msg) assert(v,msg) end
local mode=os.getenv("PC_DEMO")
local preview=mode=="render"
if mode=="reload" then onTaxi=true;PocketCompanionDB={berries=4,name="Sleet"} end
if mode=="upgrade" or mode=="render" then
    PocketCompanionDB={name="Pip",berries=0,best=20,xp=150,auto=true,scarf=0,rides=0}
end
emit("ADDON_LOADED","Other")
assert(ticker==nil)
emit("ADDON_LOADED","PocketCompanion")
emit("PLAYER_ENTERING_WORLD")
local main,mini,db,cmd=byName.PocketCompanionPanel,byName.PocketCompanionMini,PocketCompanionDB,SlashCmdList.POCKETCOMPANION
local duration=0
local function step(t)
    local n=math.ceil(t*30)
    for i=1,n do
        local dt=t/n
        now=now+dt
        duration=duration+dt
        if duration>=.35 then duration=duration-.35;ticker() end
        for _,o in ipairs({main,mini}) do if o.shown then o:run("OnUpdate",dt) end end
    end
end
local function find(name)
    for _,v in ipairs(main.children) do
        if v.kind=="Button" and v.shown then
            if v.text and v.text.text==name then return v end
            if name=="pet" and v.w==108 then return v end
            if name=="target" and v.w==48 then return v end
        end
    end
end
local function click(name)
    assert(main.shown)
    local b=assert(find(name),"Missing button "..name)
    b:run("OnClick")
end
local order={BACKGROUND=1,BORDER=2,ARTWORK=3,OVERLAY=4}
local function dump(parent,dx,dy,f)
    local list={}
    for _,o in ipairs(parent.children) do if o.shown then list[#list+1]=o end end
    table.sort(list,function(a,b)
        local ka,kb=order[a.layer] or 5,order[b.layer] or 5
        if ka~=kb then return ka<kb end
        if (a.sub or 0)~=(b.sub or 0) then return (a.sub or 0)<(b.sub or 0) end
        return a.order>b.order
    end)
    for _,o in ipairs(list) do
        local x,y=dx+o.x,dy+o.y
        if o.kind=="Button" or o.kind=="EditBox" then dump(o,x,y,f)
        else f:write(table.concat({o.kind,x,y,o.w,o.h,o.color or "ffffff",o.asset or "-",o.font or "-",o.align or "-",o.uvx or 1,o.uvy or 1,o.alpha or 1,o.text or "-",o.uvl or 0,o.uvt or 0},"\t"),"\n") end
    end
end
local function verifyLayers()
    local fills,scene,fox={}
    for _,o in ipairs(main.children) do
        if o.kind=="img" and o.w>=384 and o.h>=216 and o.color then fills[#fills+1]=o end
        if o.asset=="Vale" then scene=o end
        if o.asset and o.asset:match("^Fox%d+") then fox=o end
    end
    assert(#fills==3 and scene and fox)
    local function priority(o) return 20*order[o.layer]+(o.sub or 0) end
    assert(priority(fills[1])<priority(fills[2]) and priority(fills[2])<priority(fills[3]))
    assert(priority(fills[3])<priority(scene) and priority(scene)<priority(fox))
    assert(scene.uvx*512==384 and scene.uvy*256==216)
    return scene
end
local background=verifyLayers()
local function activeRun()
    for _,v in ipairs(main.children) do if v.w==384 and v.h==216 and v.kind=="Button" and v.shown then return v end end
end
local function pilot()
    local field=activeRun()
    if not field then return end
    local jump=false
    for _,o in ipairs(field.children) do
        if o.shown and o.asset=="Crystal" and o.x>132 and o.x<143 then jump=true end
    end
    if jump then field:run("OnClick") end
end
if mode=="upgrade" then
    assert(db.best==20 and db.berries==0 and db.scarf==0 and db.rides==0 and db.auto)
    local lv,xp,_,stage=ns.Core.progress(db)
    assert(lv==6 and xp==0 and stage==2 and db.home==1 and db.locations==1)
    cmd("show")
    failArt=true
    step(3)
    assert(not background.shown)
    local painted=0
    for _,o in ipairs(main.children) do
        if o.layer=="BORDER" and (o.sub or 0)<0 and o.shown and o.color then painted=painted+1 end
    end
    assert(painted>100)
    cmd("art");assert(db.simple and not background.shown)
    failArt=false
    cmd("art");assert(not db.simple and background.shown)
    assert(db.xp==150 and db.best==20)
    click("Trail run");step(2)
    click("Pause");step(50);assert(find("Resume"));click("Resume")
    fighting=true;emit("PLAYER_REGEN_DISABLED");step(60)
    fighting=false;emit("PLAYER_REGEN_ENABLED");assert(find("Resume"))
    click("Resume");step(1);click("End run")
    assert(db.runBest>0 and not activeRun())
    assert(db.best==20 and db.locations==1)
    click("Trail run");step(18)
    assert(not activeRun() and db.locations==1)
    click("Trail run")
    for i=1,46*30 do pilot();step(1/30) end
    assert(not activeRun() and db.sunwing and db.home==3 and db.locations==3)
    assert(db.best==20 and db.runBest>300)
    click("Suncrest   >");assert(background.asset=="Vale")
    click("Starvale   >");assert(background.asset=="Aurora")
    click("Frostfall   >");assert(background.asset=="Sunset")
    local saved=ns.Core.load(db)
    assert(saved.best==20 and saved.runBest==db.runBest and saved.sunwing and saved.locations==3)
    print("PASS layer order, fallback, level 6 save, pauses, defeat, victory, 3 biomes and Sunwing")
    return
end
if preview then
    math.randomseed(101)
    local f=assert(io.open("test/draw.tsv","w"))
    local function snapshot(dt,delay)
        step(dt)
        f:write("frame\t",delay or 14,"\n")
        dump(main,0,0,f)
    end
    onTaxi=true;emit("PLAYER_CONTROL_LOST")
    snapshot(.15,110)
    click("Scarf   None")
    click("Trail run")
    for i=1,46*30 do
        pilot();step(1/30)
        if i%3==0 and (i>=36 and i<=91 or i>=480 and i<=524 or i>=1005 and i<=1050) then snapshot(0,10) end
    end
    assert(db.sunwing)
    for i=1,10 do snapshot(.13) end
    snapshot(.13,120)
    f:close()
    print("Preview exported")
    return
end
if mode=="reload" then
    assert(db.name=="Sleet" and main.shown and db.berries==4)
    onTaxi=false;step(2.5)
    assert(not main.shown and db.rides==0 and db.berries==4)
    print("Reload test passed")
    return
end
assert(mini.shown and not main.shown and db.berries==3)
emit("PLAYER_CONTROL_LOST")
assert(not main.shown)
mini:run("OnClick")
assert(main.shown and not mini.shown)
click("pet")
click("Feed berry")
assert(db.xp==3 and db.berries==2)
click("Scarf   None")
assert(db.scarf==1)
click("Rename")
local edit
for _,o in ipairs(main.children) do if o.kind=="EditBox" then edit=o end end
assert(edit.shown)
edit:SetText("|n");click("Save")
assert(edit.shown and db.name=="Pip")
edit:SetText("Ember");edit:run("OnEnterPressed")
assert(not edit.shown and db.name=="Ember")
click("Catch stars")
click("target")
assert(not find("target"))
step(.4);click("target")
click("Pause");step(18)
assert(db.best==0 and find("Resume"))
click("Resume");step(16)
assert(db.best==2 and db.xp==9 and db.berries==3 and find("Catch stars"))
step(4);assert(db.xp==9)
click("X")
assert(mini.shown and not main.shown)
onTaxi=true;step(.5)
assert(main.shown)
click("Catch stars");click("target");step(.5)
onTaxi=false;step(.5);onTaxi=true;step(.5)
assert(main.shown and db.rides==0)
emit("PLAYER_LEAVING_WORLD")
onTaxi=false;step(4);onTaxi=true
emit("PLAYER_ENTERING_WORLD")
assert(main.shown and db.rides==0 and find("Resume"))
click("Resume")
onTaxi=false;step(2.2)
assert(not main.shown and mini.shown and db.rides==1 and db.berries==4)
step(40)
mini:run("OnClick");assert(find("Resume"))
click("Resume");step(.4)
fighting=true;emit("PLAYER_REGEN_DISABLED")
assert(not main.shown and not mini.shown)
step(21)
fighting=false;emit("PLAYER_REGEN_ENABLED")
assert(main.shown and find("Resume"))
click("End round")
assert(db.xp==12 and db.berries==5)
onTaxi=true;step(.7);onTaxi=false;step(2.5)
assert(main.shown and db.rides==2)
click("Taxi   On");click("X")
onTaxi=true;step(.7);assert(not main.shown)
onTaxi=false;step(2.5);assert(db.rides==3)
cmd("auto");assert(db.auto)
onTaxi=true;step(.5);click("X");step(5);assert(not main.shown)
onTaxi=false;step(2.5);assert(db.rides==4)
mini:run("OnDragStart");mini:run("OnDragStop")
assert(db.anchor.x==-60 and db.anchor.y==-50)
cmd("reset");assert(not db.anchor and db.xp==12)
cmd("hide");assert(not main.shown and not mini.shown)
onTaxi=true;step(1);assert(not main.shown and not mini.shown)
onTaxi=false;step(2.5)
cmd("show");assert(main.shown)
for i=1,15 do
    click("Catch stars")
    for n=1,9 do click("target");step(.5) end
    click("End round")
end
assert(db.xp==270 and db.best==9 and ns.Core.scarves(db)==3)
local before=db.berries
click("Feed berry");assert(db.berries==before)
print("UI tests passed, all forms, game, rename, drag, combat, taxi, zoning, hide, auto, caps")
