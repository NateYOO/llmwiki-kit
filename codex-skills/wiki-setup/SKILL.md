---
name: wiki-setup
description: 이 폴더를 LLM 위키 폴더로 만들기(처음 한 번). 프로그램 준비(Python 가상환경·한글 변환기 Kordoc·공용 실행기) → 위키 폴더 만들기(wiki/·drafts/·llmwiki.yaml·AGENTS.md, 샘플 3편, 위키 화면) → 점검. 「이 폴더를 위키로 만들어 줘」「llmwiki 시작」「설치해 줘」, 또는 다른 llmwiki 스킬이 '가상환경 없음'·'찾지 못했어요'·'위키 폴더가 아님'이라고 할 때.
---

# wiki-setup — 이 폴더를 내 논문 위키로 (Codex 플러그인, 처음 한 번)

llmwiki 플러그인은 **프로그램**(이 플러그인 안), **Python 가상환경**(`~/.llmwiki/venv`, 모든 위키 폴더가 함께 씀), **위키 데이터**(지금 연 폴더)로 나뉜다. 이 스킬은 뒤의 두 개를 준비한다.

**플러그인 폴더 `<P>` = 이 SKILL.md 파일이 있는 폴더에서 두 단계 위**(`<P>/codex-skills/wiki-setup/SKILL.md`). 스킬 목록에 나온 이 파일의 경로로 `<P>`의 절대 경로를 정한다.
- 처음(2단계)에는 플러그인 실행기를 직접 쓴다: macOS `sh "<P>/bin/llmwiki" setup` · Windows PowerShell `& "<P>\bin\llmwiki.cmd" setup`
- 그 뒤에는 공용 실행기를 쓴다(아래 `llmwiki`): macOS `sh ~/.llmwiki/bin/llmwiki <명령>` · Windows PowerShell `& "$HOME\.llmwiki\bin\llmwiki.cmd" <명령>`

## 절차 (묻지 않고 차례로, 명령이 실패하면 오류를 그대로 보여 주고 멈춘다)
1. **폴더 확인** — 지금 연 폴더(작업 디렉터리)를 확인한다.
   - 이미 `wiki/`와 `llmwiki.yaml`이 있으면 「이미 위키 폴더예요」라고 말하고, 2단계(준비 확인) → `llmwiki new`(규칙 파일만 맞춤, 데이터는 그대로) → 4단계(점검)만 한다.
   - 사용자 홈 폴더 자체, 바탕 화면·문서·다운로드 폴더 자체, 드라이브 최상위(C:\), OneDrive·iCloud·Google Drive·Dropbox 같은 **동기화 폴더 안**이면 만들지 않는다. 「`C:\llmwiki`(맥: `~/llmwiki`) 같은 새 폴더를 만들어 Codex에서 그 폴더를 열고(새 채팅) 다시 `$llmwiki:wiki-setup` 하세요」라고 말하고 멈춘다.
   - 다른 파일이 있는 폴더여도 괜찮다(기존 파일은 덮어쓰지 않음). 플러그인 폴더 `<P>` 자체면 멈춘다.
2. **프로그램 준비** — 먼저 「처음 한 번 Python 가상환경을 준비해요(1~3분). 곧 승인 창이 뜹니다. [승인]을 누르세요」라고 말한 뒤, 플러그인 실행기의 `setup`을 **샌드박스 밖(승인 요청)**으로 실행한다(인터넷과 `~/.llmwiki` 쓰기가 필요).
   - `RESULT: OK`면 다음으로. 이미 준비된 컴퓨터면 금방 끝난다.
   - "Python 3.10 이상도 uv도 없습니다"면 출력의 `해결` 줄(uv 설치 명령)을 그대로 보여 주고, 사용자가 허락하면 그 명령을 승인 요청으로 실행한 뒤 `setup`을 한 번 더. 그래도 안 되면 멈춘다.
2-1. **한글 변환기(Kordoc) 설치** — `llmwiki hwpx --install` (Node.js의 npm으로 `~/.llmwiki/kordoc`에 설치, 이미 있으면 그대로, 1분 안팎). 자료 만들기가 `.md`와 함께 한글 `.hwpx`를 만드는 데 쓴다.
   - `RESULT: FAIL`이면 출력의 `해결:` 줄을 그대로 보여 주고 **멈추지 말고** 다음 단계로 간다(HWPX만 안 될 뿐 위키·초안은 됨). Node.js가 없다는 내용이면 사용자가 허락할 때만 그 설치 명령을 실행하고 `llmwiki hwpx --install`을 한 번 더.
3. **위키 폴더 만들기** — `llmwiki new` (wiki/·drafts/·projects/·raw/·llmwiki.yaml·.gitignore, 규칙 파일 AGENTS.md(Codex용)·CLAUDE.md(Claude용), 샘플 논문 3편, 위키 화면 site/를 만들고 브라우저로 연다. 기존 파일은 그대로).
   - 출력에 "원래 파일이 있어 옆에 *.llmwiki.md로 둠"이 있으면 그 줄을 그대로 알려 준다.
4. **점검** — `llmwiki doctor --offline`. FAIL이 있으면 그 줄을 그대로 읽어 주고 멈춘다.
5. **알리기** (이 순서로, 짧게)
   - doctor 마지막 줄(`설치 완료 ✅ / 남은 일: …`) 그대로.
   - `위키 화면: file:///…` 줄 그대로(브라우저에 샘플 논문 3편이 보이면 성공).
   - 「**새 채팅**을 열면 이 폴더의 규칙(AGENTS.md)이 적용돼요. 그다음 `$llmwiki:wiki-ingest 최근 1편`(논문 넣기) · `$llmwiki:wiki-query <질문>` · `$llmwiki:wiki-synthesize 서론 <주제>`를 쓰세요. 샘플 논문은 「샘플 논문 빼 줘」로 뺄 수 있어요.」
   - Zotero 준비: 「Zotero를 켜고 설정(윈도우: 편집 → 설정, 맥: Zotero → 설정) → 고급 → 기타 → 'Allow other applications on this computer to communicate with Zotero' 체크, 새 컬렉션 `llmwiki-practice`에 논문 PDF 1편을 넣으세요.」

## 하지 말 것
- 시스템 설정 변경(실행 정책 등), 관리자 권한 요구, 다른 프로그램 설치(사용자가 허락한 uv 설치만 예외), 기존 파일 덮어쓰기·삭제, 유료 API.
