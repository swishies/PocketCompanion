local ns={}
assert(loadfile("PocketCompanion/Core.lua"))("PocketCompanion",ns)
assert(loadfile("PocketCompanion/Trail.lua"))("PocketCompanion",ns)
local R,C=ns.Trail,ns.Core
local wins,losses,maxObjects=0,0,0
for seed=1,60 do
    math.randomseed(seed)
    local fps=({15,24,30,60})[seed%4+1]
    for _,piloted in ipairs({true,false}) do
        local r=R.new()
        local db=C.load({xp=150,best=20,berries=0,home=1})
        r.pause=true
        R.update(r,100); R.jump(r)
        assert(r.time==0 and r.v==0)
        r.pause=false
        for i=1,fps*48 do
            if piloted then
                for _,o in ipairs(r.items) do
                    if o.kind=="rock" and o.x>140 and o.x<164 then R.jump(r) end
                end
            end
            R.update(r,1/fps)
            assert(r.h>=0 and r.h<91 and r.time<=45 and r.land<=3 and r.lives<=3)
            maxObjects=math.max(maxObjects,#r.items)
            if r.done then break end
        end
        assert(r.done and r.won==piloted,"failed seed "..seed)
        if piloted then
            assert(r.score>=400 and r.lives>0 and r.time==45)
            wins=wins+1
        else
            assert(r.lives==0 and r.time<15)
            losses=losses+1
        end
        local pts=r.score
        R.update(r,.1)
        assert(r.score==pts)
        C.bankTrail(db,r)
        assert(db.best==20 and db.sunwing==piloted and db.runBest==pts)
        assert(db.locations==r.land and db.home==r.land)
        local xp,food=db.xp,db.berries
        C.bankTrail(db,r)
        assert(db.xp==xp and db.berries==food)
        assert(C.load(db).runBest==pts)
    end
end
print("Simulated "..wins.." complete runs and "..losses.." defeats at 15-60 fps, peak items "..maxObjects)
