import os
with open("python-version.txt") as f:
    pv = f.read().strip()
os.system(f"python{pv} ~/_see/stars/core/run.py")
