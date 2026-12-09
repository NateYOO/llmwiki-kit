---
name: wiki-view
description: 위키 화면 보기(view). 지금까지의 큐레이션을 최신으로 다시 만들고(llmwiki site) 로컬 주소 서버(llmwiki serve, http://127.0.0.1:8765/)를 켜서 브라우저로 바로 연다. 「위키 보여 줘」「위키 화면 켜 줘」「큐레이션 보고 싶어」「웹페이지로 보고 싶어」, 논문 이름을 주면 그 논문 페이지로. 「끄기」「상태」도.
allowed-tools: Bash(sh "${CLAUDE_PLUGIN_ROOT}/bin/llmwiki" *), PowerShell(& "${CLAUDE_PLUGIN_ROOT}/bin/llmwiki.cmd" *)
---

# wiki-view — 내 큐레이션을 웹페이지로 바로 보기

> **Claude 플러그인(llmwiki)으로 실행 중 — 아래 글의 경로·명령은 이렇게 바꿔 읽는다(이 블록이 본문보다 우선):**
> - **위키 폴더 = 지금 연 폴더**(`wiki/` + `llmwiki.yaml`). 아니면 「먼저 이 폴더를 위키로 만들어야 해요 → `/llmwiki:wiki-setup`」이라고 말하고 멈춘다.
> - 규칙은 위키 폴더의 `CLAUDE.md`→`AGENTS.md`(자동으로 읽힘). 없거나 doctor가 '오래됨'이라 하면 `llmwiki new`로 맞춘다.
> - `llmwiki <명령>`(문서의 `./llmwiki`, `.\llmwiki.cmd` 포함) = Bash 도구 `sh "${CLAUDE_PLUGIN_ROOT}/bin/llmwiki" <명령>` · PowerShell 도구 `& "${CLAUDE_PLUGIN_ROOT}/bin/llmwiki.cmd" <명령>`. 위키 폴더(연 폴더)에서 실행한다.
> - `references/…` = `${CLAUDE_PLUGIN_ROOT}/skills/wiki-ingest/references/…` · 다른 스킬 = `/llmwiki:wiki-ingest` · `/llmwiki:wiki-query` · `/llmwiki:wiki-synthesize` · `/llmwiki:wiki-view`(위키 화면)
> - "가상환경 없음"·"아직 준비가 안 됐어요" 오류면 `/llmwiki:wiki-setup`을 안내하고 멈춘다. 웹 검색 금지는 그대로.


묻지 않고 바로 실행한다. `llmwiki`는 macOS/Linux `./llmwiki`, Windows `.\llmwiki.cmd`. 위키 안의 파일은 만들거나 고치지 않는다(`site/`만 다시 만든다).

## 입력 해석
| 입력 | 할 일 |
|---|---|
| 없음 · "보여 줘" · "켜 줘" · "열어 줘" | 아래 절차 1–4 |
| 논문 제목 일부 · 저자 · slug | 절차 1–4, 마지막 주소를 그 논문 페이지로 |
| "끄기" · "꺼 줘" · "stop" | `llmwiki serve --stop` → 출력 첫 줄 그대로 전하고 끝 |
| "상태" · "켜져 있어?" | `llmwiki serve --status` → `URL:` 줄 그대로 전하고 끝 |

## 절차
1. **최신으로 만들기** — `llmwiki site`. 마지막 리뷰·초안까지 화면에 반영된다. 출력의 `FILE: file:///…` 줄을 기억한다(서버가 안 될 때 쓰는 주소).
2. **주소 서버 켜기** — `llmwiki serve` (이미 켜져 있으면 다시 쓰고, 브라우저를 자동으로 연다. 포트가 쓰이고 있으면 다음 번호로 연다).
   - `RESULT: OK`면 출력 끝의 `URL: http://127.0.0.1:<포트>/`를 기억한다.
   - `RESULT: FAIL`이고 이유가 "시간 초과"면 서버가 늦게 뜬 것일 수 있다 → `llmwiki serve --status`를 **한 번만** 실행해 `URL:`이 있으면 그 주소를 쓴다.
   - 그래도 주소가 없으면 1단계의 `file:///…` 주소로 안내하고(검색·링크 모두 동작) 오류 줄을 그대로 보여 준다. 우회 코드를 짜지 않는다.
3. **논문 페이지(선택)** — 입력에 논문 이름이 있으면 `wiki/index.md`에서 slug를 찾아 주소 끝에 `papers/<slug>/`를 붙인다(파일 주소면 `site/papers/<slug>/index.html`). 여러 편이 맞으면 가장 가까운 한 편을 쓰고 다른 후보 제목을 한 줄로 알려 준다. 없으면 「위키에 그 논문이 없어요」라고 말하고 첫 화면 주소를 준다.
4. **에이전트 앱 안의 브라우저(있으면)** — 이 세션에 앱 내장 브라우저 도구가 있으면 그 주소를 그 브라우저로도 열어 보여 준다. 없으면 건너뛴다(시스템 브라우저는 2단계에서 이미 열렸다).

## 알리기 (짧게, 이 순서)
- `위키 화면: <주소>` 한 줄(논문 페이지를 열었으면 그 주소).
- 논문 수: 1단계 출력의 논문 편수 그대로.
- 「주소가 안 열리면 이 파일을 브라우저로 여세요: `file:///…`」
- 「끄려면 `/llmwiki:wiki-view 끄기`. 컴퓨터를 다시 켜거나 앱을 닫으면 서버가 꺼질 수 있어요 — 그때 `/llmwiki:wiki-view`를 다시 부르면 돼요.」

## 하지 말 것
- `wiki/`·`drafts/`·`projects/`의 파일 만들기·고치기(이 스킬은 보기만 한다). 인터넷 필요 없음, 웹 검색 금지.
- 서버를 여러 번 다시 켜기(같은 오류가 두 번이면 멈추고 파일 주소로 안내).
