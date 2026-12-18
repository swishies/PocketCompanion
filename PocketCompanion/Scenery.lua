local _, NS = ...
local R=NS.Trail
local files={"Vale","Aurora","Sunset"}
local sky={
    {"26214f","4a3475","80579c","b972aa","ec92a2","ffc49d","625692","344477","192949","285368"},
    {"092548","0e4561","106884","2aa995","6ce6cc","bef5e7","557eac","2b5681","142a58","91c1e3"},
    {"682c57","ad4159","e06054","f38154","ffb65e","ffdd8c","b96b62","723f62","432847","a85b42"}
}

-- Independent, file-free scenery for clients unable to read a backdrop texture.
-- Created lazily. None of these fills share the panel's draw layer.
local function makeBasic(parent)
    local parts={}
    local function rect(x,y,w,h,c,z)
        local t=parent:CreateTexture(nil,"BORDER",nil,z)
        t:SetPoint("TOPLEFT",parent,"TOPLEFT",6+x,-42-y)
        t:SetSize(w,h)
        parts[#parts+1]={t,c}
    end
    for j=1,6 do rect(0,(j-1)*23,384,23,j,-7) end
    rect(0,138,384,78,8,-7)
    for j=1,24 do rect((61*j)%380,(j*j*17)%81,2,2,"fff3ba",-6) end
    rect(289,29,28,36,"ffeeb9",-5)
    rect(285,33,36,28,"ffeeb9",-5)
    for j=0,23 do
        local h=22+math.floor(math.abs(math.sin(j*.46))*62)
        rect(j*16,152-h,16,h,7,-4)
    end
    for j=0,14 do
        local x=j*24+18
        local y=144-((j*5+9)%31)
        for k=1,4 do rect(x-k*4,y+k*9,k*8,12,9,-3) end
        rect(x-3,y+42,6,34,9,-3)
    end
    rect(0,174,384,42,10,-2)
    for j=1,26 do rect((j*31)%369,177+(j*37)%35,5+j%5,2,8,-1) end
    return function(index)
        for _,part in ipairs(parts) do
            local t,k=part[1],part[2]
            if index then
                local s=sky[index][k] or k
                t:SetColorTexture(tonumber(s:sub(1,2),16)/255,tonumber(s:sub(3,4),16)/255,tonumber(s:sub(5,6),16)/255)
                t:Show()
            else t:Hide() end
        end
    end
end

function NS.landscape(parent,art)
    local tex=parent:CreateTexture(nil,"BORDER",nil,1)
    tex:SetPoint("TOPLEFT",parent,"TOPLEFT",6,-42)
    tex:SetSize(384,216)
    local active,basic,manual,since,failed
    local function backup()
        tex:Hide()
        basic=basic or makeBasic(parent)
        basic(active)
    end
    return function(index,simple,time)
        if index~=active or simple~=manual then
            active,manual,since,failed=index,simple,time,false
            if simple then backup() return end
            if basic then basic(nil) end
            tex:Show()
            local loaded=tex:SetTexture(art..files[index]..".tga")
            tex:SetTexCoord(0,384/512,0,216/256)
            if loaded==false then failed=true backup() end
        elseif not simple and not failed and since and time-since>2 then
            since=nil
            if tex.IsObjectLoaded and tex:IsObjectLoaded()==false then failed=true backup() end
        end
    end
end

-- The playfield has a separate frame level, above the painting and below the controls.
function NS.trailView(parent,art,jump)
    local field=CreateFrame("Button",nil,parent)
    field:SetPoint("TOPLEFT",parent,"TOPLEFT",6,-42)
    field:SetSize(384,216)
    field:SetScript("OnClick",jump)
    field:Hide()
    local function at(t,x,y)
        t:ClearAllPoints()
        t:SetPoint("TOPLEFT",field,"TOPLEFT",math.floor(x+.5),-math.floor(y+.5))
    end
    local function image(file,w,h,layer,order)
        local t=field:CreateTexture(nil,layer or "ARTWORK",nil,order or 0)
        if file then t:SetTexture(art..file..".tga") end
        t:SetSize(w,h)
        return t
    end
    local function crop(t,x,y,w,h)
        local a,b=math.max(0,x),math.min(384,x+w)
        if b<=a then t:Hide() return end
        t:SetSize(b-a,h)
        t:SetTexCoord((a-x)/w,(b-x)/w,0,1)
        at(t,a,y)
        t:Show()
    end
    local ground,hearts,pool={},{},{}
    for i=1,4 do ground[i]=image(nil,128,29,"BACKGROUND") end
    local shade=image(nil,87,28,"BORDER",2)
    shade:SetColorTexture(.055,.055,.15,.88)
    at(shade,6,6)
    for i=1,3 do
        hearts[i]=image("Heart",22,22,"OVERLAY")
        at(hearts[i],11+(i-1)*27,9)
    end
    local fox=image(nil,96,96,"ARTWORK",2)
    local ribbon=image(nil,96,96,"ARTWORK",3)
    local pop=field:CreateFontString(nil,"OVERLAY","GameFontNormalLarge")
    pop:SetSize(80,22)
    pop:SetTextColor(1,.95,.54)
    local lastLand,lastPose,lastScarf
    return function(r,scarf)
        if not r or not r.trail then field:Hide() return end
        field:Show()
        if lastLand~=r.land then
            for _,g in ipairs(ground) do g:SetTexture(art.."Trail"..r.land..".tga") end
            lastLand=r.land
        end
        for i,g in ipairs(ground) do crop(g,(i-1)*128-math.floor(r.roll%128),R.floor,128,29) end
        for i,h in ipairs(hearts) do h:SetAlpha(i<=r.lives and 1 or .2) end
        for i,o in ipairs(r.items) do
            local isRock=o.kind=="rock"
            if not pool[i] then pool[i]=image(nil,32,32,"ARTWORK",0) end
            local t=pool[i]
            if t.lastKind~=o.kind then
                t:SetTexture(art..(isRock and "Crystal" or "Star")..".tga")
                t.lastKind=o.kind
            end
            if isRock then
                crop(t,o.x-21,R.floor-41,42,42)
            else
                crop(t,o.x-14,R.floor-o.h-14+3*math.sin(r.time*5+o.x*.03),28,28)
            end
        end
        for i=#r.items+1,#pool do pool[i]:Hide() end
        local pose=r.h>1 and 4 or math.floor(r.roll/17)%4
        if lastPose~=pose then
            fox:SetTexture(art.."Run"..pose..".tga")
            lastPose=pose
        end
        if lastScarf~=scarf then
            if scarf>0 then ribbon:SetTexture(art.."Ribbon"..scarf..".tga") ribbon:Show()
            else ribbon:Hide() end
            lastScarf=scarf
        end
        local alpha=(r.flash>0 and math.floor(r.flash*12)%2==1) and .38 or 1
        fox:SetAlpha(alpha)
        ribbon:SetAlpha(alpha)
        local x,y=R.foxX-48,R.floor-81-r.h
        at(fox,x,y)
        at(ribbon,x,y+((pose==1 and 3) or (pose==2 or pose==3) and 1.5 or 0))
        if r.pop>0 then
            at(pop,R.foxX+9,math.max(9,y-6+42*r.pop))
            pop:SetText("+"..r.points)
            pop:Show()
        else pop:Hide() end
    end
end
