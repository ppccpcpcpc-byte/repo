import re
import os
import sys
import time
import subprocess
print("python version cecking....")
pv = sys.version.split()[0]
pv = pv.split('+')[0]
pv = pv.split('a')[0]
pv = pv.split('rc')[0]
pv = re.sub(r'\.\d+$', '', pv)
print(f"python version:{pv}")
fd = os.open("./python-version.txt", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
os.write(fd, pv.encode())
os.close(fd)
os.system(f"python{pv} ~/_see/libtest/core/read.py")
