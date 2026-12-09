"""`llmwiki init` (기존 연구 폴더에 키트 설치)과 `llmwiki sample` (복구용 샘플 위키 복사).
표준 라이브러리만 사용 — 가상환경이 없어도 `python -m llmwiki init`으로 돌 수 있게."""
from __future__ import annotations

import os
import shutil
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parents[2]

# (원본 경로, 설명) — 키트에서 학생 폴더로 복사할 것
KIT_ITEMS = [
    "AGENTS.md",
    "CLAUDE.md",
    ".claude/settings.json",
    "llmwiki.yaml",
    "llmwiki",
    "llmwiki.cmd",
    ".agents/skills/wiki-ingest",
    ".agents/skills/wiki-query",
    ".agents/skills/wiki-synthesize",
    ".agents/skills/wiki-view",
    ".claude/skills/wiki-ingest",
    ".claude/skills/wiki-query",
    ".claude/skills/wiki-synthesize",
    ".claude/skills/wiki-view",
    "tools",
    "setup",
    "wiki/index.md",
    "wiki/log.md",
    "wiki/papers/.gitkeep",
    "wiki/topics/.gitkeep",
    "drafts/README.md",
    "projects/README.md",
    "raw/README.md",
    "examples/sample-wiki",
    ".gitignore",
    ".gitattributes",
    "README.md",
    "COMMANDS.md",
    "INSTALL_FOR_AGENT.md",
    "LICENSE",
]
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".venv", ".DS_Store")

AGENTS_POINTER = """
<!-- llmwiki:agents-pointer -->
## 연구 위키(llmwiki) 규칙
이 폴더의 논문 위키 작업(ingest/query/lint, 위키 읽기·쓰기)은 **`AGENTS.llmwiki.md`의 규칙을 반드시 먼저 읽고 따른다.**
스킬: `.agents/skills/wiki-ingest`, `wiki-query`, `wiki-synthesize`, `wiki-view` (Claude는 `.claude/skills/`의 같은 이름). 점검은 `llmwiki lint`.
"""

CLAUDE_POINTER = """
<!-- llmwiki:claude-pointer -->
## 연구 위키(llmwiki) 규칙
@{rules}
"""


def _iter_files(src: Path):
    if src.is_file():
        yield src
        return
    for dirpath, dirnames, filenames in os.walk(src):
        dirnames[:] = [d for d in dirnames if d not in ("__pycache__", ".venv")]
        for fn in filenames:
            if fn.endswith(".pyc") or fn == ".DS_Store":
                continue
            yield Path(dirpath) / fn


def init(target: Path, *, append_agents: bool = False, with_sample: bool = True) -> dict:
    target = Path(target).expanduser().resolve()
    if target == KIT_ROOT:
        return {"status": "noop", "message": "키트 폴더 자체입니다. 다른 폴더를 지정하세요."}
    target.mkdir(parents=True, exist_ok=True)
    created, skipped, notes = [], [], []
    for item in KIT_ITEMS:
        if item == "examples/sample-wiki" and not with_sample:
            continue
        src = KIT_ROOT / item
        if not src.exists():
            continue
        for f in _iter_files(src):
            rel = f.relative_to(KIT_ROOT)
            dst = target / rel
            if rel.as_posix() == "AGENTS.md" and dst.exists():
                alt = target / "AGENTS.llmwiki.md"
                if not alt.exists():
                    shutil.copy2(f, alt)
                    created.append("AGENTS.llmwiki.md")
                existing = dst.read_text(encoding="utf-8", errors="replace")
                if "llmwiki:agents-pointer" in existing:
                    notes.append("기존 AGENTS.md에 이미 llmwiki 안내 블록이 있습니다.")
                elif append_agents:
                    with open(dst, "a", encoding="utf-8", newline="\n") as fh:
                        fh.write("\n" + AGENTS_POINTER)
                    notes.append("기존 AGENTS.md 끝에 'AGENTS.llmwiki.md를 따르라'는 안내 블록을 덧붙였습니다(--append-agents).")
                else:
                    notes.append(
                        "기존 AGENTS.md는 그대로 두고 키트 규칙을 AGENTS.llmwiki.md로 저장했습니다.\n"
                        "    Codex는 폴더당 AGENTS.md 한 개만 자동으로 읽으므로(Claude는 CLAUDE.md의 `@AGENTS.md`로 읽음), 아래 블록을 기존 AGENTS.md 끝에 붙여 넣으세요\n"
                        "    (또는 `llmwiki init <폴더> --append-agents` 로 자동 추가):\n" + AGENTS_POINTER
                    )
                continue
            if rel.as_posix() == "CLAUDE.md" and dst.exists():
                existing = dst.read_text(encoding="utf-8", errors="replace")
                rules = "AGENTS.llmwiki.md" if (target / "AGENTS.llmwiki.md").exists() else "AGENTS.md"
                if "llmwiki:claude-pointer" in existing or f"@{rules}" in existing:
                    notes.append("기존 CLAUDE.md에 이미 llmwiki 규칙 가져오기 줄이 있습니다.")
                elif append_agents:
                    with open(dst, "a", encoding="utf-8", newline="\n") as fh:
                        fh.write("\n" + CLAUDE_POINTER.format(rules=rules))
                    notes.append(f"기존 CLAUDE.md 끝에 `@{rules}` 가져오기 줄을 덧붙였습니다(--append-agents).")
                else:
                    notes.append("기존 CLAUDE.md는 그대로 두었습니다. Claude에서 쓰려면 아래 블록을 CLAUDE.md 끝에 붙여 넣으세요"
                                 "(또는 `--append-agents`):\n" + CLAUDE_POINTER.format(rules=rules))
                continue
            if rel.as_posix() in ("README.md", ".gitignore") and dst.exists():
                alt = dst.with_name(dst.stem + ".llmwiki" + dst.suffix) if rel.as_posix() == "README.md" else target / ".gitignore.llmwiki"
                if not alt.exists():
                    shutil.copy2(f, alt)
                    created.append(alt.relative_to(target).as_posix())
                notes.append(f"기존 {rel.as_posix()}는 그대로 두고 {alt.name}로 저장했습니다. 필요한 줄만 옮기세요.")
                continue
            if dst.exists():
                skipped.append(rel.as_posix())
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst)
            if rel.as_posix() == "CLAUDE.md" and (target / "AGENTS.llmwiki.md").exists():
                # 기존 AGENTS.md를 그대로 둔 경우: Claude는 키트 규칙(AGENTS.llmwiki.md)을 가져오게 한다
                txt = dst.read_text(encoding="utf-8").replace("@AGENTS.md", "@AGENTS.llmwiki.md")
                with open(dst, "w", encoding="utf-8", newline="\n") as fh:
                    fh.write(txt)
            created.append(rel.as_posix())
    for d in ("wiki/papers", "wiki/topics", "drafts", "projects", "raw"):
        (target / d).mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(target / "llmwiki", 0o755)
        os.chmod(target / "setup" / "setup_mac.sh", 0o755)
    except OSError:
        pass
    return {"status": "ok", "target": str(target), "created": len(created), "skipped_existing": skipped, "notes": notes,
            "next": ["cd " + str(target), "macOS: bash setup/setup_mac.sh   |   Windows: powershell -ExecutionPolicy Bypass -File setup\\setup_windows.ps1",
                     "Codex(ChatGPT 데스크톱 앱)에서 이 폴더를 프로젝트 Primary 폴더로 열기 — 또는 Claude 데스크톱 앱 Code 탭에서 이 폴더를 열고 `llmwiki agent claude`"]}


# 플러그인 방식: 프로그램은 플러그인에 있고, 위키 폴더에는 데이터와 설정만 둔다
DATA_ITEMS = [
    "wiki/index.md",
    "wiki/log.md",
    "wiki/papers/.gitkeep",
    "wiki/topics/.gitkeep",
    "drafts/README.md",
    "projects/README.md",
    "raw/README.md",
    "llmwiki.yaml",
    ".gitignore",
    ".claude/settings.json",   # 웹 검색(WebSearch·WebFetch) 차단
]


def new_workspace(target: Path, agent: str = "auto") -> dict:
    """빈(또는 기존) 폴더를 위키 데이터 폴더로 만든다(플러그인 방식). 이미 있는 파일은 절대 덮어쓰지 않는다.
    tools/·setup/·스킬은 복사하지 않는다(플러그인에 있음)."""
    from .agentkit import set_agent
    target = Path(target).expanduser().resolve()
    if target == KIT_ROOT:
        return {"status": "noop", "message": "플러그인(키트) 폴더 자체입니다. 위키로 쓸 다른 폴더에서 실행하세요."}
    target.mkdir(parents=True, exist_ok=True)
    created, skipped = [], []
    for item in DATA_ITEMS:
        src, dst = KIT_ROOT / item, target / item
        if not src.exists():
            continue
        if dst.exists():
            skipped.append(item)
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        created.append(item)
    for d in ("wiki/papers", "wiki/topics", "drafts", "projects", "raw"):
        (target / d).mkdir(parents=True, exist_ok=True)
    if "llmwiki.yaml" in created:
        set_agent(target, agent)
    rules = write_plugin_rules(target)
    return {"status": "ok", "target": str(target), "created": created, "skipped_existing": skipped, "rules": rules}


# ---------------------------------------------------------------- 플러그인 방식 위키 폴더의 규칙 파일
# Codex는 연 폴더의 AGENTS.md를, Claude는 CLAUDE.md를 자동으로 읽는다. 플러그인 방식 위키 폴더에는 키트가 없으므로
# `llmwiki new`가 키트 AGENTS.md를 "플러그인용으로 바꿔 읽는 법" 머리말과 함께 써 둔다(플러그인 업데이트 뒤 new로 다시 맞춤).
# 경로는 버전 번호가 바뀌어도 그대로인 공용 실행기 ~/.llmwiki/bin/llmwiki 만 쓴다.
RULES_MARK = "<!-- llmwiki:plugin-rules"

PLUGIN_RULES_HEAD = RULES_MARK + r""" — `llmwiki new`가 만든 파일. 플러그인을 업데이트한 뒤 `llmwiki new`를 다시 하면 새 규칙으로 맞춰진다(직접 고친 내용은 그때 사라짐). -->
> **llmwiki 플러그인 방식 위키 폴더** — 프로그램·스킬은 llmwiki 플러그인(Claude·Codex)에 있고, 이 폴더에는 데이터만 있다. 아래 규칙은 이렇게 바꿔 읽는다(이 블록이 우선):
> - CLI `llmwiki <명령>` = macOS·Linux(또는 Windows Git Bash) **`sh ~/.llmwiki/bin/llmwiki <명령>`** · Windows PowerShell **`& "$HOME\.llmwiki\bin\llmwiki.cmd" <명령>`**. 이 폴더(위키 폴더)에서 실행한다. "찾지 못했어요"·"가상환경 없음" 오류면 wiki-setup 스킬.
> - 스킬: Claude `/llmwiki:wiki-ingest` · `/llmwiki:wiki-query` · `/llmwiki:wiki-synthesize` · `/llmwiki:wiki-view` · `/llmwiki:wiki-setup` / Codex `$llmwiki:wiki-ingest` · `$llmwiki:wiki-query` · `$llmwiki:wiki-synthesize` · `$llmwiki:wiki-view` · `$llmwiki:wiki-setup` (llmwiki 플러그인 스킬). 본문의 `$wiki-…`는 이 이름으로 읽는다.
>   아래의 `.agents/skills/<스킬>/…` 파일은 플러그인 안에 있다 — 스킬 호출이 안 되면 `llmwiki where`가 알려 주는 스킬 폴더에서 같은 이름의 파일을 읽는다.
> - 이 폴더에 없는 것: `tools/` · `setup/` · `examples/` · `.agents/`(모두 플러그인 안). `llmwiki init`은 쓰지 않는다(키트 폴더 방식용).

"""

PLUGIN_CLAUDE = RULES_MARK + r""" — `llmwiki new`가 만든 파일 -->
# CLAUDE.md — llmwiki 위키 폴더 (Claude 플러그인 방식)

@AGENTS.md

## Claude에서 다른 점 (AGENTS.md보다 이 절이 우선)
- 스킬은 llmwiki 플러그인의 **`/llmwiki:wiki-ingest` · `/llmwiki:wiki-query` · `/llmwiki:wiki-synthesize` · `/llmwiki:wiki-view` · `/llmwiki:wiki-setup`**. AGENTS.md의 `$wiki-…`는 이것으로 읽고, 사용자에게도 이렇게 안내한다.
- CLI: Bash 도구 `sh ~/.llmwiki/bin/llmwiki <명령>` · Windows PowerShell 도구 `& "$HOME\.llmwiki\bin\llmwiki.cmd" <명령>`.
- 승인 창: AGENTS.md의 "곧 승인 창이 뜹니다. [승인]을 누르세요"는 **"곧 권한 확인 창이 뜰 수 있어요. [허용]을 누르세요"**로 말한다.
- 셸 명령은 한 번에 최대 10분(600000ms). 길어질 명령은 timeout 600000, 더 길면 백그라운드로.
- 웹 검색 금지는 `.claude/settings.json`이 WebSearch·WebFetch를 막아 강제한다. 막혀도 우회하지 않는다.
- 그림·표 PNG는 Read 도구로 직접 열어 본다. 「새 채팅」은 Claude에서 **새 세션**이다.
"""


def plugin_rules_text() -> str:
    import re
    body = _norm((KIT_ROOT / "AGENTS.md").read_text(encoding="utf-8")) + "\n"
    line = ("- CLI는 맨 위 블록의 공용 실행기(`sh ~/.llmwiki/bin/llmwiki` · `& \"$HOME\\.llmwiki\\bin\\llmwiki.cmd\"`)로 "
            "실행한다(문서의 `llmwiki`를 이렇게 바꿔 실행).")
    body = re.sub(r"^- macOS/Linux `\./llmwiki <명령>`.*$", lambda m: line, body, count=1, flags=re.M)
    return PLUGIN_RULES_HEAD + body


def _norm(t: str) -> str:
    return t.replace("\r\n", "\n").strip()


def rules_status(target: Path) -> dict:
    """위키 폴더 규칙 파일 상태: {이름: ok | stale | missing | foreign}."""
    out = {}
    for name, want in (("AGENTS.md", plugin_rules_text()), ("CLAUDE.md", PLUGIN_CLAUDE)):
        f = Path(target) / name
        if not f.exists():
            out[name] = "missing"
            continue
        have = f.read_text(encoding="utf-8", errors="ignore")
        if not have.lstrip().startswith(RULES_MARK):
            out[name] = "foreign"
        else:
            out[name] = "ok" if _norm(have) == _norm(want) else "stale"
    return out


def write_plugin_rules(target: Path) -> dict:
    """AGENTS.md·CLAUDE.md를 플러그인용으로 쓰거나 새 규칙으로 맞춘다. 사용자가 원래 갖고 있던 파일(표지 없음)은
    덮어쓰지 않고 옆에 AGENTS.llmwiki.md·CLAUDE.llmwiki.md로 둔다. {이름: created | updated | same | side}"""
    res = {}
    st = rules_status(target)
    for name, want in (("AGENTS.md", plugin_rules_text()), ("CLAUDE.md", PLUGIN_CLAUDE)):
        dst = Path(target) / name
        state = st[name]
        if state == "ok":
            res[name] = "same"
            continue
        if state == "foreign":
            dst = dst.with_name(name.replace(".md", ".llmwiki.md"))
            res[name] = "side"
        else:
            res[name] = "created" if state == "missing" else "updated"
        with open(dst, "w", encoding="utf-8", newline="\n") as f:
            f.write(want)
    return res


def restore_sample(root: Path, overwrite: bool = False) -> dict:
    src = root / "examples" / "sample-wiki" / "wiki"
    if not src.exists():
        src = KIT_ROOT / "examples" / "sample-wiki" / "wiki"
    if not src.exists():
        raise SystemExit("examples/sample-wiki/wiki 를 찾지 못했습니다.")
    copied, skipped = [], []
    for sub in ("papers", "topics"):
        s = src / sub
        if not s.exists():
            continue
        for entry in sorted(s.iterdir()):
            if entry.name.startswith("."):
                continue
            dst = root / "wiki" / sub / entry.name
            if dst.exists() and not overwrite:
                skipped.append(f"{sub}/{entry.name}")
                continue
            if dst.exists():
                shutil.rmtree(dst) if dst.is_dir() else dst.unlink()
            (shutil.copytree(entry, dst, ignore=IGNORE) if entry.is_dir() else shutil.copy2(entry, dst))
            copied.append(f"{sub}/{entry.name}")
    if copied:
        _write_sample_marker(root, copied, removed=False)
    return {"copied": copied, "skipped_existing": skipped}


SAMPLE_MARKER = Path(".llmwiki") / "sample.json"


def _sample_src(root: Path) -> Path:
    src = root / "examples" / "sample-wiki" / "wiki"
    return src if src.exists() else KIT_ROOT / "examples" / "sample-wiki" / "wiki"


def read_sample_marker(root: Path) -> dict:
    import json
    try:
        return json.loads((root / SAMPLE_MARKER).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _write_sample_marker(root: Path, items: list[str], removed: bool) -> None:
    import json
    m = read_sample_marker(root)
    have = set(m.get("items", [])) | set(items) if not removed else set()
    m.update({"items": sorted(have), "removed": removed})
    (root / SAMPLE_MARKER).parent.mkdir(parents=True, exist_ok=True)
    (root / SAMPLE_MARKER).write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")


def remove_sample(root: Path) -> dict:
    """샘플 논문·주제만 뺀다. 표지(.llmwiki/sample.json)에 적힌 것 + 샘플과 같은 이름만 대상.
    샘플 주제 노트를 학생이 고쳤으면(내용이 다르면) 지우지 않고 남긴다. 내 논문은 건드리지 않는다."""
    src = _sample_src(root)
    names = {f"{sub}/{e.name}" for sub in ("papers", "topics") if (src / sub).exists() for e in (src / sub).iterdir() if not e.name.startswith(".")}
    marked = set(read_sample_marker(root).get("items", []))
    targets = sorted(names & marked) if marked else sorted(names)
    removed, kept = [], []
    for rel in targets:
        dst = root / "wiki" / rel
        if not dst.exists():
            continue
        if rel.startswith("topics/") and dst.is_file() and dst.read_bytes() != (src / rel).read_bytes():
            kept.append(rel + " (고친 흔적이 있어 남김)")
            continue
        shutil.rmtree(dst) if dst.is_dir() else dst.unlink()
        removed.append(rel)
    _write_sample_marker(root, [], removed=True)
    unlinked, files = unlink_removed(root, [r.split("/", 1)[1] for r in removed if r.startswith("papers/")])
    return {"removed": removed, "kept": kept, "unlinked": unlinked, "unlinked_files": files}


def unlink_removed(root: Path, slugs: list[str]) -> tuple[int, list[str]]:
    """뺀 샘플 논문으로 가던 마크다운 링크를 내 리뷰·주제 노트·초안에서 '글자만 남기고' 푼다(H50: 깨진 링크 방지).
    [보이는 글](../<slug>/review.md) → 보이는 글. 고친 곳 수와 파일 목록을 돌려준다."""
    import re
    if not slugs:
        return 0, []
    pat = re.compile(r"\[([^\]]*)\]\(([^)\s]*(?:" + "|".join(re.escape(s) for s in slugs) + r")[^)\s]*)\)")
    total, files = 0, []
    cands = list((root / "wiki" / "papers").glob("*/review.md")) + list((root / "wiki" / "topics").glob("*.md")) + list((root / "drafts").glob("*.md"))
    for f in cands:
        try:
            text = f.read_text(encoding="utf-8")
        except OSError:
            continue
        new, n = pat.subn(lambda m: m.group(1), text)
        if n:
            f.write_text(new, encoding="utf-8", newline="\n")
            total += n
            files.append(str(f.relative_to(root)).replace("\\", "/"))
    return total, files
