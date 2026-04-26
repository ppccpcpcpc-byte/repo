import sys
import os
import time
import random
import signal

# Ctrl+C 깔끔 종료
def exit_clean(signum, frame):
    sys.stdout.write("\x1b[?1049l")  # 원래 화면 복귀
    sys.stdout.flush()
    sys.exit(0)

signal.signal(signal.SIGINT, exit_clean)

# 전처화면 ON (alternate screen buffer)
sys.stdout.write("\x1b[?1049h")
sys.stdout.flush()

w = 60
h = 20
stars = []

try:
    while True:
        # 화면 지우기 (전처화면 내부)
        sys.stdout.write("\x1b[H")
        sys.stdout.flush()

        if random.random() < 0.4:
            stars.append([random.randint(0, w - 1), 0])

        screen = [[" " for _ in range(w)] for _ in range(h)]
        new_stars = []

        for x, y in stars:
            if y < h:
                screen[y][x] = "*"
                new_stars.append([x, y + 1])

        stars = new_stars

        for row in screen:
            print("".join(row))

        time.sleep(0.05)

except:
    # 어떤 예외든 화면 복구
    sys.stdout.write("\x1b[?1049l")
    sys.stdout.flush()
