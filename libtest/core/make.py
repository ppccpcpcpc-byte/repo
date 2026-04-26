import os
import re
import sys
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
