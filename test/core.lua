-- Run from PocketCompanionBuild with Lua 5.1.
local addon = assert(loadfile("PocketCompanion/Core.lua"))
if setfenv then
    setfenv(addon, setmetatable({}, {
        __index = _G,
        __newindex = function(_, key) error("Unexpected global: " .. tostring(key)) end,
    }))
end
local ns = {}
addon("PocketCompanion", ns)
local C = assert(ns.Core)

local function checkProgress(db, level, filled, stage)
    local actual, xp, needed, form = C.progress(db)
    assert(actual == level and xp == filled and needed == 30 and form == stage,
        "Unexpected progress at " .. db.xp .. " XP")
    assert(C.scarves(db) == stage)
end

local function checkRound(db, caught, xp, berries, record)
    local oldXP, oldBerries, oldBest = db.xp, db.berries, db.best
    local earned, fruit, personalBest = C.finish(db, caught)
    assert(earned == xp and fruit == berries and personalBest == record,
        "Unexpected reward for " .. tostring(caught) .. " stars")
    assert(db.xp == oldXP + xp and db.berries == oldBerries + berries)
    if not record then assert(db.best == oldBest) end
end

local db = C.load()
assert(db.name == "Pip" and db.berries == 3 and db.best == 0 and db.rides == 0)
assert(db.auto and db.visible and db.scarf == 0 and db.anchor == nil)
checkProgress(db, 1, 0, 1)
assert(C.cycle(db) == 1 and C.cycle(db) == 0)
assert(C.ride(db) == 1 and db.berries == 4 and db.rides == 1)
for i = 1, 4 do
    assert(C.feed(db) and db.xp == 3 * i and db.berries == 4 - i)
end
assert(not C.feed(db) and db.xp == 12 and db.berries == 0)

assert(C.rename(db, "  O'Fluff-Paw ") and db.name == "O'Fluff-Paw")
assert(C.rename(db, "A Fox With Hat") and db.name == "A Fox With Hat")
for _, bad in ipairs({ false, 4, {}, "", "   ", "--'", "Pip2", "x\ny", "|rPip",
                       "Pip\000Pip", "Snow_Fox", "A Fox With Hats" }) do
    assert(not C.rename(db, bad) and db.name == "A Fox With Hat")
end

db = C.load(false)
for _, score in ipairs({ 0, -3, "1", math.huge, 0 / 0 }) do
    checkRound(db, score, 0, 0, false)
end
checkRound(db, 1, 3, 1, true)
checkRound(db, 7, 21, 1, true)
checkRound(db, 8, 24, 2, true)
checkRound(db, 8, 24, 2, false)
checkRound(db, 4, 12, 1, false)
assert(db.best == 8)

db = C.load()
for round = 1, 8 do
    checkRound(db, 9, 27, 2, round == 1)
    if round == 2 then checkProgress(db, 2, 24, 1) end
    if round == 3 then checkProgress(db, 3, 21, 2) end
    if round == 7 then checkProgress(db, 7, 9, 2) end
end
checkProgress(db, 8, 6, 3)
for _, expected in ipairs({ 1, 2, 3, 0 }) do
    assert(C.cycle(db) == expected and db.scarf == expected)
end
db = C.load({ xp = 59, scarf = 2 })
assert(db.scarf == 0)
checkProgress(db, 2, 29, 1)
assert(C.feed(db))
checkProgress(db, 3, 2, 2)
assert(C.cycle(db) == 1 and C.cycle(db) == 2 and C.cycle(db) == 0)
checkProgress(C.load({ xp = 60 }), 3, 0, 2)
checkProgress(C.load({ xp = 209 }), 7, 29, 2)
checkProgress(C.load({ xp = 210 }), 8, 0, 3)

db = C.load({ xp = 269, berries = 98 })
checkRound(db, 10, 1, 1, true)
checkProgress(db, 10, 30, 3)
assert(C.ride(db) == 0 and db.rides == 1 and db.berries == 99)
assert(not C.feed(db) and db.berries == 99)
checkRound(db, 120, 0, 0, true)
assert(db.best == 99)
checkProgress(db, 10, 30, 3)

local anchor = { point = "BOTTOMLEFT", x = -40.25, y = 1, other = true }
local saved = { name = "Pips", xp = 65.7, berries = 5.9, best = 9.5, rides = 7.5,
                anchor = anchor, auto = false, visible = false, scarf = 2, extra = "old" }
db = C.load(saved)
assert(db ~= saved and db.name == "Pips" and db.xp == 65 and db.berries == 5)
assert(db.best == 9 and db.rides == 7 and not db.auto and not db.visible)
assert(db.scarf == 2 and db.extra == nil and db.anchor ~= anchor)
assert(db.anchor.point == anchor.point and db.anchor.x == anchor.x and db.anchor.y == 1)
assert(db.anchor.other == nil and saved.xp == 65.7)
db = C.load({ xp = 0 / 0, berries = -math.huge, best = {}, rides = -1,
              name = "|cffffffffBad", auto = 0, visible = "false", scarf = -1 })
assert(db.xp == 0 and db.berries == 3 and db.best == 0 and db.rides == 0)
assert(db.name == "Pip" and db.auto and db.visible and db.scarf == 0)
db = C.load({ xp = 9999, berries = 100, best = 100 })
assert(db.xp == 270 and db.berries == 99 and db.best == 99)
for _, bad in ipairs({ 2, {}, { point = "MIDDLE", x = 0, y = 0 },
                       { point = "TOP", x = 0 / 0, y = 0 },
                       { point = "LEFT", x = 1, y = math.huge },
                       { point = "CENTER", x = "1", y = 2 } }) do
    assert(C.load({ anchor = bad }).anchor == nil)
end

print("PocketCompanion core tests passed")
