"""에이전트(Codex 앱 · Claude 데스크톱 앱/Claude Code)별 차이를 한곳에 모은다.

- 규칙서: Codex는 `AGENTS.md`, Claude는 `CLAUDE.md`(내용은 `@AGENTS.md` 가져오기 + Claude 전용 메모).
- 스킬: 원본은 `.agents/skills/`(Codex가 읽음). Claude용 `.claude/skills/`는 원본을 고쳐 쓴 **사본**이다
  (`$wiki-` → `/wiki-`, `.agents/skills/` → `.claude/skills/`). Windows 심볼릭 링크는 관리자 권한·개발자 모드가
  필요해 학생 환경에 맞지 않으므로 복사한다. 원본을 고친 뒤에는 `llmwiki agent sync`(doctor가 어긋남을 WARN).
- 화면·안내 문구의 에이전트 이름과 스킬 호출 기호: `llmwiki.yaml`의 `agent`(codex | claude | auto).
  auto면 Claude Code 셸(환경 변수 CLAUDECODE=1)에서 돌 때 claude, 아니면 codex.
표준 라이브러리만 사용."""
from __future__ import annotations

import os
import re
from pathlib import Path

AGENTS: dict[str, dict[str, str]] = {
    "codex": {"name": "Codex", "prefix": "$", "skills_dir": ".agents/skills", "rules": "AGENTS.md"},
    "claude": {"name": "Claude", "prefix": "/", "skills_dir": ".claude/skills", "rules": "CLAUDE.md"},
}
SKILLS = ("wiki-ingest", "wiki-query", "wiki-synthesize")
SRC_DIR = ".agents/skills"
CLAUDE_DIR = ".claude/skills"


def kind(cfg: dict | None = None) -> str:
    val = str((cfg or {}).get("agent") or "auto").strip().lower()
    if val in AGENTS:
        return val
    return "claude" if os.environ.get("CLAUDECODE") == "1" else "codex"


def name(cfg: dict | None = None) -> str:
    """화면·안내에 쓸 에이전트 이름: Codex / Claude."""
    return AGENTS[kind(cfg)]["name"]


def call(skill: str, cfg: dict | None = None) -> str:
    """스킬 호출 문구: Codex `$wiki-query`, Claude `/wiki-query`."""
    return AGENTS[kind(cfg)]["prefix"] + skill


def ask_prefix(text: str, cfg: dict | None = None) -> str:
    """`$wiki-…`로 쓴 문장을 지금 에이전트의 호출 기호로 바꾼다."""
    return to_claude(text) if kind(cfg) == "claude" else text


# ---------------------------------------------------------------- Claude용 스킬 사본
def to_claude(text: str) -> str:
    """Codex용 스킬 글을 Claude용으로: 호출 기호와 스킬 폴더 경로만 바꾼다(그 밖의 글은 그대로)."""
    text = text.replace(SRC_DIR + "/", CLAUDE_DIR + "/")
    return re.sub(r"\$(wiki-(?:ingest|query|synthesize))", r"/\1", text)


def _pairs(root: Path):
    src_root = root / SRC_DIR
    for skill in SKILLS:
        base = src_root / skill
        if not base.is_dir():
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if not d.startswith((".", "__"))]
            for fn in sorted(filenames):
                if fn.startswith("."):
                    continue
                src = Path(dirpath) / fn
                rel = src.relative_to(src_root)
                yield rel, src, root / CLAUDE_DIR / rel


def _expected(src: Path) -> bytes:
    if src.suffix.lower() in (".md", ".txt", ".yaml", ".yml"):
        return to_claude(src.read_text(encoding="utf-8")).encode("utf-8")
    return src.read_bytes()


def stale_skills(root: Path) -> list[str]:
    """`.claude/skills/` 사본 중 원본과 어긋난(없거나 내용이 다른) 파일 목록. 원본이 없으면 []."""
    out = []
    for rel, src, dst in _pairs(root):
        if not dst.exists() or dst.read_bytes().replace(b"\r\n", b"\n") != _expected(src).replace(b"\r\n", b"\n"):
            out.append(rel.as_posix())
    return out


def sync_skills(root: Path) -> list[str]:
    """`.agents/skills/` → `.claude/skills/` (Claude용으로 고쳐 쓴 사본). 바꾼 파일 목록을 돌려준다.
    `.claude/skills/` 안의 다른 스킬(학생이 따로 만든 것)은 건드리지 않는다."""
    changed = []
    for rel in stale_skills(root):
        src = root / SRC_DIR / rel
        dst = root / CLAUDE_DIR / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        with open(dst, "wb") as f:
            f.write(_expected(src))
        changed.append(rel)
    return changed


# ---------------------------------------------------------------- llmwiki.yaml의 agent 값
AGENT_LINE = re.compile(r"^agent:.*$", re.M)


def set_agent(root: Path, value: str) -> str:
    """llmwiki.yaml의 `agent:` 줄만 바꾼다(주석·다른 설정은 그대로). 줄이 없으면 맨 위에 넣는다."""
    value = value.strip().lower()
    if value not in (*AGENTS, "auto"):
        raise ValueError(f"agent는 codex | claude | auto 중 하나여야 합니다: {value}")
    path = root / "llmwiki.yaml"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    line = f"agent: {value}   # codex | claude | auto(Claude Code 안에서 돌면 claude) — 화면 버튼·안내의 이름과 스킬 호출 기호($ / /)"
    if AGENT_LINE.search(text):
        text = AGENT_LINE.sub(line, text, count=1)
    else:
        head, sep, rest = text.partition("\n")
        text = (head + sep + line + "\n" + rest) if head.startswith("#") else (line + "\n" + text)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return value
