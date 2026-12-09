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
SKILLS = ("wiki-ingest", "wiki-query", "wiki-synthesize", "wiki-view")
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


def _prefix(cfg: dict | None = None) -> str:
    k = kind(cfg)
    if os.environ.get("LLMWIKI_PLUGIN") == "1":   # 플러그인 스킬: Claude /llmwiki:wiki-query · Codex $llmwiki:wiki-query
        return ("/" if k == "claude" else "$") + PLUGIN_NAME + ":"
    return AGENTS[k]["prefix"]


def call(skill: str, cfg: dict | None = None) -> str:
    """스킬 호출 문구: Codex `$wiki-query`, Claude `/wiki-query`, Claude 플러그인 `/llmwiki:wiki-query`."""
    return _prefix(cfg) + skill


def ask_prefix(text: str, cfg: dict | None = None) -> str:
    """`$wiki-…`로 쓴 문장을 지금 에이전트(·플러그인)의 호출 기호로 바꾼다."""
    if kind(cfg) != "claude" and os.environ.get("LLMWIKI_PLUGIN") != "1":
        return text
    return re.sub(r"\$(wiki-(?:ingest|query|synthesize|view))", lambda m: _prefix(cfg) + m.group(1), text)


# ---------------------------------------------------------------- Claude용 스킬 사본 두 가지
# 1) 폴더 방식  .claude/skills/  — 키트 폴더를 연 세션에서 /wiki-ingest
# 2) 플러그인   skills/          — 플러그인(저장소 루트 = 플러그인 루트)을 설치하면 어느 폴더에서나 /llmwiki:wiki-ingest
#    플러그인 사본은 키트 저장소(.claude-plugin/plugin.json이 있는 곳)에서만 만든다. wiki-setup 스킬은 손으로 쓴 것(원본 없음).
PLUGIN_NAME = "llmwiki"
PLUGIN_DIR = "skills"
_CALL_RE = re.compile(r"\$(wiki-(?:ingest|query|synthesize|view))")


def to_claude(text: str) -> str:
    """Codex용 스킬 글을 Claude(폴더 방식)용으로: 호출 기호와 스킬 폴더 경로만 바꾼다(그 밖의 글은 그대로)."""
    text = text.replace(SRC_DIR + "/", CLAUDE_DIR + "/")
    return _CALL_RE.sub(r"/\1", text)


PLUGIN_HEADER = r"""
> **Claude 플러그인(llmwiki)으로 실행 중 — 아래 글의 경로·명령은 이렇게 바꿔 읽는다(이 블록이 본문보다 우선):**
> - **위키 폴더 = 지금 연 폴더**(`wiki/` + `llmwiki.yaml`). 아니면 「먼저 이 폴더를 위키로 만들어야 해요 → `/llmwiki:wiki-setup`」이라고 말하고 멈춘다.
> - 규칙은 위키 폴더의 `CLAUDE.md`→`AGENTS.md`(자동으로 읽힘). 없거나 doctor가 '오래됨'이라 하면 `llmwiki new`로 맞춘다.
> - `llmwiki <명령>`(문서의 `./llmwiki`, `.\llmwiki.cmd` 포함) = Bash 도구 `sh "${CLAUDE_PLUGIN_ROOT}/bin/llmwiki" <명령>` · PowerShell 도구 `& "${CLAUDE_PLUGIN_ROOT}/bin/llmwiki.cmd" <명령>`. 위키 폴더(연 폴더)에서 실행한다.
> - `references/…` = `${CLAUDE_PLUGIN_ROOT}/skills/wiki-ingest/references/…` · 다른 스킬 = `/llmwiki:wiki-ingest` · `/llmwiki:wiki-query` · `/llmwiki:wiki-synthesize` · `/llmwiki:wiki-view`(위키 화면)
> - "가상환경 없음"·"아직 준비가 안 됐어요" 오류면 `/llmwiki:wiki-setup`을 안내하고 멈춘다. 웹 검색 금지는 그대로.
"""

CODEX_HEADER = r"""
> **Codex 플러그인(llmwiki)으로 실행 중 — 아래 글의 경로·명령은 이렇게 바꿔 읽는다(이 블록이 본문보다 우선):**
> - **위키 폴더 = 지금 연 폴더**(`wiki/` + `llmwiki.yaml`). 아니면 「먼저 이 폴더를 위키로 만들어야 해요 → `$llmwiki:wiki-setup`」이라고 말하고 멈춘다.
> - 규칙은 위키 폴더의 `AGENTS.md`(자동으로 읽힘). 없거나 doctor가 '오래됨'이라 하면 `llmwiki new`로 맞춘다.
> - `llmwiki <명령>`(문서의 `./llmwiki`, `.\llmwiki.cmd` 포함) = macOS·Linux **`sh ~/.llmwiki/bin/llmwiki <명령>`** · Windows PowerShell **`& "$HOME\.llmwiki\bin\llmwiki.cmd" <명령>`**. 위키 폴더(연 폴더)에서 실행한다.
>   "찾지 못했어요"·"가상환경 없음"·파일이 없다는 오류면 `$llmwiki:wiki-setup`을 안내하고 멈춘다.
> - 이 글 속 상대 경로(`../wiki-ingest/references/…` 등)는 **이 SKILL.md가 있는 폴더 기준**이다. 다른 스킬 = `$llmwiki:wiki-ingest` · `$llmwiki:wiki-query` · `$llmwiki:wiki-synthesize` · `$llmwiki:wiki-view`(위키 화면). 웹 검색 금지는 그대로.
"""

CODEX_DIR = "codex-skills"


def _insert_header(text: str, header: str, extra_fm: str = "") -> str:
    """SKILL.md의 frontmatter에 extra_fm을 붙이고, 첫 제목(# …) 바로 뒤에 안내 블록을 넣는다."""
    if not text.startswith("---"):
        return header + text
    end = text.index("\n---", 3)
    fm, body = text[:end] + extra_fm, text[end + 4:]
    stripped = body.lstrip("\n")
    if stripped.startswith("# "):
        eol = body.find("\n", len(body) - len(stripped))
        eol = len(body) if eol < 0 else eol
        body = body[:eol] + "\n" + header + body[eol:]
    else:
        body = header + body
    return fm + "\n---" + body


def to_plugin(text: str, is_skill_md: bool) -> str:
    """Codex용 스킬 글을 Claude 플러그인용으로: 호출 기호(/llmwiki:…)·경로(${CLAUDE_PLUGIN_ROOT})를 바꾸고
    SKILL.md에는 플러그인 안내 블록과 llmwiki 실행 허용(allowed-tools)을 넣는다."""
    text = text.replace(SRC_DIR + "/", "${CLAUDE_PLUGIN_ROOT}/" + PLUGIN_DIR + "/")
    text = text.replace("../wiki-ingest/references/", "${CLAUDE_PLUGIN_ROOT}/" + PLUGIN_DIR + "/wiki-ingest/references/")
    text = _CALL_RE.sub(r"/" + PLUGIN_NAME + r":\1", text)
    if is_skill_md:
        text = _insert_header(text, PLUGIN_HEADER,
                              '\nallowed-tools: Bash(sh "${CLAUDE_PLUGIN_ROOT}/bin/llmwiki" *), '
                              'PowerShell(& "${CLAUDE_PLUGIN_ROOT}/bin/llmwiki.cmd" *)')
    return text


def to_codex_plugin(text: str, is_skill_md: bool) -> str:
    """Codex용 스킬 글을 Codex 플러그인용으로: `.agents/skills/<스킬>/…` → SKILL.md 기준 상대 경로(`../<스킬>/…`),
    SKILL.md에는 플러그인 안내 블록(공용 실행기 ~/.llmwiki/bin/llmwiki)을 넣는다. 호출은 `$llmwiki:wiki-…`(Codex가 플러그인 스킬에 붙이는 이름)."""
    text = text.replace(SRC_DIR + "/", "../")
    text = _CALL_RE.sub(r"$" + PLUGIN_NAME + r":\1", text)
    if is_skill_md:
        text = _insert_header(text, CODEX_HEADER)
    return text


def _targets(root: Path) -> list[tuple[str, Path]]:
    out = [("claude", root / CLAUDE_DIR)]
    if (root / ".claude-plugin" / "plugin.json").exists():
        out.append(("plugin", root / PLUGIN_DIR))
    if (root / ".codex-plugin" / "plugin.json").exists():
        out.append(("codex-plugin", root / CODEX_DIR))
    return out


def _pairs(root: Path):
    src_root = root / SRC_DIR
    for target, dst_root in _targets(root):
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
                    yield target, rel, src, dst_root / rel


def _expected(target: str, src: Path) -> bytes:
    if src.suffix.lower() in (".md", ".txt", ".yaml", ".yml"):
        t = src.read_text(encoding="utf-8")
        t = (to_claude(t) if target == "claude" else to_plugin(t, src.name == "SKILL.md") if target == "plugin"
             else to_codex_plugin(t, src.name == "SKILL.md"))
        return t.encode("utf-8")
    return src.read_bytes()


_LABEL = {"claude": CLAUDE_DIR, "plugin": PLUGIN_DIR, "codex-plugin": CODEX_DIR}


def _stale(root: Path):
    for target, rel, src, dst in _pairs(root):
        want = _expected(target, src)
        if not dst.exists() or dst.read_bytes().replace(b"\r\n", b"\n") != want.replace(b"\r\n", b"\n"):
            yield target, rel, dst, want


def stale_skills(root: Path) -> list[str]:
    """Claude용 사본(.claude/skills/, 키트 저장소면 플러그인 skills/도) 중 원본과 어긋난 파일 목록."""
    return [_LABEL[t] + "/" + rel.as_posix() for t, rel, _, _ in _stale(root)]


def sync_skills(root: Path) -> list[str]:
    """`.agents/skills/` → `.claude/skills/`(+ 키트 저장소면 플러그인 `skills/`). 바꾼 파일 목록을 돌려준다.
    다른 스킬(학생이 따로 만든 것, 플러그인의 wiki-setup)은 건드리지 않는다."""
    changed = []
    for t, rel, dst, want in list(_stale(root)):
        dst.parent.mkdir(parents=True, exist_ok=True)
        with open(dst, "wb") as f:
            f.write(want)
        changed.append(_LABEL[t] + "/" + rel.as_posix())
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
