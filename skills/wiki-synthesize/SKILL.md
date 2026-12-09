---
name: wiki-synthesize
description: 위키 종합(synthesize) — 원하는 자료를 말하면 그 목적·독자·형식에 가장 맞는 초안을 내 위키 논문만 근거로 만들어 drafts/ 또는 projects/<주제>/에 .md와 한글 .hwpx(Kordoc)로 저장(위키 화면 '초안·아이디어'에도 보여요). 예: 연구계획서 선행연구 절, 발표 개요, 문헌고찰 표, 비교표, 수업 읽기 자료, 지도교수 보고, 서론. 정해진 틀(서론·주제탐색·결합·공통한계·이어쓰기·네트워크)도 있어요.
allowed-tools: Bash(sh "${CLAUDE_PLUGIN_ROOT}/bin/llmwiki" *), PowerShell(& "${CLAUDE_PLUGIN_ROOT}/bin/llmwiki.cmd" *)
---

# wiki-synthesize — 내가 원하는 자료를, 내 위키 논문으로

> **Claude 플러그인(llmwiki)으로 실행 중 — 아래 글의 경로·명령은 이렇게 바꿔 읽는다(이 블록이 본문보다 우선):**
> - **위키 폴더 = 지금 연 폴더**(`wiki/` + `llmwiki.yaml`). 아니면 「먼저 이 폴더를 위키로 만들어야 해요 → `/llmwiki:wiki-setup`」이라고 말하고 멈춘다.
> - 규칙은 위키 폴더의 `CLAUDE.md`→`AGENTS.md`(자동으로 읽힘). 없거나 doctor가 '오래됨'이라 하면 `llmwiki new`로 맞춘다.
> - `llmwiki <명령>`(문서의 `./llmwiki`, `.\llmwiki.cmd` 포함) = Bash 도구 `sh "${CLAUDE_PLUGIN_ROOT}/bin/llmwiki" <명령>` · PowerShell 도구 `& "${CLAUDE_PLUGIN_ROOT}/bin/llmwiki.cmd" <명령>`. 위키 폴더(연 폴더)에서 실행한다.
> - `references/…` = `${CLAUDE_PLUGIN_ROOT}/skills/wiki-ingest/references/…` · 다른 스킬 = `/llmwiki:wiki-ingest` · `/llmwiki:wiki-query` · `/llmwiki:wiki-synthesize` · `/llmwiki:wiki-view`(위키 화면)
> - "가상환경 없음"·"아직 준비가 안 됐어요" 오류면 `/llmwiki:wiki-setup`을 안내하고 멈춘다. 웹 검색 금지는 그대로.


먼저 `wiki/index.md`를 읽는다. `llmwiki`는 macOS/Linux `./llmwiki`, Windows `.\llmwiki.cmd`.

## 요청 읽기 — 사용자가 원하는 것에 맞춘다 (가장 먼저)
이 스킬의 기본은 **사용자가 말한 자료를 그 목적에 가장 맞게 만드는 것**이다. 아래 번호 모드는 자주 쓰는 틀일 뿐, 요청을 틀에 끼워 맞추지 않는다.
1. 요청에서 네 가지를 읽는다: **무엇**(자료 종류) · **누구에게·어디에**(독자·용도: 학위논문, 학술지 투고, 학회 발표, 수업, 연구계획서, 지도교수 보고 등) · **형식·분량**(문단·표·개요·슬라이드 개요, 쪽수·글자 수, 학술지 양식) · **범위**(주제·논문·관점).
2. 요청이 아래 번호 모드와 딱 맞으면(「서론」「결합」「공통한계」「이어쓰기」…) 그 절의 구조를 쓴다. 그 밖의 모든 요청은 **F 자유 요청**으로, 그 목적에 가장 적합한 구조를 직접 정한다.
3. 말하지 않은 것은 묻지 않고 합리적으로 정해 0단계 알림의 「정한 것」에 적는다(예: 독자=학위논문 심사위원 · 분량=A4 2쪽 · 문체=학술체). 사용자가 바꾸라고 하면 반영한다. **묻는 경우는 하나**: 요청이 전혀 다른 두 자료로 읽혀 결과가 완전히 달라질 때만 한 번 짧게 묻는다.
4. 어떤 구조든 공통 규칙(근거 꼬리표·위키 안 자료만·원문 복사 금지)은 그대로다.


## 0. 만들 파일 먼저 알리기 (모든 모드, 검색·작성 전에)
`wiki/index.md`만 읽고, 다른 작업을 하기 전에 채팅에 먼저 이렇게 보여 준다:
```
만들 파일: merge-<짧은이름>-YYYYMMDD.md · 저장 위치: drafts/ (주제 폴더를 말했으면 projects/<주제이름>/)
모드: 3 결합   (번호 모드가 아니면: F 자유 요청 — <자료 종류>)
정한 것: 독자·용도 / 형식·분량 / 문체 (사용자가 말하지 않은 것만)
쓸 논문: <slug1>, <slug2>
덧붙일 파일: (이어쓰기일 때만) drafts/<기존 파일>.md — 끝에 덧붙이기만, 기존 문장은 그대로
목차:
1. …  (3–6줄)
이대로 만들게요. 바꾸려면 지금 말해 주세요.
```
- 알린 뒤 **멈추지 말고 같은 턴에서 바로 이어서 작업한다.** 새 파일 만들기는 확인 없이 하는 일이라(AGENTS.md 5절 2번) 답을 기다리지 않는다. 사용자가 바꾸라고 하면 그때 반영한다. (2 주제탐색의 `wiki/topics/` 새 페이지 목록 확인은 2절대로)
- 쓸 논문은 slug 목록. 아직 못 정했으면 「검색 후 정함」이라고 쓴다.

공통 규칙:
- **모든 문장**에 근거 꼬리표 `[근거: <slug> · <섹션 또는 p.N>]`. 여러 논문이면 `[근거: a · Gap; b · p.3]`. 근거 없는 문장은 `(가설)`로 시작한다.
- 결과는 **`drafts/`에 새 파일로 저장**한다(파일 이름은 아래 표). 사용자가 주제 폴더(`projects/<주제이름>/`)를 말하면 **그 폴더에** 같은 파일 이름으로 저장한다(그림 링크는 `../../wiki/papers/…`). 같은 이름이 있으면 덮어쓰지 말고 `-2`를 붙인다. 사용자 글은 고치지 않는다. **예외는 하나, 5 이어쓰기**: 사용자가 그 파일을 이어 써 달라고 했을 때만 기존 `.md` 끝에 덧붙인다(기존 문장은 지우거나 고치지 않음).
- **한글 파일(기본)**: `.md`를 저장한 뒤 `llmwiki hwpx <저장한 .md 경로>` → 같은 이름의 `.hwpx`(학술 초안 서식: 명조, Kordoc). 사용자가 「md만」이라고 하면 건너뛴다. 공문서 양식(보고서·계획서)을 원하면 `--preset 보고서`처럼 붙인다. `RESULT: FAIL`이고 「Kordoc이 없어요」면 `llmwiki hwpx --install`을 한 번 실행한 뒤 다시 한 번만 변환하고, 그래도 안 되면 오류 줄을 그대로 전하고 `.md`만 남긴다. 이어쓰기(5)로 `.md`를 고쳤으면 `.hwpx`도 다시 만든다(같은 이름 `.hwpx`는 그 `.md`에서 만든 사본이라 덮어써도 된다).
- 저장 후 `llmwiki index` → `llmwiki log synthesize "<모드>: <주제>" --note "<저장한 경로>"`(예: drafts/… 또는 projects/<주제이름>/…). (위키 화면 `site/`가 있으면 log가 자동 갱신 → 학생에게 "브라우저 새로고침(F5, 맥 Cmd+R)" 안내)
- **synthesize = `drafts/`에 남기는 문서.** 채팅으로 짧게 답하거나 비교·아이디어 몇 줄만 원하면 `/llmwiki:wiki-query`(사실 확인·비교·아이디어·연구 확장·반론·깊게 조사)로 안내한다. 웹 검색 금지, 위키 안 자료만.
- `/llmwiki:wiki-query` 대화에서 넘어온 경우(「응」「만들어 줘」): 그 대화의 아이디어를 재료로 쓴다. 근거 꼬리표는 그대로 `wiki/`만 가리킨다. 대화에서 나온 아이디어는 `(가설)` 또는 「대화에서 나온 아이디어」로 표시하고 꼬리표를 붙이지 않는다.
- 위키에 논문이 부족하면(모드별 최소 편수 미만) 그렇게 말하고 `/llmwiki:wiki-ingest`를 제안한다. 그래도 원하면 진행하되 맨 위에 "근거 n편" 경고를 쓴다.

| 모드 | 한 줄 호출 예 | 저장 파일 |
|---|---|---|
| **F 자유 요청 (기본)** | `/llmwiki:wiki-synthesize 연구계획서 선행연구 절, A4 2쪽` · `/llmwiki:wiki-synthesize 10분 발표 개요` · `/llmwiki:wiki-synthesize 문헌고찰 표` | `drafts/<종류-영문>-<주제-영문>-YYYYMMDD.md` (예: `slides-outline-llm-tutoring-20261210.md`) |
| 1 서론 | `/llmwiki:wiki-synthesize 서론 LLM 튜터링의 학습 효과` | `drafts/intro-<주제-영문>-YYYYMMDD.md` |
| 2 주제탐색 | `/llmwiki:wiki-synthesize 주제탐색 AI 교육` | `wiki/topics/<주제>.md` (+ `drafts/topic-map-<분야>-YYYYMMDD.md`) |
| 3 결합 | `/llmwiki:wiki-synthesize 결합 2024-schmucker-… + 2024-wang-…` | `drafts/merge-<짧은이름>-YYYYMMDD.md` |
| 4 공통한계 | `/llmwiki:wiki-synthesize 공통한계` | `drafts/gaps-YYYYMMDD.md` (+ 원자료 `drafts/_sections-limitation-gap-YYYYMMDD.md`) |
| 5 이어쓰기 | `/llmwiki:wiki-synthesize 이어쓰기 drafts/문헌고찰.md` | 그 파일 끝에 덧붙임 (새 파일 없음) |
| N1 이웃 | `/llmwiki:wiki-synthesize 이웃 <새 논문 slug>` | `drafts/net-neighbors-<slug>-YYYYMMDD.md` |
| N2 덩어리서론 | `/llmwiki:wiki-synthesize 덩어리서론` | `drafts/net-intro-flow-YYYYMMDD.md` |
| N3 미해결빈틈 | `/llmwiki:wiki-synthesize 미해결빈틈` | `drafts/net-open-gaps-YYYYMMDD.md` |
| N4 군집결합 | `/llmwiki:wiki-synthesize 군집결합` | `drafts/net-bridge-YYYYMMDD.md` |
| N5 허브 | `/llmwiki:wiki-synthesize 허브` | `drafts/net-hubs-YYYYMMDD.md` |

## F. 자유 요청 (기본 — 번호 모드에 딱 맞지 않는 모든 요청)
1. **재료 모으기**: `llmwiki search "<주제 핵심어>"`(한·영 둘 다)로 관련 리뷰를 찾고, 자료 종류에 맞는 섹션을 `llmwiki sections --name <섹션들> --slugs <찾은 slug들>`로 모은다(예: 선행연구·비교 → `essence,how,achievement,limitation` · 배경 → `known,why` · 빈틈 → `gap,limitation`). 수치·주장은 review.md와 source.md 해당 페이지에서 확인한다. 그림이 도움이 되는 자료(발표·수업)면 `llmwiki figures "<내용>"`.
2. **구조 정하기**: 그 자료를 실제로 쓰는 사람이 기대하는 모양을 따른다. 예:
   | 요청 | 구조 |
   |---|---|
   | 연구계획서 선행연구 절 | 흐름별 선행연구 → 종합·시사점 → 본 연구의 차별점 |
   | 발표(10분) 개요 | 슬라이드별 제목 · 핵심 문장 1–2개 · 쓸 그림(위키 그림 경로) · 말할 거리 |
   | 문헌고찰 표 | `논문 \| 대상 \| 방법 \| 주요 결과 \| 한계` 표 + 표 아래 해석 문단 |
   | 비교표 | 기준 열 표 + 조건부 결론 |
   | 수업 읽기 자료 | 학습 목표 → 논문별 쉬운 요약 → 토론 질문 |
   | 지도교수님 보고 | 요약 3줄 → 근거 → 다음 단계·질문 |
   | 초록·요약문 | 정해진 글자 수 안의 한 문단 |
   학술지·기관 양식을 말하면 그 양식(장 구성·인용 형식)을 따른다.
3. **쓰기**: 맨 위에
   ```
   # <자료 제목>
   > 요청: 「<사용자 요청 그대로>」 · 근거 n편 · 자동 생성 초안 — 사람이 검토·수정할 것 (YYYY-MM-DD)
   ```
   본문은 정한 구조대로, 사실 문장마다 꼬리표(표는 칸마다 또는 행 끝). 끝에 `## 참고한 위키 페이지`(리뷰 링크). 그림을 넣으면 dual-coding 캡션과 "원문 PDF 캡처 · 로컬 연구용 — 공개 배포 시 저작권 확인".
4. 위키 근거가 요청을 다 채우지 못하면 채운 만큼 쓰고, 빈 부분은 `(위키에 근거 없음 — Zotero 검색어: "…")`로 남긴다. 지어내지 않는다.
5. 저장 → `llmwiki hwpx <경로>`(한글 파일) → `llmwiki index` → `llmwiki log synthesize "F <자료 종류>: <주제>" --note "<경로>"`.

## 1. 서론 초안 (최소 2편)
1. `llmwiki search "<주제 핵심어>"` 로 관련 리뷰를 찾고, `llmwiki sections --name known,gap,why,essence,limitation --slugs <찾은 slug들>` 로 재료를 모은다.
2. 각 리뷰와 필요한 source.md 페이지를 읽어 수치·주장을 확인한다.
3. 구조(한국어, 학술 문체, 문단마다 3–6문장):
   ```
   # 서론 초안: <주제>
   > 근거 n편 · 자동 생성 초안 — 사람이 검토·수정할 것 (YYYY-MM-DD)
   ## 1. 배경            (Known 중심: 왜 중요한 분야인가)
   ## 2. 선행연구        (논문별 접근과 성과를 비교, 같은 흐름끼리 묶기)
   ## 3. 연구 공백        (Gap·Limitation의 공통점 → 아직 안 된 것)
   ## 4. 연구 목적        (공백에서 나온 목적·연구질문 1–3개, (가설) 표시)
   ## 참고한 위키 페이지  (리뷰 링크 목록: ../wiki/papers/<slug>/review.md)
   ```
4. 문장 끝마다 꼬리표. 원문 문장 복사 금지(인용은 2문장 이하 `>`).

## 2. 주제 탐색 (최소 3편 권장)
1. `llmwiki clusters` (군집·대표 단어·군집 간 유사도) 와 `llmwiki related --json` 을 본다. 각 리뷰의 category·tags·Essence도 읽는다.
2. 군집마다 이름을 짓고 `wiki/topics/<영문-소문자-하이픈>.md` 를 만들거나 갱신한다(형식은 `${CLAUDE_PLUGIN_ROOT}/skills/wiki-ingest/references/wiki-format.md` 6절: 핵심 정리 / 논문 / 열린 질문). 새 파일을 만들기 전 목록을 보여 주고 확인.
3. `drafts/topic-map-<분야>-YYYYMMDD.md`:
   - 군집 표: 군집 이름 · 논문 · 대표 단어 · 공통 질문 (각 칸 근거)
   - 군집이 왜 이렇게 나뉘었는지 설명(자동 군집은 어휘 기반이라는 한계 명시)
   - **미탐색 조합**: `cross_links` 유사도가 낮은 군집 쌍 또는 서로 링크가 없는 논문 쌍 → "A의 방법 × B의 문제" 형식 2–4개, 각 조합마다 왜 비어 있는지 근거와 (가설).
4. `llmwiki related --write`(주제 페이지가 생기면 연결 확인) → `llmwiki index` → log.

## 3. 아이디어 결합 (2–3개 입력)
입력은 논문 slug/제목 또는 `drafts/` 아이디어 메모. 이름이 모호하면 `llmwiki search`로 찾아 확인한다.
1. 각 입력의 Essence·How·Achievement·Limitation(메모면 핵심 주장)을 읽는다 (`llmwiki sections --name essence,how,achievement,limitation --slugs a,b`).
2. `drafts/merge-<짧은이름>-YYYYMMDD.md`:
   ```
   # 아이디어 결합: <A> × <B> (× <C>)
   ## 1. 각 재료의 핵심       (입력별 2–3문장, 꼬리표)
   ## 2. 결합 제안            (무엇을 합치면 무엇이 새로 가능한가, 연구질문 1–2개, (가설))
   ## 3. 충돌·긴장             (가정·대상·측정·규모가 어긋나는 지점 — 표: 항목 | A | B | 해결안)
   ## 4. 검증 방법             (설계·대상·측정 지표·비교 조건·필요한 데이터, 예상 위험)
   ## 5. 다음 행동             (읽을 논문, 파일럿 규모 등 3개 이내)
   ```

## 4. 공통 한계·빈틈·후속연구 (최소 2편)
1. `llmwiki sections --name limitation,gap --out drafts/_sections-limitation-gap-YYYYMMDD.md` (원자료 저장; 이미 있으면 `--force` 대신 날짜 뒤 `-2`).
2. 원자료를 읽고 패턴을 묶는다(예: 표본·기간, 측정 도구, 일반화, 윤리·프라이버시, 비용·확장성, 재현성).
3. `drafts/gaps-YYYYMMDD.md`:
   ```
   # 공통 한계·빈틈·후속연구 (n편)
   | 패턴 | 해당 논문(꼬리표) | 구체 내용 | 후속연구 방향 (가설) |
   |---|---|---|---|
   ## 가장 자주 나온 빈틈 3개 — 왜 반복되나
   ## 내 연구로 이어질 수 있는 질문 (가설)
   ```
   표의 각 행은 최소 1개 꼬리표. 한 논문에만 나온 것은 "단발"로 표시.

## 5. 이어쓰기 (기존 .md에 덧붙이기)
사용자가 「drafts/… 이어서 써줘」처럼 **그 파일을 이어 써 달라고 했을 때만** 한다. `drafts/`·`projects/<주제이름>/`의 `.md`만(한글·엑셀 등은 안 함).
1. 대상 파일을 끝까지 읽고 문체·구조·이미 인용한 논문을 파악한다. 파일이 없으면 새 파일로 만들지 물어본다.
2. 0단계에서 「덧붙일 파일」을 보여 주고 이어서 진행한다. 쓸 내용은 위키에서 찾는다(`llmwiki search`, 필요하면 `--scope source`).
3. **파일 끝에 덧붙이기만 한다.** 기존 문장은 지우거나 고치지 않는다(고칠 점은 채팅으로 제안만). 추가 부분 앞에 `<!-- llmwiki: AI 추가 YYYY-MM-DD -->`.
4. 사실 문장마다 꼬리표 + 문단 끝에 리뷰 링크 `[제목](../wiki/papers/<slug>/review.md)`(projects/<주제이름>/ 안이면 `../../wiki/papers/…`).
5. `llmwiki index` → `llmwiki log draft "<파일 이름> 이어쓰기" --note "<파일 경로>"`.

## N. 네트워크를 질문거리로 (시각화가 아니라 "무엇을 물을지"를 찾는 용도)
링크 = review.md 사이의 상대 링크. 자동 링크(`## Related Papers` 블록)와 **근거 링크**(블록 밖 '에이전트 해석'에 근거와 함께 쓴 링크)를 구분한다.
논문이 적으면 자동 링크가 거의 모두를 잇는다 → 판단은 **근거 링크 수**와 관계(🏛 기반/🔗 후속/🔄 다른 접근)를 우선한다.
모든 문장에 근거 꼬리표, 저장 후 `llmwiki index` → `llmwiki log synthesize "N<번호> <이름>: <대상>" --note "drafts/<파일>"`.

### N1. 새 논문의 이웃과 관계 (`이웃 <slug>`)
1. `llmwiki related <slug>` (관계·링크 방향·공유 주제·공저자·자동 점수).
2. 이웃마다 review.md의 Essence·Motivation·Limitation을 읽고 표: `이웃 | 관계(자동) | 실제 관계(내 판단: 기반·후속·다른 접근·응용·반론) | 근거`.
3. "이 논문이 이웃들 사이에서 차지하는 자리" 3–5문장 + 새 논문의 review.md '에이전트 해석'에 넣을 링크 문장 제안(넣는 것은 사용자 확인 후).

### N2. 연결 덩어리별 서론 흐름 (`덩어리서론`)
1. `llmwiki hubs` 의 '연결 덩어리'와 `llmwiki clusters` 군집을 함께 본다(덩어리가 1개면 군집 단위로).
2. 덩어리/군집마다 서론 문단 흐름 한 줄씩: `배경 → 선행연구(이 덩어리의 논문들) → 빈틈 → 이 덩어리에서 나올 연구 목적`, 문장마다 근거.
3. 덩어리 간 연결 문장 1–2개(어느 덩어리의 빈틈을 다른 덩어리의 방법이 메우는지).

### N3. 연결된 논문들의 공통 한계 중 미해결 빈틈 (`미해결빈틈`)
1. `llmwiki hubs`로 덩어리(또는 지정한 논문 묶음)를 정하고 `llmwiki sections --name limitation,gap --slugs <그 묶음> --out drafts/_sections-limitation-gap-net-YYYYMMDD.md`.
2. 한계를 패턴으로 묶은 뒤, 각 패턴이 **묶음 안의 다른 논문에서 해결됐는지** 확인(그 논문의 Achievement·How). 표: `패턴 | 제기한 논문 | 해결 시도한 논문(있으면) | 상태(미해결/부분/해결) | 근거`.
3. 미해결 패턴만 골라 후속연구 질문 2–3개 (`(가설)`).

### N4. 링크가 없는 두 군집 결합 (`군집결합`)
1. `llmwiki clusters` 의 군집 간 `유사도`와 `링크 수`(근거 링크)를 본다. **근거 링크 0**이거나 링크가 가장 적은 군집 쌍을 고른다.
2. 두 군집의 대표 논문(허브)을 하나씩 골라 3절 '결합' 형식(공통 질문 · 결합 제안 · 충돌/전제 · 검증 방법)으로 쓴다.
3. 왜 아직 안 묶였는지(분야·방법·데이터 차이)를 근거와 함께 1–2문장.

### N5. 허브 논문 (`허브`)
1. `llmwiki hubs --top 5`.
2. 허브마다: 무엇이 여러 논의를 잇는지(공유 개념·방법), 허브를 빼면 끊기는 연결, 허브의 한계가 이웃들에 미치는 영향 — 문장마다 근거.
3. "처음 읽을 3편" 추천 순서(허브 → 이웃)와 이유.

## 하지 말 것
- 근거 없는 일반론으로 문단 채우기, 원문 문단 복사, 사용자 메모 수정(이어쓰기의 끝에 덧붙이기만 예외), 유료 API.

## 끝나면 알리기
저장과 `llmwiki index`·log가 끝나면 채팅에 저장한 경로와 화면 위치를 알려 준다:
```
저장했어요: drafts/<파일 이름>.md (주제 폴더면 projects/<주제이름>/<파일 이름>.md)
한글 파일: drafts/<파일 이름>.hwpx (한글·한컴독스로 열기)
브라우저 F5(맥 Cmd+R) → 📝 초안·아이디어에서 보여요.
```
(위키 화면 `site/`가 아직 없으면 「위키 화면 열어 줘」라고 말하라고 안내한다.)
