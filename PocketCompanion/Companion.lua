local addon, NS = ...
local C = NS.Core
local R=NS.Trail
local ART = "Interface\\AddOns\\"..addon.."\\Art\\"
local W,H,SECONDS = 396,460,15
local db, main, mini, sync, minimize, show, setPos, tick, cancelEdit
local world, combat, flight, autoOpened, manual, absent, boarded = false,false,false,false,false
local round, clock, mood, untilTime, pat = nil,0,"",0,0
local forms = {"Frost kit","Snowtail","Aurora"}
local styles = {"None","Cherry","Honey","Plum"}
local navy, dark, tile, rim = "17182e","0d1024","29294b","514975"
local sun, cream, muted, mint = "ffd580","fff3d8","c3c1e1","88ead8"

local function rgb(s)
    return tonumber(s:sub(1,2),16)/255,tonumber(s:sub(3,4),16)/255,tonumber(s:sub(5,6),16)/255
end
local function place(o,parent,x,y,w,h)
    o:SetPoint("TOPLEFT",parent,"TOPLEFT",x,-y)
    o:SetSize(w,h)
    return o
end
local function move(o,parent,x,y)
    o:ClearAllPoints()
    o:SetPoint("TOPLEFT",parent,"TOPLEFT",x,-y)
end
local function box(parent,x,y,w,h,color,layer,priority)
    local o=place(parent:CreateTexture(nil,layer or "BACKGROUND",nil,priority or 0),parent,x,y,w,h)
    o:SetColorTexture(rgb(color))
    return o
end
local function icon(parent,file,x,y,w,h,layer)
    local o=place(parent:CreateTexture(nil,layer or "ARTWORK"),parent,x,y,w,h)
    if file then o:SetTexture(ART..file..".tga") end
    return o
end
local function label(parent,x,y,w,h,font,color,align)
    local t=place(parent:CreateFontString(nil,"OVERLAY",font or "GameFontNormal"),parent,x,y,w,h)
    t:SetTextColor(rgb(color or cream))
    t:SetJustifyH(align or "CENTER")
    t:SetJustifyV("MIDDLE")
    t:SetWordWrap(false)
    return t
end
local function visible(o,b) if b then o:Show() else o:Hide() end end
local function button(parent,x,y,w,h,txt,action,accent)
    local b=place(CreateFrame("Button",nil,parent),parent,x,y,w,h)
    box(b,0,2,w,h-2,accent and "9b5b3c" or dark)
    box(b,0,0,w,h-3,accent and "ffe8a7" or rim,"BORDER")
    b.bg=box(b,1,1,w-2,h-5,accent and sun or tile,"ARTWORK")
    b.text=label(b,2,-1,w-4,h-2,accent and "GameFontNormalLarge" or "GameFontNormal",accent and dark or cream)
    b.text:SetText(txt)
    b:SetScript("OnEnter",function() b.bg:SetColorTexture(rgb(accent and "ffe9ac" or "444570")) end)
    b:SetScript("OnLeave",function() b.bg:SetColorTexture(rgb(accent and sun or tile)) end)
    b:SetScript("OnClick",action)
    return b
end
local function say(s) print("|cffffd580Pocket Companion|r  "..s) end
local function react(msg,happy,seconds)
    mood,untilTime=msg,clock+(seconds or 4)
    if happy then pat=clock+0.88 end
    sync()
end
local function unlocked(before)
    local level,_,_,stage=C.progress(db)
    if stage>before then return "Grew into "..forms[stage].."!  "..styles[stage+1].." scarf unlocked." end
    if level==10 and db.xp==270 then return "Max level! Keep playing for a new best." end
end

-- Paused rounds live only in this play session. The clock ticks solely while playing.
local function finishRound()
    if not round then return end
    if round.trail then
        local run=round
        round=nil
        local before=C.scarves(db)
        local xp,fruit,best,opened,wing=C.bankTrail(db,run)
        local line=(best and "New best!   " or "")..run.score.." points    +"..xp.." XP    +"..fruit.." berries"
        if wing then line="Sunwing joined you!   "..run.score.." points"
        elseif opened then line=R.names[run.land].." unlocked!   "..run.score.." points"
        elseif run.won then line="Trail complete!   "..run.score.." points    +"..xp.." XP"
        elseif run.lives==0 and run.land==1 then line=run.score.." points. Jump just before the crystals!"
        else line=unlocked(before) or line end
        react(line,run.score>0,6)
        return
    end
    local n=round.n
    round=nil
    local before=C.scarves(db)
    local xp,fruit,best=C.finish(db,n)
    local line=n==0 and "Try again! Click the big gold star." or
        (best and "New best!  " or "")..n.." stars   +"..xp.." XP   +"..fruit..(fruit==1 and " berry" or " berries")
    react(unlocked(before) or line,n>0,6)
end
local function nextStar()
    local x,y
    -- Keep a fresh target away from the preceding click and the fox's eyes.
    for i=1,12 do
        x=math.random(31,365)
        y=math.random(76,220)
        if (x<147 or x>243 or y<104) and
           (not round.x or (x-round.x)^2+(y-round.y)^2>72^2) then break end
        x=nil
    end
    round.x,round.y=x or ((round.x or 0)>190 and 64 or 321),y
    round.age=0
end
local function play()
    if round then
        round.pause=not round.pause
    else
        round={n=0,left=SECONDS,pause=false}
        nextStar()
    end
    sync()
end
local function dash()
    if not round then
        round=R.new()
        sync()
    elseif round.trail then R.jump(round) end
end
local function cycleHome()
    db.home=1+db.home%db.locations
    local message=({"Reach 15 seconds to unlock Frostfall.","Reach 30 seconds to unlock Suncrest.",
         db.sunwing and "All homes unlocked. Sunwing lives here!" or "Finish the trail to meet Sunwing."})[db.locations]
    react(message,false)
end
local function feed()
    if round then finishRound() return end
    local before,old=C.scarves(db),db.xp
    if not C.feed(db) then
        react(db.xp>=270 and "Fully grown! A pat always makes "..db.name.." happy." or "Catch stars or take a flight to earn berries.",false)
    else
        react(unlocked(before) or (db.name.." loved that!   +"..(db.xp-old).." XP"),true)
    end
end
local function pet()
    if round then return end
    local lines={" leans into your hand."," does a happy little hop."," gives your hand a lick."," wiggles both ears."}
    react(db.name..lines[math.random(#lines)],true)
end
local function toggleAuto()
    db.auto=not db.auto
    if not db.auto and autoOpened then manual,autoOpened=true,false end
    react(db.auto and "Your companion will open on your next flight." or "Automatic opening on flights is off.",false)
end

-- Register ordinary cosmetic UI only. No templates, macros or action bindings.
local function build()
    main=CreateFrame("Frame","PocketCompanionPanel",UIParent)
    mini=CreateFrame("Button","PocketCompanionMini",UIParent)
    main:Hide()
    mini:Hide()
    main:SetSize(W,H)
    mini:SetSize(72,72)
    main:SetFrameStrata("DIALOG")
    mini:SetFrameStrata("MEDIUM")
    for _,f in ipairs({main,mini}) do
        f:SetMovable(true)
        f:EnableMouse(true)
        f:SetClampedToScreen(true)
        f:RegisterForDrag("LeftButton")
        f:SetScript("OnDragStart",function(self) self.moving=true self:StartMoving() end)
        f:SetScript("OnDragStop",function(self)
            if not self.moving then return end
            self:StopMovingOrSizing()
            self.moving=false
            local x,y=self:GetCenter()
            if x and y then
                db.anchor={point="CENTER",x=x-UIParent:GetWidth()/2,y=y-UIParent:GetHeight()/2}
            end
            setPos()
        end)
        f:SetScript("OnHide",function(self)
            if self.moving then self:StopMovingOrSizing() self.moving=false end
        end)
    end
    setPos=function()
        for _,f in ipairs({main,mini}) do
            local a=db.anchor
            f:ClearAllPoints()
            if a then f:SetPoint(a.point,UIParent,a.point,a.x,a.y)
            elseif f==main then f:SetPoint("RIGHT",UIParent,"RIGHT",-44,0)
            else f:SetPoint("RIGHT",UIParent,"RIGHT",-84,-92) end
        end
    end
    setPos()
    -- Do not rely on texture creation order. Keep every opaque panel fill
    -- strictly behind the backdrop, even when the client batches textures.
    box(main,0,0,W,H,"090e22","BACKGROUND",-3)
    box(main,2,2,W-4,H-4,"b58256","BACKGROUND",-2)
    box(main,3,3,W-6,H-6,navy,"BACKGROUND",-1)
    box(main,6,40,384,1,"876453","BORDER")
    box(main,6,258,384,1,"876453","BORDER")
    icon(main,"Star",14,10,23,23)
    local header=label(main,44,5,221,32,"GameFontNormalLarge",sun,"LEFT")
    header:SetText("Pocket Companion")
    icon(main,"Berry",291,11,20,20)
    local fruit=label(main,315,8,35,26,"GameFontNormal",cream,"LEFT")
    local close=button(main,356,8,28,30,"X",function() minimize() end)
    local scene=NS.landscape(main,ART)
    local view=NS.trailView(main,ART,dash)
    local home=button(main,14,50,111,30,"",cycleHome)
    local motes={}
    for i=1,7 do motes[i]=icon(main,"Star",0,0,7+i%4,7+i%4) end
    local fox=icon(main,nil,138,110,128,128)
    local cloth=icon(main,nil,138,110,128,128,"OVERLAY")
    local tiny=icon(mini,nil,0,0,72,72)
    local band=icon(mini,nil,0,0,72,72,"OVERLAY")
    local heart=icon(main,"Heart",226,111,24,24,"OVERLAY")
    local wing=icon(main,nil,253,108,44,44,"OVERLAY")
    local touch=place(CreateFrame("Button",nil,main),main,150,120,108,116)
    touch:SetScript("OnClick",pet)
    local target=place(CreateFrame("Button",nil,main),main,30,70,48,48)
    local star=icon(target,"Star",2,2,44,44)
    target:SetScript("OnClick",function()
        if not round or round.pause or round.age<0 or round.left<=0 then return end
        round.n=round.n+1
        pat=clock+.43
        nextStar()
        round.age=-.25
        sync()
    end)
    local name=label(main,18,264,183,31,"GameFontNormalLarge",cream,"LEFT")
    local level=label(main,192,265,186,30,"GameFontNormal",sun,"RIGHT")
    box(main,18,299,258,12,dark,"BORDER")
    local xp=box(main,20,301,254,8,mint,"ARTWORK")
    local value=label(main,278,294,100,22,"GameFontNormal",mint,"RIGHT")
    local status=label(main,12,317,372,28,"GameFontNormal",muted)
    local foot=label(main,16,411,364,32,"GameFontNormal",muted)
    local eat=button(main,18,351,104,49,"Feed berry",feed)
    local start=button(main,130,351,104,49,"Catch stars",play)
    local trail=button(main,242,351,136,49,"Trail run",dash,true)
    local style=button(main,18,411,130,34,"",function()
        local n=C.cycle(db)
        local hint=({"Honey unlocks at level 3.","Plum unlocks at level 8.","All scarves unlocked!"})[C.scarves(db)]
        react((n==0 and "No scarf" or styles[n+1].." scarf").."   "..hint,false)
    end)
    local auto=button(main,262,411,116,34,"",toggleAuto)
    local edit=place(CreateFrame("EditBox",nil,main),main,27,411,185,34)
    edit:SetAutoFocus(false)
    edit:SetFontObject(GameFontNormal)
    edit:SetMaxLetters(14)
    edit:SetTextInsets(8,5,0,0)
    box(edit,0,0,185,32,dark)
    edit:Hide()
    cancelEdit=function() edit:ClearFocus() edit:Hide() end
    local function saveName()
        if not C.rename(db,edit:GetText()) then
            react("Use 1-14 letters, spaces, apostrophes or dashes.",false)
            edit:SetFocus()
            return
        end
        cancelEdit()
        react("Meet "..db.name.."!",true)
    end
    local rename=button(main,156,411,98,34,"Rename",function()
        edit:Show()
        edit:SetText(db.name)
        edit:SetFocus()
        edit:HighlightText()
        sync()
    end)
    local save=button(main,221,411,69,34,"Save",saveName)
    local back=button(main,299,411,79,34,"Cancel",function() cancelEdit() sync() end)
    edit:SetScript("OnEnterPressed",saveName)
    edit:SetScript("OnEscapePressed",function() cancelEdit() sync() end)
    mini:SetScript("OnClick",function() show(false) end)
    mini:SetScript("OnEnter",function(self)
        GameTooltip:SetOwner(self,"ANCHOR_LEFT")
        GameTooltip:SetText(db.name.."   Level "..C.progress(db))
        GameTooltip:AddLine("Click to visit. Drag to move.",1,1,1)
        GameTooltip:AddLine("/pocket hide to put away",0.7,0.8,1)
        GameTooltip:Show()
    end)
    mini:SetScript("OnLeave",function() GameTooltip:Hide() end)
    local lastArt,lastScarf,rest,lastTenth,lastWing
    local function animate()
        local stage=C.scarves(db)
        local inRun=round and round.trail
        scene(inRun and round.land or db.home,db.simple,clock)
        view(round,db.scarf)
        visible(fox,not inRun)
        visible(wing,db.sunwing and not round)
        if db.sunwing and not round then
            local wingpose=math.floor(clock*5)%2
            if lastWing~=wingpose then
                wing:SetTexture(ART.."Wing"..wingpose..".tga")
                lastWing=wingpose
            end
            move(wing,main,262+18*math.sin(clock*1.9),117+9*math.cos(clock*3))
        end
        for i,t in ipairs(motes) do
            visible(t,not round)
            if not round and main:IsShown() then
                move(t,main,14+i*45+9*math.cos(i*5+clock),93+(i*i*23)%136+8*math.sin(i+clock))
                t:SetAlpha(.52+.46*math.sin(clock*2+i*7))
            end
        end
        local happy=pat>clock and main:IsShown()
        local phase=clock%4.7
        local pose=happy and 3 or (phase>4.5 and 2 or math.floor(clock*1.35)%2)
        local frame=stage*10+pose
        local scarf=db.scarf*10+pose%2
        if frame~=lastArt then
            lastArt=frame
            local file=ART.."Fox"..frame..".tga"
            fox:SetTexture(file)
            tiny:SetTexture(file)
        end
        if lastScarf~=scarf then
            lastScarf=scarf
            visible(band,db.scarf>0)
            if db.scarf>0 then
                local file=ART.."Scarf"..scarf..".tga"
                cloth:SetTexture(file)
                band:SetTexture(file)
            end
        end
        visible(cloth,not inRun and db.scarf>0)
        local lift=happy and math.floor(12*math.abs(math.sin((pat-clock)*7))) or 0
        if rest~=lift then
            move(fox,main,138,110-lift)
            move(cloth,main,138,110-lift)
            rest=lift
        end
        visible(heart,happy and not round)
        if happy and not round then move(heart,main,226,80+30*(pat-clock)) end
        local active=round and not inRun and not round.pause and round.age>=0
        visible(target,active)
        if active then
            move(target,main,round.x-24,round.y-24+5*math.sin(round.age*5))
            star:SetAlpha(.88+.12*math.cos(round.age*9))
        end
    end

    local function bar(amt,text)
        visible(xp,amt>0)
        xp:SetWidth(math.max(1,math.floor(254*amt+.5)))
        value:SetText(text)
    end
    local function runReadout()
        local r=round
        name:SetText(R.names[r.land].."    "..r.land.."/3")
        level:SetText(r.score.." pts     Best "..db.runBest)
        bar(r.time/R.length,("%.1f / 45 s"):format(r.time))
        if r.pause then
            status:SetText("Paused. Resume when you're ready.")
            foot:SetText("End early to keep your points and berries.")
        else
            local nextGoal=({"15s unlocks Frostfall","30s unlocks Suncrest","45s to meet Sunwing"})[r.land]
            if db.locations>r.land then nextGoal=R.names[r.land+1].." in "..math.ceil(r.land*15-r.time).."s" end
            if db.sunwing and r.land==3 then nextGoal="Finish for a 100-point bonus" end
            status:SetText(r.stars..(r.stars==1 and " star    " or " stars    ")..r.chain.." streak    "..nextGoal)
            foot:SetText(r.flash>0 and "Ouch! Jump a little earlier over the crystals." or
                (r.chain>=4 and "Collect 8 in a row to recover a heart!" or "Click the scene or Jump to clear the crystals."))
        end
    end
    sync=function()
        local lv,filled,total,stage=C.progress(db)
        local editing=edit:IsShown()
        visible(eat,not editing)
        visible(start,not editing)
        visible(home,not round and not editing)
        home.text:SetText(R.names[db.home].."   >")
        visible(trail,not editing and (not round or round.trail and not round.pause))
        trail.text:SetText(round and "Jump" or "Trail run")
        start:SetWidth(round and (not round.trail or round.pause) and 248 or 104)
        start.text:SetWidth(start:GetWidth()-4)
        visible(touch,not round and not editing)
        for _,b in ipairs({style,rename,auto}) do visible(b,not round and not editing) end
        visible(save,editing)
        visible(back,editing)
        visible(foot,round or editing)
        if editing then
            foot:ClearAllPoints()
            foot:SetPoint("TOPLEFT",main,"TOPLEFT",16,-360)
            foot:SetText("Choose a name for your fox, up to 14 letters.")
        elseif round then
            foot:ClearAllPoints()
            foot:SetPoint("TOPLEFT",main,"TOPLEFT",16,-411)
            foot:SetText(round.pause and "You can end early and keep the stars you caught." or
                (lv==10 and "Try to beat your best score!" or "Each star earns 3 XP. Finish a round for berries."))
        end
        fruit:SetText(tostring(db.berries))
        if round and round.trail then
            eat.text:SetText("End run")
            start.text:SetText(round.pause and "Resume" or "Pause")
            runReadout()
        elseif round then
            name:SetText(round.n..(round.n==1 and " star" or " stars"))
            level:SetText("Personal best    "..db.best)
            bar(round.left/SECONDS,("%.1f s"):format(round.left))
            lastTenth=math.ceil(round.left*10)
            status:SetText(round.pause and "Round paused. Pick up where you left off." or "Click the big gold star before it moves!")
            eat.text:SetText("End round")
            start.text:SetText(round.pause and "Resume" or "Pause")
        else
            name:SetText(db.name)
            level:SetText(forms[stage].."     Lv. "..lv)
            bar(filled/total,lv>=10 and "MAX" or filled.." / "..total.." XP")
            local hint=flight and "In flight! Try a 15s catch or a 45s trail run." or "Jump the crystals. Reach 15s to unlock a new home."
            if db.best>0 and db.locations==1 then hint="Best   "..db.best.." stars      Flights together   "..db.rides end
            if db.locations>1 then hint="Trail best   "..db.runBest.."      Flights together   "..db.rides end
            status:SetText(clock<untilTime and mood or hint)
            eat.text:SetText("Feed berry")
            start.text:SetText("Catch stars")
            style.text:SetText("Scarf   "..styles[db.scarf+1])
            auto.text:SetText(db.auto and "Taxi   On" or "Taxi   Off")
        end
        animate()
    end
    tick=function(dt)
        clock=clock+dt
        if round and round.trail and not round.pause and main:IsShown() then
            R.update(round,dt)
            if round.done then finishRound() return end
            runReadout()
        elseif round and not round.pause and main:IsShown() then
            round.left=math.max(0,round.left-dt)
            if round.left==0 then finishRound() return end
            round.age=round.age+dt
            if round.age>math.max(.90,1.68-.05*round.n) then nextStar() end
            if lastTenth~=math.ceil(round.left*10) then
                lastTenth=math.ceil(round.left*10)
                bar(round.left/SECONDS,("%.1f s"):format(round.left))
            end
        end
        if untilTime>0 and clock>=untilTime then untilTime=0 sync() else animate() end
    end
    local function run(self,elapsed)
        self.elapsed=(self.elapsed or 0)+elapsed
        if self.elapsed>=(self==main and (round or pat>clock) and .033 or .10) then
            local delta=self.elapsed
            self.elapsed=0
            tick(delta)
        end
    end
    main:SetScript("OnUpdate",run)
    mini:SetScript("OnUpdate",run)
    sync()
end

local function present()
    local allowed=world and not combat and db.visible
    local expanded=allowed and (manual or autoOpened)
    if not expanded then
        if round then round.pause=true end
        cancelEdit()
    end
    visible(main,expanded)
    visible(mini,allowed and not expanded)
    sync()
end
minimize=function()
    manual,autoOpened=false,false
    present()
end
show=function(byTaxi)
    if combat or not world then return end
    if byTaxi then
        if not db.auto or not db.visible or manual then return end
        autoOpened=true
    else
        manual=true
        autoOpened=false
        db.visible=true
    end
    present()
end
local function command(text)
    local cmd=(text or ""):lower():match("^%s*(.-)%s*$")
    if cmd=="hide" then
        db.visible=false
        minimize()
        say("Tucked away. Type /pocket to bring your fox back.")
    elseif cmd=="auto" then
        toggleAuto()
        say(db.auto and "Auto-open on taxi rides enabled." or "Auto-open on taxi rides disabled.")
    elseif cmd=="art" then
        db.simple=not db.simple
        sync()
        say(db.simple and "Built-in scenery on. Type /pocket art to retry the full artwork." or "Full artwork on.")
    elseif cmd=="reset" then
        db.anchor=nil
        setPos()
        say("Window position reset.")
    elseif cmd=="" or cmd=="show" then
        if combat or not world then say("Your fox will be available out of combat.")
        elseif cmd=="" and main:IsShown() then minimize()
        else show(false) end
    else say("/pocket toggles the panel. Use show, hide, auto, art or reset (position only).") end
end

-- The confirmed taxi flag distinguishes a ride from fear, a mount or a vehicle.
-- Only a ride observed from the ground can yield a berry, never a mid-ride reload.
local function taxi()
    if not db or not world or combat or type(UnitOnTaxi)~="function" then return end
    local now=GetTime()
    if UnitOnTaxi("player") then
        absent=nil
        if not flight then
            flight=true
            show(true)
        end
    elseif flight then
        absent=absent or now
        if now-absent>=1.25 then
            flight,absent=false,nil
            if boarded then C.ride(db) end
            boarded=true
            autoOpened=false
            present()
        end
    else
        boarded=true
    end
end
local event=CreateFrame("Frame")
event:RegisterEvent("ADDON_LOADED")
event:SetScript("OnEvent",function(self,e,id)
    if e=="ADDON_LOADED" then
        if id~=addon or db then return end
        self:UnregisterEvent(e)
        db=C.load(PocketCompanionDB)
        PocketCompanionDB=db
        build()
        SLASH_POCKETCOMPANION1="/pocket"
        SlashCmdList.POCKETCOMPANION=command
        for _,ev in ipairs({"PLAYER_ENTERING_WORLD","PLAYER_LEAVING_WORLD","PLAYER_REGEN_ENABLED",
                      "PLAYER_REGEN_DISABLED","PLAYER_CONTROL_LOST","PLAYER_CONTROL_GAINED"}) do
            self:RegisterEvent(ev)
        end
        self.poll=C_Timer.NewTicker(.35,taxi)
    elseif e=="PLAYER_ENTERING_WORLD" then
        world=true
        combat=InCombatLockdown() and true or false
        present()
        taxi()
    elseif e=="PLAYER_LEAVING_WORLD" then
        world=false
        absent=nil
        present()
    elseif e=="PLAYER_REGEN_DISABLED" then
        combat=true
        present()
    elseif e=="PLAYER_REGEN_ENABLED" then
        combat=false
        present()
        taxi()
    else taxi() end
end)
