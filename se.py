# server.py
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse, PlainTextResponse
from pathlib import Path
import zipfile, io
import subprocess, signal, time, threading

app = FastAPI()
BASE = Path("./")  # 현재 구조 그대로 사용


# 📦 패키지 리스트
def list_pkgs():
    return [p for p in BASE.iterdir() if p.is_dir() and not p.name.startswith(".")]


# ▶ 실행 파일 찾기
def find_entry(pkg):
    if (pkg / "run.py").exists():
        return pkg / "run.py"
    if (pkg / "core/run.py").exists():
        return pkg / "core/run.py"
    return None


# 🐍 python 버전
def get_python(pkg):
    f = pkg / "python-version.txt"
    if f.exists():
        return f"python{f.read_text().strip()}"
    return "python"


# 🔥 zip 생성 (__pycache__ 제외)
def make_zip(pkg_path: Path):
    mem = io.BytesIO()

    with zipfile.ZipFile(mem, "w", zipfile.ZIP_DEFLATED) as z:
        for file in pkg_path.rglob("*"):
            if "__pycache__" in file.parts:
                continue
            if file.is_file():
                z.write(file, file.relative_to(pkg_path))

    mem.seek(0)
    return mem


# 🌐 메인 페이지
@app.get("/", response_class=HTMLResponse)
def home():
    html = "<h1>STM Packages</h1><ul>"
    for p in list_pkgs():
        html += f'<li><a href="/pkg/{p.name}">{p.name}</a></li>'
    html += "</ul>"
    return html


# 📦 패키지 페이지
@app.get("/pkg/{name}", response_class=HTMLResponse)
def pkg(name: str):
    html = f"<h2>{name}</h2>"
    html += f'<a href="/download/{name}">⬇ 다운로드 (zip)</a><br>'
    html += f'<a href="/files/{name}">📂 코드 보기</a><br>'
    html += f'<a href="/run/{name}">▶ 5초 실행 (스트림)</a><br>'
    return html


# 📂 파일 목록
@app.get("/files/{name}", response_class=HTMLResponse)
def files(name: str):
    pkg = BASE / name

    html = f"<h2>{name} 파일 목록</h2><ul>"

    for f in pkg.rglob("*"):
        if "__pycache__" in f.parts:
            continue
        if f.is_file():
            rel = f.relative_to(pkg)
            html += f'<li><a href="/view/{name}/{rel}">{rel}</a></li>'

    html += "</ul>"
    return html


# 📄 파일 내용 보기
@app.get("/view/{name}/{path:path}", response_class=PlainTextResponse)
def view_file(name: str, path: str):
    file_path = BASE / name / path

    if not file_path.exists():
        return "not found"

    return file_path.read_text(encoding="utf-8", errors="ignore")


# ⬇ 다운로드 (zip)
@app.get("/download/{name}")
def download(name: str):
    pkg = BASE / name

    if not pkg.exists():
        return {"error": "not found"}

    zip_data = make_zip(pkg)

    return StreamingResponse(
        zip_data,
        media_type="application/zip",
        headers={
            "Content-Disposition": f"attachment; filename={name}.zip"
        }
    )


# ▶ 실행 + 스트리밍 + 5초 제한
@app.get("/run/{name}")
def run(name: str):
    pkg = BASE / name
    entry = find_entry(pkg)

    if not entry:
        return {"error": "no run.py"}

    py = get_python(pkg)

    def stream():
        proc = subprocess.Popen(
            [py, str(entry)],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )

        # ⏱ 5초 후 Ctrl+C
        def stop():
            time.sleep(5)
            try:
                proc.send_signal(signal.SIGINT)
            except:
                pass

        threading.Thread(target=stop, daemon=True).start()

        try:
            for line in proc.stdout:
                yield line
        except:
            yield "\n[stream interrupted]\n"

        proc.wait()
        yield f"\n[process ended: {proc.returncode}]\n"

    return StreamingResponse(stream(), media_type="text/plain")
