"""마크다운 초안 → 한글(HWPX) 파일. 변환은 Kordoc(https://github.com/chrisryugj/kordoc, MIT, Node.js)이 한다.

- 찾는 순서: PATH의 `kordoc` → 키트 전용 설치 `~/.llmwiki/kordoc/node_modules/.bin/kordoc`.
- 설치(`llmwiki hwpx --install`): 이미 있으면 그대로. 없으면 `npm install --prefix ~/.llmwiki/kordoc kordoc`
  (전역 설치가 아니라 관리자 권한·sudo가 필요 없다). Node.js(npm)가 없으면 설치 방법만 알려 준다.
- 변환: `kordoc generate <md> -o <hwpx> --plain --font myeongjo` (학술 초안용: 공문서 꾸밈 없이 명조) → `kordoc validate`.
표준 라이브러리만 사용."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

HOME = Path(os.environ.get("LLMWIKI_HOME") or Path.home() / ".llmwiki")
PREFIX = HOME / "kordoc"
NODE_HINT = ("Node.js가 필요해요(무료). Windows: winget install OpenJS.NodeJS.LTS · macOS: brew install node"
             " · 또는 https://nodejs.org 에서 LTS 설치 → 새 세션에서 다시")


def _private_bin() -> Path:
    name = "kordoc.cmd" if os.name == "nt" else "kordoc"
    return PREFIX / "node_modules" / ".bin" / name


def find() -> str | None:
    exe = shutil.which("kordoc")
    if exe:
        return exe
    p = _private_bin()
    return str(p) if p.exists() else None


def _run(cmd: list[str], timeout: int = 600) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)


def version(exe: str) -> str:
    try:
        return _run([exe, "--version"], timeout=60).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def install() -> dict[str, Any]:
    exe = find()
    if exe:
        return {"ok": True, "already": True, "exe": exe, "version": version(exe)}
    npm = shutil.which("npm")
    if not npm:
        return {"ok": False, "reason": "npm(Node.js)을 찾지 못했어요", "hint": NODE_HINT}
    PREFIX.mkdir(parents=True, exist_ok=True)
    try:
        r = _run([npm, "install", "--prefix", str(PREFIX), "--no-audit", "--no-fund", "kordoc"])
    except (OSError, subprocess.SubprocessError) as e:
        return {"ok": False, "reason": f"npm 실행 실패: {e}", "hint": "인터넷 연결을 확인하고 다시"}
    exe = find()
    if r.returncode != 0 or not exe:
        tail = "\n".join((r.stderr or r.stdout).strip().splitlines()[-5:])
        return {"ok": False, "reason": f"Kordoc 설치 실패 (npm rc={r.returncode})", "hint": tail or "인터넷 연결을 확인하고 다시"}
    return {"ok": True, "already": False, "exe": exe, "version": version(exe)}


def convert(md: Path, out: Path | None = None, preset: str | None = None, font: str = "myeongjo") -> dict[str, Any]:
    exe = find()
    if not exe:
        return {"ok": False, "md": str(md), "reason": "Kordoc이 없어요", "hint": "llmwiki hwpx --install (Node.js 필요)"}
    md = md.resolve()
    if not md.exists():
        return {"ok": False, "md": str(md), "reason": "마크다운 파일이 없어요", "hint": str(md)}
    out = (out or md.with_suffix(".hwpx")).resolve()
    cmd = [exe, "generate", str(md), "-o", str(out)]
    cmd += ["--preset", preset] if preset else ["--plain"]
    if font:
        cmd += ["--font", font]
    try:
        r = _run(cmd)
    except (OSError, subprocess.SubprocessError) as e:
        return {"ok": False, "md": str(md), "reason": f"Kordoc 실행 실패: {e}", "hint": ""}
    if r.returncode != 0 or not out.exists():
        tail = "\n".join((r.stderr or r.stdout).strip().splitlines()[-5:])
        return {"ok": False, "md": str(md), "reason": f"변환 실패 (rc={r.returncode})", "hint": tail}
    v = _run([exe, "validate", str(out)], timeout=120)
    return {"ok": v.returncode == 0, "md": str(md), "hwpx": str(out),
            "reason": "" if v.returncode == 0 else "HWPX 구조 검증 실패",
            "hint": "" if v.returncode == 0 else "\n".join((v.stderr or v.stdout).strip().splitlines()[-5:])}
