# LLM 위키 스타터 키트 — Zotero 논문을 나만의 지식 파트너로

> **🤖 AI 에이전트에게 — 사용자가 이 저장소 주소를 주고 「설치해 줘」라고 했다면 (Claude 데스크톱 앱 Code 탭 · Claude Code)**
> 저장소를 받거나(clone·다운로드) 다른 명령을 만들지 말고, 지금 연 폴더에서 아래 3단계를 차례로 실행한다(Bash 도구, 각 timeout 600000).
> 1. 사용자에게 「플러그인을 설치해요(인터넷, 2~5분). 권한 확인 창이 뜨면 [허용]을 누르세요」라고 먼저 말한다.
> 2. `claude plugin marketplace add NateYOO/llmwiki-kit || claude plugin marketplace update llmwiki-kit` → `claude plugin install llmwiki@llmwiki-kit || claude plugin update llmwiki@llmwiki-kit`
> 3. `claude plugin list --json`에서 `"id": "llmwiki@llmwiki-kit"`의 `installPath`를 읽고 `sh "<installPath>/setup/plugin-install.sh"` 실행 → 출력 끝의 `AGENT:` 줄대로 말하고 멈춘다(`RESULT: OK` 설치 끝 · `FOLDER` 폴더만 바꾸면 됨 · `FAIL` 오류 그대로 보여 주기).
>
> Zotero는 없어도 된다(PDF 경로로 논문 넣기). Codex 앱이면 아래 표의 Codex 줄, 폴더째 설치는 [INSTALL_FOR_AGENT.md](INSTALL_FOR_AGENT.md).

## 🧭 사용 순서 한눈에 (Claude 데스크톱 앱 · Code 탭)

```mermaid
flowchart TD
    A["① 빈 폴더 만들고 열기<br/>예: C:\llmwiki · 맥 ~/llmwiki<br/>(OneDrive·바탕 화면·다운로드 자체는 피하기)"]
    B["② 새 세션에 한 줄<br/>https://github.com/NateYOO/llmwiki-kit 설치해 줘<br/>→ 권한 창 [허용]"]
    C{"설치 결과"}
    D["③ /llmwiki:wiki-setup<br/>(폴더가 안 맞을 때만:<br/>빈 폴더를 열고 다시)"]
    E["④ 새 세션 열기<br/>/ 를 치면 스킬 5개가 보임"]
    F["⑤ 논문 넣기<br/>/llmwiki:wiki-ingest PDF 경로<br/>(Zotero가 있으면: 최근 1편)"]
    G["⑥ 위키 화면 보기<br/>/llmwiki:wiki-view<br/>→ http://127.0.0.1:8765/"]
    H["⑦ 묻기<br/>/llmwiki:wiki-query 질문<br/>(내 위키 근거만, 채팅 답)"]
    I["⑧ 자료 만들기<br/>/llmwiki:wiki-synthesize 서론·결합·공통한계 주제<br/>→ drafts/ 에 .md 저장"]

    A --> B --> C
    C -- "설치 끝 ✅" --> E
    C -- "폴더만 바꾸면 됨" --> D --> E
    E --> F --> G
    G --> H --> I
    H -- "더 읽을 논문이 필요하면" --> F
    I -- "논문을 더 넣고 다시" --> F

    classDef once fill:#eef2ff,stroke:#4f46e5,color:#1e1b4b;
    classDef use fill:#ecfdf5,stroke:#059669,color:#064e3b;
    class A,B,C,D,E once;
    class F,G,H,I use;
```

| 단계 | 언제 | 채팅에 쓰는 말 | 결과 |
|---|---|---|---|
| ①–② 설치 | 컴퓨터마다 **한 번** | `https://github.com/NateYOO/llmwiki-kit 설치해 줘` | 플러그인(전역)·Python 준비·이 폴더를 위키로·샘플 3편 |
| ③ 셋업 | 새 위키 폴더마다 (설치 때 폴더가 안 맞았을 때도) | `/llmwiki:wiki-setup` | `wiki/`·`drafts/`·규칙 파일·위키 화면 |
| ④ 새 세션 | 설치 직후 한 번 | — | `/`에 `wiki-ingest · wiki-query · wiki-synthesize · wiki-view · wiki-setup` |
| ⑤ 논문 넣기 | 논문마다 | `/llmwiki:wiki-ingest C:\논문\paper.pdf` · Zotero면 `/llmwiki:wiki-ingest 최근 1편` | `wiki/papers/<논문>/` 한국어 7섹션 리뷰·그림·표·관련 논문 |
| ⑥ 화면 보기 | 언제든 | `/llmwiki:wiki-view` (논문 이름을 붙이면 그 논문, `끄기`) | 브라우저에 논문 목록·리뷰·네트워크 |
| ⑦ 묻기 | 언제든 | `/llmwiki:wiki-query LLM 튜터의 학습 효과 근거는?` | 근거 꼬리표 달린 채팅 답 + 「참고한 곳」 (파일은 안 만듦) |
| ⑧ 자료 만들기 | 논문 2편 이상 | `/llmwiki:wiki-synthesize 서론 <주제>` · `결합 <논문1> + <논문2>` · `공통한계` | `drafts/*.md` (위키 화면 「초안·아이디어」에도 보임) |

- Zotero는 선택입니다. 없으면 ⑤에서 PDF 경로를 주면 됩니다.
- 샘플 논문 3편은 「샘플 논문 빼 줘」로 뺄 수 있습니다. 업데이트는 `claude plugin update llmwiki@llmwiki-kit` 뒤 새 세션.

> **이제현 박사님의 Paper Curation 아이디어를 바탕으로 만들었습니다. 감사드립니다.**
> 원작: [이제현 박사님 · Paper Curation](https://github.com/jehyunlee/paper-curation) · 위키 구조: [Andrej Karpathy · LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
> Based on Paper Curation by 이제현 (https://github.com/jehyunlee/paper-curation)
> 위키 화면(논문 목록·리뷰 화면·지식 네트워크)은 Paper Curation의 화면 코드를 이 키트에 맞게 고쳐 쓴 것이고, 나머지(리뷰 형식, raw→wiki→schema 3층 구조)도 두 작업을 바탕으로 했습니다. 가져온 부분은 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)에 있습니다.

0\) 빈 폴더를 만들고 Codex 앱에서 [폴더 열기] (예: C:\llmwiki)\
1\) 오른쪽 위 복사 버튼\
2\) 새 채팅에 붙여넣기\
3\) [승인]

> **플러그인으로 설치하면 더 쉽습니다(권장, Windows·macOS 공통).** 한 번 설치하면 어느 폴더에서나 스킬이 보이고, 키트를 폴더째 받지 않아도 됩니다. → [1-4절](#1-4-플러그인으로-설치-권장--claudecodex-windowsmacos)
>
> | 앱 | 설치(한 번) | 그다음 위키 폴더를 열고 |
> |---|---|---|
> | Claude 데스크톱 앱(Code 탭) | `/plugin marketplace add NateYOO/llmwiki-kit` → `/plugin install llmwiki@llmwiki-kit` | 새 세션에서 `/llmwiki:wiki-setup` |
> | Codex 앱 | 터미널 `codex plugin marketplace add NateYOO/llmwiki-kit` → 앱의 **플러그인** 탭에서 `llmwiki` 설치(또는 `codex plugin add llmwiki@llmwiki-kit`) | 새 채팅에서 `$llmwiki:wiki-setup` |
>
> 위 상자(폴더째 설치)도 그대로 됩니다. Claude에서 폴더째 설치하려면 [1-3절](#1-3-claude-데스크톱-앱code-탭으로-설치)의 상자를 쓰세요(스킬 호출은 `$` 대신 `/`).

## 0. 한눈에: 이 폴더 = 내 작업 폴더

```
llmwiki/                        ← ChatGPT 데스크톱 앱(Codex) 또는 Claude 데스크톱 앱(Code 탭)에서 "이 폴더"를 엽니다
├── AGENTS.md                   ← 에이전트 규칙서 (반드시 맨 위에)
├── .agents/skills/             ← 스킬 3개 (반드시 맨 위에) — 숨김 폴더
│   ├── wiki-ingest/  wiki-query/  wiki-synthesize/  wiki-view/
├── CLAUDE.md                   ← Claude용 규칙서 (`@AGENTS.md`로 같은 규칙을 가져옴 + Claude 전용 메모)
├── .claude/                    ← Claude용: skills/(스킬 3개 사본) · settings.json(llmwiki 허용 · 웹 검색 차단)
├── llmwiki   llmwiki.cmd       ← CLI 실행기 (macOS / Windows)
├── llmwiki.yaml                ← 설정 (Zotero 주소, 실습 컬렉션 이름)
├── wiki/                       ← 위키 (에이전트가 씀)
│   ├── index.md  log.md
│   ├── papers/<논문>/review.md · source.md · figures/ · tables/
│   └── topics/
├── drafts/                     ← 내 글·초안 (서론, 아이디어 메모)
├── projects/<주제이름>/          ← 내 연구 주제 폴더 (초안·한글·엑셀)
├── raw/                        ← Zotero 밖 PDF (선택)
├── examples/sample-wiki/       ← 복구용 샘플 위키 3편 (CC BY 4.0)
├── tools/  setup/  .venv/      ← 프로그램 (건드리지 않음)
├── .claude-plugin/ skills/ .codex-plugin/ codex-skills/ bin/  ← 플러그인용(1-4절: Claude·Codex). 폴더 방식 설치에는 복사되지 않음
└── INSTALL_FOR_AGENT.md        ← 에이전트용 설치 절차
```

**왜 맨 위인가?** Codex는 앱에서 연 폴더(Primary 폴더)에서 `AGENTS.md`와 `.agents/skills/`를 자동으로 찾습니다.
- git이 없는 폴더에서는 **연 폴더 하나만** 봅니다. 키트를 하위 폴더(예: `내연구/starter-kit/`)에 넣고 바깥 폴더를 열거나, 하위 폴더를 열고 규칙서는 상위에 두면 **인식되지 않습니다.**
- git 저장소면 저장소 루트부터 연 폴더까지 차례로 찾습니다.
- (박스에서 codex-cli 0.154.0 `codex debug prompt-input`으로 5가지 배치를 직접 확인했습니다. 앱 버전에 따라 달라질 수 있습니다.)

**Claude(데스크톱 앱 Code 탭 · Claude Code)를 쓰나요?** Claude는 연 폴더의 `CLAUDE.md`와 `.claude/skills/`를 자동으로 읽습니다. 키트에 둘 다 들어 있습니다.
- **키트 폴더 자체를 열어야 합니다(Codex와 같음).** 스킬 3개는 *프로젝트 스킬*이라 키트 폴더를 연 세션에서만 `/`에 보입니다. 키트를 하위 폴더(예: `내연구/llmwiki/`)에 두고 바깥 폴더 `내연구/`를 열면 **스킬이 안 보입니다** — Code 탭에서 `llmwiki/` 폴더를 골라 새 세션을 여세요.
- 스킬은 **세션을 시작할 때** 읽습니다. 설치·`llmwiki agent sync`를 한 세션에서는 바로 안 보일 수 있으니 **새 세션**을 여세요.
- 전역 스킬(`~/.claude/skills/`)로 옮기지 마세요. 스킬이 그 폴더의 `./llmwiki`·`wiki/`·`AGENTS.md`를 쓰기 때문에 다른 폴더에서는 "작업 폴더를 찾지 못했습니다" 오류만 납니다.
- `CLAUDE.md`는 `@AGENTS.md` 한 줄로 같은 규칙을 가져오고, Claude에서 다른 점(스킬 호출 `/`, 권한 확인 창, 10분 명령 제한)만 덧붙입니다.
- `.claude/skills/`는 `.agents/skills/`(원본)를 `$`→`/`로 고친 **사본**입니다. 원본을 고치면 `llmwiki agent sync`로 맞추세요(`llmwiki doctor`가 어긋남을 알려 줌).
- `llmwiki.yaml`의 `agent: auto`(기본)는 Claude 안에서 실행되면 위키 화면의 안내 문구를 Claude·`/wiki-query`로 만듭니다. 고정하려면 `llmwiki agent claude`.

**macOS Finder에서 `.agents`가 안 보이나요?** 이름이 `.`으로 시작하는 폴더는 숨겨집니다. Finder에서 **Cmd + Shift + .(마침표)** 를 누르면 보입니다(다시 누르면 숨김).

**권장 설정:** 모델 **GPT-6 Luna (`gpt-6-luna`)** · 추론 노력 **Medium**. (무료 계정에서 쓸 수 있는 모델이 Luna입니다. High는 사용량이 약 1.5배라 Medium으로 고정하세요.)
Claude는 기본 모델·노력 그대로 쓰면 됩니다. **Claude Code(데스크톱 앱 Code 탭)는 유료 요금제(Pro 이상)가 필요**하니 수업 전에 확인하세요.

## 1. 설치 (기본: 한 문장 설치 — 터미널 필요 없음)

1. **빈 폴더 만들기** — Windows: `C:\llmwiki` · macOS: 홈 폴더의 `llmwiki` (OneDrive·iCloud·문서·바탕 화면 **안은 피하세요**: 동기화가 설치 파일 수천 개와 충돌합니다)
2. ChatGPT 데스크톱 앱 → Codex → 그 폴더 열기 (모델 Luna, 추론 Medium)
3. 채팅창에 **맨 위 복사 상자의 설치 문장**을 그대로 붙여 넣기 (상자 오른쪽 위 복사 버튼)
4. 에이전트가 "곧 승인 창이 뜹니다. [승인]을 누르세요"라고 하면 **[승인]** 을 누릅니다(보통 2번). Windows 확인 창(화면이 어두워지며 "이 앱이 디바이스를 변경하도록 허용…")은 보통 뜨지 않습니다(Git은 이미 있을 때만 씀). 혹시 뜨면 **[예]**, 창이 안 보이는데 오래 멈춰 있으면 **작업 표시줄에서 깜빡이는 방패 아이콘**을 누르세요.
5. 5~10분 뒤 `설치 완료 ✅ / 남은 일: …` 이 나오면 끝. **새 채팅**을 열어 2절의 인식 확인을 해 보세요.

- 설치 문장에 첫 명령(받기 + 폴더 점검)이 글자 그대로 들어 있어 에이전트가 따로 판단할 것이 없습니다. 다음 명령은 그 명령의 출력이 알려 줍니다(`AGENT_CMD:` 줄). 절차의 원본은 [INSTALL_FOR_AGENT.md](INSTALL_FOR_AGENT.md)입니다.

에이전트가 하는 일(학생은 승인만): 받기 + 폴더 점검 → (Windows) winget 확인·Git 확인(이미 있으면 사용, 설치는 강사 옵션 `-WithGit`) → **uv로 Python 3.12 설치(관리자 권한 없음, Microsoft Store python 별칭을 쓰지 않음)** → 키트 받기(Git이 없으면 ZIP) → `.venv`에 pymupdf·pyyaml·pyzotero 설치 → UTF-8 설정 → `llmwiki doctor`.
다시 실행해도 안전합니다(이미 있는 파일은 덮어쓰지 않음). 내 컴퓨터에 남는 변경: 사용자 환경 변수 `PYTHONUTF8=1`(한글 출력용, Windows) 하나와 uv·Python(사용자 폴더). 오류 코드(E00~E07, DOCTOR_FAIL 17)는 [INSTALL_FOR_AGENT.md](INSTALL_FOR_AGENT.md) 표를 보세요.

### 1-1. 다른 설치 방법
| 방법 | 언제 | 하는 법 |
|---|---|---|
| **Download ZIP** (표준 수동) | 에이전트 설치가 안 될 때 | GitHub 저장소 → 초록색 **Code** → **Download ZIP** → 압축 풀기 → 풀린 폴더를 `C:\llmwiki`(또는 `~/llmwiki`)로 옮김 → Codex에서 그 폴더를 열고 맨 위 설치 문장을 보냄(이미 키트가 있으면 받기를 건너뛰고 설치만 함) |
| git clone (고급) | Git을 쓰는 사람 | `git clone https://github.com/NateYOO/llmwiki-kit llmwiki` → 그 폴더에서 맨 위 설치 문장, 또는 아래 터미널 명령 |
| 터미널 한 줄 | 터미널에 익숙한 사람 | macOS: `curl -LsSf https://github.com/NateYOO/llmwiki-kit/raw/main/setup/install_mac.sh \| bash` · Windows PowerShell: `irm https://github.com/NateYOO/llmwiki-kit/raw/main/setup/install_windows.ps1 \| iex` |
| 수동 스크립트 | 키트 폴더 안에서 | Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File setup\bootstrap-windows.ps1` · macOS: `bash setup/bootstrap-mac.sh` |

Windows에는 Git이 기본으로 없으므로 **Download ZIP**이 표준 수동 경로입니다.

### 1-2. 이미 있는 내 연구 폴더에 넣기 (중급)
**방법 A — CLI** (키트 폴더에서 한 번 설치를 마친 뒤):
```
./llmwiki init ~/Documents/my-thesis            # macOS
.\llmwiki.cmd init C:\Users\me\my-thesis         # Windows
```
기존 파일은 **절대 덮어쓰지 않습니다.** 대상에 `AGENTS.md`가 이미 있으면 키트 규칙서를 `AGENTS.llmwiki.md`로 옆에 두고 합치는 방법을 안내합니다(`--append-agents`를 주면 기존 AGENTS.md 끝에 "AGENTS.llmwiki.md를 따르라"는 짧은 블록만 덧붙임). 그다음 그 폴더에서 `setup` 스크립트를 한 번 더 실행해 `.venv`를 만듭니다.

**방법 B — Codex에 복사 부탁** (내 연구 폴더를 Codex에서 연 상태로, 아래를 그대로 붙여 넣기):
```
다음 경로의 LLM 위키 스타터 키트를 지금 열린 이 폴더의 맨 위에 설치해 줘.
키트 경로: <키트 폴더 경로>
1) 복사: AGENTS.md, .agents/ (폴더째), tools/, setup/, llmwiki, llmwiki.cmd, llmwiki.yaml, wiki/(index.md·log.md·papers/·topics/), drafts/README.md, projects/README.md, raw/README.md, examples/, .gitattributes
2) 같은 이름의 파일이 이미 있으면 절대 덮어쓰지 말고 건너뛴 뒤 목록으로 알려 줘.
3) 이 폴더에 AGENTS.md가 이미 있으면 덮어쓰지 말고 키트 것을 AGENTS.llmwiki.md로 복사한 다음, 두 파일을 어떻게 합칠지 제안만 해 줘(내가 승인하기 전엔 기존 AGENTS.md를 고치지 마).
4) 끝나면 복사/건너뜀/합치기 제안을 표로 보여 주고, Windows면 powershell -NoProfile -ExecutionPolicy Bypass -File setup\bootstrap-windows.ps1 -AllowNonEmpty, macOS면 bash setup/bootstrap-mac.sh --allow-nonempty 를 실행해 줘. 실행 전에 "곧 승인 창이 뜹니다. [승인]을 누르세요"라고 말해 줘.
```

### 1-3. Claude 데스크톱 앱(Code 탭)으로 설치
1. 빈 폴더 만들기(1절과 같음: `C:\llmwiki` · `~/llmwiki`, 동기화 폴더 피하기)
2. Claude 데스크톱 앱 → **Code** 탭 → 그 폴더를 열고 새 세션
3. 아래 상자를 그대로 붙여 넣기 → 권한 확인 창이 뜨면 **[허용]**
```text
LLM 위키 키트를 이 폴더에 설치해 주세요. 저장소: https://github.com/NateYOO/llmwiki-kit
1) 먼저 저에게 "곧 권한 확인 창이 뜰 수 있어요. [허용]을 누르세요"라고 말하고,
2) 제 컴퓨터에 맞는 아래 한 줄을 글자 그대로 실행한 뒤(Windows는 PowerShell 도구로, 시간 제한 600000ms),
3) 출력 끝의 RESULT: 줄과 AGENT: 줄이 시키는 대로만 하세요. 다른 명령은 만들지 마세요.
Windows: [Console]::OutputEncoding=[Text.Encoding]::UTF8; iwr -useb https://github.com/NateYOO/llmwiki-kit/raw/main/setup/bootstrap-windows.ps1 -OutFile "$env:TEMP\llmwiki-bootstrap.ps1"; powershell -NoProfile -ExecutionPolicy Bypass -File "$env:TEMP\llmwiki-bootstrap.ps1" -CheckOnly -RepoUrl https://github.com/NateYOO/llmwiki-kit -Agent claude
macOS: curl -fsSL https://github.com/NateYOO/llmwiki-kit/raw/main/setup/bootstrap-mac.sh -o /tmp/llmwiki-bootstrap.sh && bash /tmp/llmwiki-bootstrap.sh --check-only --repo https://github.com/NateYOO/llmwiki-kit --agent claude
```
- 1절과 같은 설치 스크립트에 `-Agent claude`(맥 `--agent claude`)만 붙었습니다. 다른 점: 샌드박스 밖 승인 대신 도구 권한 확인 창, 셸 명령은 한 번에 최대 10분, 설치 끝에 `llmwiki agent claude`(화면 버튼·안내를 Claude용으로, `.claude/skills/` 사본 확인).
- 이미 Codex용으로 설치한 폴더라면 다시 설치하지 말고, Claude에서 그 폴더를 열어 「`llmwiki agent claude` 실행해 줘」라고만 하세요.
- 기존 폴더에 `CLAUDE.md`가 이미 있으면 덮어쓰지 않고 키트 것을 `CLAUDE.llmwiki.md`로 옆에 둡니다(`llmwiki init … --append-agents`는 기존 CLAUDE.md 끝에 `@AGENTS.md` 블록만 덧붙임).

### 1-4. 플러그인으로 설치 (권장) — Claude·Codex, Windows·macOS
키트를 폴더째 받지 않고, **프로그램·스킬은 플러그인에**, **내 논문 위키(데이터)는 내가 연 폴더에** 둡니다. 한 번 설치하면 어떤 폴더를 열어도 스킬이 보입니다. 같은 저장소가 Claude 플러그인이자 Codex 플러그인입니다.

**1) 플러그인 설치(한 번만)**
- **Claude 데스크톱 앱(Code 탭)**: 입력창에 두 줄을 차례로 보냅니다(또는 입력창 옆 **+ → 플러그인 추가**에서 마켓플레이스 `NateYOO/llmwiki-kit` 추가 후 `llmwiki` 설치).
  ```text
  /plugin marketplace add NateYOO/llmwiki-kit
  /plugin install llmwiki@llmwiki-kit
  ```
  터미널이라면 `claude plugin marketplace add NateYOO/llmwiki-kit` → `claude plugin install llmwiki@llmwiki-kit`.
- **Codex 앱**: 터미널(Windows PowerShell · macOS 터미널)에서 마켓플레이스를 추가한 뒤, Codex 앱의 **플러그인** 탭에서 `llmwiki`를 설치합니다(터미널로 바로 설치해도 됨).
  ```text
  codex plugin marketplace add NateYOO/llmwiki-kit
  codex plugin add llmwiki@llmwiki-kit
  ```

**2) 위키 폴더 만들기(폴더마다 한 번)** — 빈 폴더(예: `C:\llmwiki` · `~/llmwiki`, 동기화 폴더 피하기)를 앱에서 열고 새 세션(새 채팅)에서 「이 폴더를 위키로 만들어 줘」 또는 Claude `/llmwiki:wiki-setup` · Codex `$llmwiki:wiki-setup`.
- 처음 한 번 Python 가상환경(`~/.llmwiki/venv`)과 공용 실행기(`~/.llmwiki/bin/llmwiki`, Windows `llmwiki.cmd`)를 준비합니다(1~3분, 권한·승인 창이 뜨면 [허용]/[승인]). 모든 위키 폴더가 함께 씁니다. Python 3.10+ 또는 [uv](https://docs.astral.sh/uv/)가 필요합니다 — 없으면 스킬이 내 OS에 맞는 uv 설치 명령을 보여 주고 허락을 구합니다(macOS에서 개발자 도구 설치 창이 뜨는 `python3`는 쓰지 않음).
- 위키 폴더에는 `wiki/`·`drafts/`·`projects/`·`raw/`·`llmwiki.yaml`·`.claude/settings.json`(Claude 웹 검색 차단)과 **규칙 파일 `AGENTS.md`(Codex가 읽음)·`CLAUDE.md`(Claude가 읽음)**이 생기고, 샘플 논문 3편과 위키 화면이 열립니다. 기존 파일은 덮어쓰지 않습니다(원래 있던 AGENTS.md/CLAUDE.md는 그대로 두고 키트 규칙을 `*.llmwiki.md`로 옆에 둠).
- 한 위키 폴더를 Claude와 Codex에서 번갈아 써도 됩니다.

**3) 쓰기** — 새 세션(새 채팅)을 연 뒤
| | Claude | Codex |
|---|---|---|
| 논문 넣기 | `/llmwiki:wiki-ingest 최근 1편` | `$llmwiki:wiki-ingest 최근 1편` |
| 질문 | `/llmwiki:wiki-query <질문>` | `$llmwiki:wiki-query <질문>` |
| 문서로 정리 | `/llmwiki:wiki-synthesize 서론 <주제>` | `$llmwiki:wiki-synthesize 서론 <주제>` |
| 위키 화면 보기(웹페이지) | `/llmwiki:wiki-view` | `$llmwiki:wiki-view` |

「논문 넣어 줘」처럼 말로 해도 됩니다(위키 폴더의 규칙 파일이 안내함).
- **업데이트**: Claude `/plugin marketplace update llmwiki-kit` · Codex `codex plugin marketplace upgrade llmwiki-kit`. 그다음 위키 폴더에서 「`llmwiki new` 실행해 줘」(규칙 파일만 새로 맞춤, 데이터는 그대로 — `llmwiki doctor`가 '오래됨'으로 알려 줌).
- **지우기**: Claude `/plugin uninstall llmwiki@llmwiki-kit` · Codex `codex plugin remove llmwiki@llmwiki-kit`. 위키 폴더와 `~/.llmwiki`는 그대로 남습니다.
- 폴더 방식(1절·1-3절)으로 설치한 폴더에서는 그 폴더의 `$wiki-…`/`/wiki-…` 스킬을 그대로 쓰면 됩니다.

## 2. 인식 확인 (설치 후 새 채팅에서)
```
이 폴더의 AGENTS.md와 사용 가능한 스킬 목록을 말해줘
```
기대하는 답(예시):
> 이 폴더의 AGENTS.md는 Zotero 논문으로 연구 위키를 관리하는 규칙서입니다(리뷰 형식은 이제현 박사님의 Paper Curation 기반). 사용할 수 있는 스킬은 3개입니다.
> - **wiki-ingest** — 논문 넣기(추출 → 한국어 7섹션 리뷰 → 관련 링크)
> - **wiki-query** — 근거를 달아 채팅으로 답하기, 문구·그림 찾기, 아이디어(파일은 만들지 않음)
> - **wiki-synthesize** — 서론 초안·주제 탐색·아이디어 결합·공통 한계·이어쓰기·네트워크 질문(문서 파일로 저장)
> - **wiki-view** — 위키 화면을 최신으로 만들고 로컬 주소(http://127.0.0.1:8765/)로 바로 열기, 논문 이름을 주면 그 논문 페이지로(끄기: `wiki-view 끄기`)

스킬이 안 보이면: ① 연 폴더의 맨 위에 `AGENTS.md`와 `.agents/skills/`가 있는지(0절) ② 새 채팅을 열었는지 ③ 앱 재시작. 그래도 `$스킬`이 안 되면 "논문 넣어줘"처럼 말로 요청하세요 — AGENTS.md가 해당 SKILL.md를 직접 읽게 합니다.

**Claude에서는**: 새 세션 채팅창에 `/`를 치면 `wiki-ingest` · `wiki-query` · `wiki-synthesize` · `wiki-view`가 목록에 보여야 합니다. 안 보이면 ① 맨 위에 `CLAUDE.md`와 `.claude/skills/`가 있는지 ② 「`llmwiki agent sync` 실행해 줘」 ③ 새 세션.

## 3. Zotero 준비 (무료 계정, PDF는 내 컴퓨터에 저장)
1. Zotero 7 이상 설치·실행 → **Zotero 설정(윈도우: 편집 → 설정, 맥: Zotero → 설정) → 고급 → 기타 → 'Allow other applications on this computer to communicate with Zotero' 체크** (한국어 화면에서도 이 체크 항목 이름은 영어로 나와요)
2. 새 컬렉션 **`llmwiki-practice`** 를 만들고 넣을 논문 PDF **1편**을 끌어다 넣기(2편째는 선택). PDF가 Zotero에 첨부된 로컬 파일이어야 하고, 하위 컬렉션은 만들지 마세요. 이름을 다르게 만들었으면 `llmwiki.yaml`의 `practice_collection`을 그 이름으로 바꾸세요(컬렉션이 하나뿐이면 자동으로 그것을 씁니다).
3. 새 채팅에서 「llmwiki doctor --offline 을 승인 요청으로 실행해 줘」 → `Zotero 로컬 API`와 `실습 컬렉션`이 PASS인지 확인 (샌드박스 안에서 돌리면 Zotero 접속이 막혀 거짓 WARN이 날 수 있어 승인 요청으로 실행합니다)
- `$wiki-ingest 최근 1편`은 이 컬렉션에서 **Zotero에 추가한 날짜**가 가장 최근이고, PDF가 있고, 위키에 아직 없는 논문을 골라 넣습니다(`llmwiki zotero next`). 그래서 컬렉션에는 실습할 논문만 넣으세요.
- Zotero 검색은 제목·저자·연도의 **글자를 그대로** 비교합니다. 한국어로 찾으면 영어 논문이 0건이므로 **영어 단어**로 찾으세요(에이전트는 자동으로 영어로 바꿔 검색합니다). 초록까지 찾으려면 `--everything`.
- Zotero가 꺼져 있으면 `zotero.sqlite`의 **복사본**(-wal·-shm 포함)을 읽습니다. 원본 DB에는 절대 쓰지 않습니다.
- 별도 Zotero CLI를 쓰고 싶으면 `llmwiki.yaml`의 `external_cli`에 명령 템플릿을 넣습니다(JSON 출력, `{query}` `{collection}` `{tag}` `{limit}` `{key}` 치환).

## 4. 쓰는 법 (한 줄 프롬프트)
아래의 `$wiki-…`는 Codex 표기입니다. **Claude에서는 `/wiki-…`**(예: `/wiki-ingest 최근 1편`)로 쓰세요.
| 하고 싶은 일 | 채팅에 |
|---|---|
| 논문 넣기 | `$wiki-ingest 최근 1편` (가장 기본) · `$wiki-ingest tutoring` · `$wiki-ingest raw/논문.pdf` |
| 근거 있는 답 | `$wiki-query LLM 튜터의 학습 효과 근거는?` (내 위키 안 자료만, 웹 검색 안 함, 끝에 「참고한 곳」) |
| 연구자 질문 | `$wiki-query 정말 있나? …` · `비교: …` · `연구 확장: …` · `반론: …` · `깊게 조사: …` → [COMMANDS.md 3-1 연구자 질문 예시](COMMANDS.md#3-1-연구자-질문-예시-복사해서-채팅창에) |
| 위키 화면 보기 | 「위키 화면 열어 줘」 · 「위키 화면 새로 만들어 줘」 · 「이 폴더에서 위키 화면 다시 켜 줘」 |
| 샘플 논문 빼기 | 「샘플 논문 빼 줘」 (설치 때 자동으로 들어간 샘플 3편만 빠짐, 내 논문은 그대로) |
| 문구·그림 찾기 | `"learning by teaching" 문구 어디 나와?` · `시스템 구조 그림 찾아줘` |
| 점검 | 「점검해 줘」 (`llmwiki lint` 실행 후 결과 설명) |
| 서론 초안 | `$wiki-synthesize 서론 LLM 튜터링의 학습 효과` |
| 주제 탐색 | `$wiki-synthesize 주제탐색 AI 교육` |
| 아이디어 결합 | `$wiki-synthesize 결합 <논문1 slug> + <논문2 slug>` |
| 공통 한계·빈틈 | `$wiki-synthesize 공통한계` |
| 새 논문의 이웃 | `$wiki-synthesize 이웃 <slug>` |
| 연결 덩어리별 서론 흐름 | `$wiki-synthesize 덩어리서론` |
| 미해결 빈틈 | `$wiki-synthesize 미해결빈틈` |
| 링크 없는 군집 결합 | `$wiki-synthesize 군집결합` |
| 허브 논문 | `$wiki-synthesize 허브` |
결과는 `drafts/`에 저장되고 `wiki/log.md`에 기록됩니다. 모든 문장에 `[근거: 논문slug · 섹션/p.N]`이 붙습니다.
**위키 화면(브라우저)**: `llmwiki site`가 `site/index.html`을 만듭니다. 이 파일을 브라우저로 열면(서버·인터넷 필요 없음) 논문 목록·연도/주제 필터·검색·논문별 리뷰·그림·관련 논문·원문 페이지·초안을 클릭하며 볼 수 있습니다. 주소로 보기(`llmwiki serve` → http://127.0.0.1:8765/)는 선택입니다.
샘플로 연습하려면: `llmwiki sample` (3편이 `wiki/`에 들어옴). 학생이 입력하는 모든 명령은 [COMMANDS.md](COMMANDS.md), CLI 옵션은 `llmwiki <명령> --help`.

## 5. 승인 창에 대해
- git이 없는 폴더는 처음에 읽기 전용으로 시작할 수 있고, `.agents/`(스킬 폴더)는 쓰기가 보호됩니다. 그래서 첫 쓰기·스킬 만들기에서 승인 창이 뜹니다. 설치 스크립트는 Git이 있으면 `git init`을 해서 이 폴더를 버전 관리 폴더로 만듭니다.
- 새 채팅에서 `llmwiki doctor`는 **승인 요청으로** 실행해 달라고 하세요(`--offline`이면 인터넷 점검은 생략). 샌드박스 안에서는 Zotero(127.0.0.1)·인터넷 접속이 막혀 거짓 WARN이 날 수 있습니다.
- **Claude**: 샌드박스 밖 승인 대신 도구를 쓸 때 권한 확인 창이 뜹니다(**[허용]**). 키트의 `.claude/settings.json`이 `./llmwiki`·`.\llmwiki.cmd` 명령을 미리 허용하고 WebSearch·WebFetch(웹 검색)를 막아 둡니다. 내 컴퓨터에서만 더 허용한 것은 `.claude/settings.local.json`에 저장되고 git에는 올라가지 않습니다.
- 터미널의 `codex exec`로 스킬을 만들 때는 `--add-dir .agents`를 붙이면 `.agents/skills/` 쓰기가 허용됩니다(QA 실측, codex-cli 0.161.0). 앱에서는 승인 창으로 허용합니다.

## 6. 개인 자료와 공개 저장소
- `.gitignore`는 `.venv/`·캐시를 제외합니다. 내 리뷰·PDF까지 GitHub에 올리지 않으려면 `.gitignore` 아래쪽 **"개인 위키 내용 제외"** 블록의 `#`을 지우세요.
- 원문 PDF는 저장소에 넣지 마세요(저작권). 그림 PNG는 "원문 PDF 캡처 · 로컬 연구용"입니다.

## 7. 라이선스
- 이 키트: MIT ([LICENSE](LICENSE)). MIT 라이선스는 이 키트 자체 코드에 적용되고, 외부에서 가져온 부분(Paper Curation에서 고쳐 쓴 위키 화면 코드, D3.js)은 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)에 정리했습니다.
- 위키 화면: Based on Paper Curation by 이제현 (https://github.com/jehyunlee/paper-curation) · 지식 네트워크 그림은 D3.js v7.9.0 (ISC, `tools/llmwiki/site_assets/d3-LICENSE.txt`)을 키트 안에 넣어 인터넷 없이 동작합니다.
- PyMuPDF는 AGPL-3.0(또는 Artifex 상용) 라이선스입니다. 개인 연구용 로컬 사용 기준입니다.
- `examples/sample-wiki/`의 원문 추출물·그림은 CC BY 4.0 논문 3편에서 왔습니다([ATTRIBUTION.md](examples/sample-wiki/ATTRIBUTION.md)).
