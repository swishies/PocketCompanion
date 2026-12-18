-- Independent simulation in local scene coordinates. No game bindings or movement.
local _,NS=...
local R={length=45,foxX=83,floor=187,names={"Starvale","Frostfall","Suncrest"}}
NS.Trail=R

local function spawn(r)
    r.wave=r.wave+1
    local ground = r.wave==1 or r.wave%5==4
    local kind = ground and "low" or "jump"
    local y = ground and 30 or 107
    -- This gives players two simple arcs before varying the spacing.
    local function item(offset,height,t)
        r.items[#r.items+1]={x=401+offset,h=height,kind=t}
    end
    if kind=="jump" then item(0,0,"rock") end
    item(0,y,"star")
    if ground or r.wave%3==0 then
        item(41,y-(ground and 0 or 17),"star")
    end
    r.nextWave=({1.64,1.44,1.27})[r.land]+math.random(0,28)/100
end
function R.new()
    local r={trail=true,pause=false,time=0,land=1,items={},wave=0,stars=0,score=0,chain=0,
        lives=3,h=0,v=0,buffer=0,flash=0,pop=0,roll=0,nextWave=0,done=false,won=false}
    spawn(r)
    r.items[1].x=262
    r.items[2].x=303
    r.nextWave=.42
    return r
end
function R.jump(r)
    if r.done or r.pause then return end
    if r.h<=0 then r.v=360
    elseif r.v<0 and r.h<39 then r.buffer=.15 end
end
local function advance(r,dt)
    r.time=math.min(R.length,r.time+dt)
    r.land=math.min(3,1+math.floor(r.time/15))
    local speed=155+r.time*1.28
    r.roll=r.roll+speed*dt
    r.flash=math.max(0,r.flash-dt)
    r.pop=math.max(0,r.pop-dt)
    r.buffer=math.max(0,r.buffer-dt)
    r.h=r.h+r.v*dt-360*dt*dt
    r.v=r.v-720*dt
    if r.h<=0 then
        r.h,r.v=0,0
        if r.buffer>0 then R.jump(r) r.buffer=0 end
    end
    r.nextWave=r.nextWave-dt
    if r.nextWave<=0 and r.time<R.length-1.66 then spawn(r) end
    for i=#r.items,1,-1 do
        local o=r.items[i]
        o.x=o.x-speed*dt
        local dx=math.abs(o.x-R.foxX)
        if o.kind=="star" then
            if dx<28 and math.abs(r.h+27-o.h)<30 then
                r.stars=r.stars+1
                r.chain=r.chain+1
                r.points=10*math.min(3,1+math.floor(r.chain/4))
                r.score=r.score+r.points
                r.pop=.38
                if r.chain%8==0 and r.lives<3 then r.lives=r.lives+1 end
                table.remove(r.items,i)
            elseif o.x< -15 then
                table.remove(r.items,i)
            end
        else
            if dx<21 and r.h<24 and not o.hit then
                o.hit=true
                if r.flash<=0 then
                    r.lives=r.lives-1
                    r.flash=.85
                    r.chain=0
                    if r.lives==0 then r.done=true return end
                end
            end
            if o.x<R.foxX-21 and not o.passed then
                o.passed=true
                if not o.hit then r.score=r.score+5 end
            end
            if o.x< -24 then table.remove(r.items,i) end
        end
    end
    if r.time>=R.length then r.done=true r.won=true r.score=r.score+100 end
end
function R.update(r,dt)
    if r.pause or r.done then return end
    -- Ignore long hitches, and substep collisions at low frame rates.
    local remaining=math.min(dt,.25)
    while remaining>0 and not r.done do
        local step=math.min(1/90,remaining)
        advance(r,step)
        remaining=remaining-step
    end
end
