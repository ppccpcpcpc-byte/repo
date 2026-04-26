import yaml
import subprocess

with open("/data/data/com.termux/files/home/_see/libtest/core/config/config.yml", "r", encoding="utf-8") as f:
    data = yaml.safe_load(f)

if not isinstance(data, dict):
    raise ValueError("Invalid YAML structure")

for name, cfg in data.items():
    if not isinstance(cfg, dict):
        print(f"[{name}] skip (not dict)")
        continue

    cmd = cfg.get("cmd")
    if not cmd:
        continue

    print(f"[{name}] 실행:\n{cmd}")

    result = subprocess.run(cmd, shell=True, text=True)

    print(f"[{name}] 종료코드: {result.returncode}")
