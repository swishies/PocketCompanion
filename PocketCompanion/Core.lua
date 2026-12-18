local _, NS = ...
local C = {}
NS.Core = C

local XP_PER_LEVEL, MAX_LEVEL = 30, 10
local MAX_XP = XP_PER_LEVEL * (MAX_LEVEL - 1)
local MAX_BERRIES = 99
local points = {
    TOPLEFT = true, TOP = true, TOPRIGHT = true,
    LEFT = true, CENTER = true, RIGHT = true,
    BOTTOMLEFT = true, BOTTOM = true, BOTTOMRIGHT = true,
}

local function finite(value)
    return type(value) == "number" and value > -math.huge and value < math.huge
end

local function count(value, fallback, cap)
    if not finite(value) then return fallback end
    return math.min(cap or math.huge, math.max(0, math.floor(value)))
end

local function copyAnchor(anchor)
    if type(anchor) == "table" and points[anchor.point]
        and finite(anchor.x) and finite(anchor.y) then
        return { point = anchor.point, x = anchor.x, y = anchor.y }
    end
end

local function stageFor(xp)
    if xp >= 7 * XP_PER_LEVEL then return 3 end
    if xp >= 2 * XP_PER_LEVEL then return 2 end
    return 1
end

function C.progress(db)
    local level = math.floor(db.xp / XP_PER_LEVEL) + 1
    local filled = level == MAX_LEVEL and XP_PER_LEVEL or db.xp % XP_PER_LEVEL
    return level, filled, XP_PER_LEVEL, stageFor(db.xp)
end

function C.scarves(db)
    return stageFor(db.xp)
end

function C.cycle(db)
    db.scarf = (db.scarf + 1) % (C.scarves(db) + 1)
    return db.scarf
end

function C.rename(db, value)
    if type(value) ~= "string" or #value > 14
        or value:find("[^A-Za-z '%-]") or not value:find("[A-Za-z]") then
        return false
    end
    db.name = value:match("^ *(.-) *$")
    return true
end

function C.load(saved)
    if type(saved) ~= "table" then saved = {} end
    local db = {
        xp = count(saved.xp, 0, MAX_XP),
        berries = count(saved.berries, 3, MAX_BERRIES),
        name = "Pip",
        best = count(saved.best, 0, 99),
        runBest = count(saved.runBest, 0, 9999),
        locations = math.max(1,count(saved.locations,1,3)),
        home = math.max(1,count(saved.home,1,3)),
        sunwing = saved.sunwing == true,
        simple = saved.simple == true,
        rides = count(saved.rides, 0),
        auto = saved.auto ~= false,
        visible = saved.visible ~= false,
        scarf = count(saved.scarf, 0, 3),
        anchor = copyAnchor(saved.anchor),
    }
    if db.scarf > C.scarves(db) then db.scarf = 0 end
    if db.home > db.locations then db.home=1 end
    C.rename(db, saved.name)
    return db
end

local function addBerries(db, amount)
    local earned = math.min(amount, MAX_BERRIES - db.berries)
    db.berries = db.berries + earned
    return earned
end

function C.ride(db)
    db.rides = db.rides + 1
    return addBerries(db, 1)
end

function C.feed(db)
    if db.berries == 0 or db.xp == MAX_XP then return false end
    db.berries = db.berries - 1
    db.xp = math.min(MAX_XP, db.xp + 3)
    return true
end

function C.finish(db, caught)
    caught = count(caught, 0, 99)
    if caught == 0 then return 0, 0, false end
    local record = caught > db.best
    if record then db.best = caught end
    local xp = math.min(caught * 3, MAX_XP - db.xp)
    db.xp = db.xp + xp
    local berries = addBerries(db, math.max(1, math.floor(caught / 4)))
    return xp, berries, record
end

-- Progress for the runner is separate from the original catching game.
function C.bankTrail(db,r)
    if r.banked then return end
    r.banked=true
    local record=r.score>db.runBest
    db.runBest=math.max(db.runBest,r.score)
    local unlocked=r.land>db.locations
    if unlocked then db.locations,db.home=r.land,r.land end
    local met=r.won and not db.sunwing
    if met then db.sunwing=true end
    local xp=math.min(MAX_XP-db.xp,r.stars+math.floor(r.time/5)+(r.won and 8 or 0))
    db.xp=db.xp+xp
    local fruit=addBerries(db,math.floor(r.stars/4)+(r.won and 2 or 0))
    return xp,fruit,record,unlocked,met
end
