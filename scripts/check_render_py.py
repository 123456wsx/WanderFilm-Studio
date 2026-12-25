import sys
import py_compile

path = r'E:\Git\project\WanderFilm-Studio\src\travel_vlog\render.py'
try:
    py_compile.compile(path, doraise=True)
    print(f"OK: {path} compiles successfully")
except py_compile.PyCompileError as e:
    print(f"ERROR: {e}")
    sys.exit(1)
