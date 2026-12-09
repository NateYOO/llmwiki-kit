#!/bin/sh
# llmwiki 플러그인 SessionStart hook: 연 폴더가 llmwiki 위키 폴더(플러그인 방식)면 규칙 위치와 스킬을 알려 준다.
# 위키 폴더가 아니거나, 키트 폴더 방식(CLAUDE.md에 llmwiki 규칙이 이미 있음)이면 아무것도 출력하지 않는다.
ROOT="$(cd "$(dirname "$0")/.." && { pwd -W 2>/dev/null || pwd; })"   # Git Bash면 C:/… 꼴(PowerShell에서도 쓰이게)
W="${CLAUDE_PROJECT_DIR:-$PWD}"
[ -d "$W/wiki" ] && [ -f "$W/llmwiki.yaml" ] || exit 0
grep -qs "llmwiki" "$W/CLAUDE.md" && exit 0
cat <<MSG
[llmwiki 플러그인] 이 폴더는 LLM 논문 위키 폴더다(wiki/ + llmwiki.yaml).
- 위키 작업(논문 넣기·질문·서론 초안·점검·위키 화면)은 먼저 규칙서 $ROOT/AGENTS.md 를 읽고 따른다. 그 글의 CLI는 "$ROOT/bin/llmwiki" <명령>(PowerShell: & "$ROOT/bin/llmwiki.cmd" <명령>), 스킬은 /llmwiki:wiki-ingest · /llmwiki:wiki-query · /llmwiki:wiki-synthesize 로 바꿔 읽는다.
- 「논문 넣어줘」→ /llmwiki:wiki-ingest, 질문 → /llmwiki:wiki-query, 문서로 정리 → /llmwiki:wiki-synthesize. 웹 검색은 쓰지 않는다.
- "가상환경 없음" 오류면 /llmwiki:wiki-setup.
MSG
