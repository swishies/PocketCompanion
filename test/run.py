"""Test the Lua code against a simulated WoW UI using a Lua 5.1 interpreter or library."""
import os, sys, subprocess, shutil, ctypes as c
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
exe = shutil.which("lua5.1") or shutil.which("luajit")
entry = "test/" + (sys.argv[1] if len(sys.argv)>1 else "core") + ".lua"
if exe and not os.environ.get("LUA51"):
    sys.exit(subprocess.call([exe, entry]))
lib = c.CDLL(os.environ.get("LUA51", "lua51.dll" if os.name=="nt" else "liblua5.1.so.0"))
P, S, I = c.c_void_p, c.c_char_p, c.c_int
def func(name, result, *args):
    f = getattr(lib,name)
    f.restype, f.argtypes = result, args
    return f
vm = func("luaL_newstate",P)()
if not vm: raise RuntimeError("Unable to initialize Lua")
try:
    func("luaL_openlibs",None,P)(vm)
    rc = func("luaL_loadfile",I,P,S)(vm,entry.encode("ascii"))
    if not rc: rc=func("lua_pcall",I,P,I,I,I)(vm,0,0,0)
    if rc: sys.exit(func("lua_tolstring",S,P,I,P)(vm,-1,None).decode("utf-8","replace"))
finally:
    func("lua_close",None,P)(vm)
