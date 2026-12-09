<!-- Claude(데스크톱 앱 Code 탭 · Claude Code)가 이 폴더를 열면 자동으로 읽는 파일. 규칙 본문은 AGENTS.md 하나뿐이고, 여기는 Claude에서 다른 점만 적는다. -->
# CLAUDE.md — llmwiki (Claude용)

@AGENTS.md

## Claude에서 다른 점 (AGENTS.md보다 이 절이 우선)
- **스킬**: `.claude/skills/wiki-ingest` · `wiki-query` · `wiki-synthesize`. 호출은 `$` 대신 **`/`** — `/wiki-ingest 최근 1편`, `/wiki-query …`, `/wiki-synthesize …`.
  AGENTS.md·스킬 글의 `.agents/skills/<이름>/SKILL.md`는 `.claude/skills/<이름>/SKILL.md`로, `$wiki-…`는 `/wiki-…`로 읽는다. 사용자에게 안내할 때도 `/`로 쓴다.
  `.claude/skills/`는 `.agents/skills/`(원본)를 `llmwiki agent sync`가 고쳐 쓴 사본이다 — 스킬을 고칠 일이 있으면 원본을 고치고 sync한다.
- **CLI 실행**: Bash 도구(macOS·Linux, Windows의 Git Bash)는 `./llmwiki <명령>`, Windows PowerShell 도구는 `.\llmwiki.cmd <명령>`.
- **승인 창**: Claude에는 샌드박스 밖 승인(escalated)이 없고, 도구를 쓸 때 권한 확인 창이 뜬다. AGENTS.md의 "곧 승인 창이 뜹니다. [승인]을 누르세요"는 **"곧 권한 확인 창이 뜰 수 있어요. [허용]을 누르세요"**로 말한다. `.claude/settings.json`이 `llmwiki` 명령을 미리 허용해 두어 보통은 뜨지 않는다.
- **오래 걸리는 명령**: 셸 명령은 한 번에 최대 10분(600000ms)이다. 설치처럼 길어질 수 있는 명령은 timeout 600000으로 실행하고, 그보다 길 것 같으면 백그라운드로 실행해 끝난 뒤 출력을 읽는다.
- **웹 검색 금지**는 `.claude/settings.json`이 WebSearch·WebFetch를 막아 강제한다. 막혔다는 메시지가 나와도 우회하지 않는다.
- **그림·표 PNG**는 Read 도구로 직접 열어 본다(이미지를 볼 수 있음).
- 「새 채팅」은 Claude에서 **새 세션**이다.
