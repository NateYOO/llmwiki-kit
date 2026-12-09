#!/bin/sh
# llmwiki — 플러그인 설치 뒤 한 번에 마무리 (Claude 데스크톱 앱 · Claude Code, macOS·Linux·Windows Git Bash)
#   사용:  sh "<플러그인 설치 경로>/setup/plugin-install.sh"      (위키로 쓸 폴더에서 실행)
#   하는 일: ① Python 가상환경 준비(llmwiki setup, 처음 1~3분, 인터넷) + 한글 변환기 Kordoc 설치  ② 폴더 점검
#            ③ 이 폴더를 위키 폴더로(llmwiki new: wiki/·drafts/·규칙 파일·샘플 3편·위키 화면)  ④ 점검(doctor --offline)
#   마지막 줄: RESULT: OK | RESULT: FOLDER(폴더만 바꾸면 됨) | RESULT: FAIL  — 에이전트는 그 위의 AGENT: 줄대로 한다.
P="$(cd "$(dirname "$0")/.." && pwd)"
L="$P/bin/llmwiki"
say() { printf '%s\n' "$*"; }

say "[1/3] 프로그램 준비 (처음 한 번 1~3분)…"
if ! sh "$L" setup; then
  say "AGENT: Show the lines above that start with '해결' or '[llmwiki]' to the user word for word, then STOP."
  say "RESULT: FAIL"
  exit 1
fi

say "[1/3] 한글(HWPX) 변환기 Kordoc 설치…"
sh "$L" hwpx --install || say "(Kordoc은 나중에 「llmwiki hwpx --install 실행해 줘」로 설치할 수 있어요 — 위키·초안(.md)은 그대로 됩니다)"

here="$(pwd -P)"
home="$(cd "$HOME" 2>/dev/null && pwd -P)"
bad=""
case "$here" in
  "$home"|"$home/Desktop"|"$home/Documents"|"$home/Downloads"|"$home/바탕 화면"|"$home/문서"|"$home/다운로드") bad="홈·바탕 화면·문서·다운로드 폴더 자체" ;;
  /|/[a-zA-Z]|[a-zA-Z]:/|[a-zA-Z]:) bad="드라이브 최상위" ;;
  *OneDrive*|*iCloud*|*"Mobile Documents"*|*"Google Drive"*|*GoogleDrive*|*Dropbox*) bad="동기화 폴더(OneDrive·iCloud·Google Drive·Dropbox) 안" ;;
esac
[ -f "$here/.claude-plugin/plugin.json" ] && bad="키트(플러그인) 저장소 폴더"

if [ -n "$bad" ]; then
  say "[2/3] 프로그램은 준비됐어요 ✅ — 그런데 지금 폴더($here)는 $bad 라서 위키를 만들지 않았어요."
  say "AGENT: Tell the user in Korean: '프로그램 설치는 끝났어요 ✅. 위키는 빈 폴더에 만들어야 해요: C:\\llmwiki (맥: ~/llmwiki) 같은 새 폴더를 만들어 Claude에서 그 폴더를 열고 새 세션에서 /llmwiki:wiki-setup 이라고 보내세요(1분이면 끝나요).' Then STOP."
  say "RESULT: FOLDER"
  exit 0
fi

say "[2/3] 이 폴더를 위키로 만들어요: $here"
if ! sh "$L" new; then
  say "AGENT: Show the error lines above to the user word for word, then STOP."
  say "RESULT: FAIL"
  exit 1
fi

say "[3/3] 점검…"
sh "$L" doctor --offline
rc=$?
if [ $rc -ne 0 ]; then
  say "AGENT: Read the FAIL lines above to the user word for word, then STOP."
  say "RESULT: FAIL"
  exit 1
fi
say "AGENT: Tell the user in Korean, in this order: (1) the '설치 완료' line above word for word; (2) the '위키 화면: file:///…' line above word for word and '브라우저에 샘플 논문 3편이 보이면 성공이에요.'; (3) '이제 새 세션을 열어 주세요(왼쪽 위 + 새 세션, 같은 폴더). 새 세션에서 / 를 치면 llmwiki 스킬 5개(wiki-ingest · wiki-query · wiki-synthesize · wiki-view · wiki-setup)가 보여요. 논문 넣기: /llmwiki:wiki-ingest <PDF 경로> (Zotero가 있으면 /llmwiki:wiki-ingest 최근 1편) · 질문: /llmwiki:wiki-query <질문> · 자료 만들기(.md + 한글 .hwpx): /llmwiki:wiki-synthesize 원하는 자료 · 위키 화면: /llmwiki:wiki-view'; (4) 'Zotero는 선택이에요. 쓰려면 Zotero 설정 → 고급 → 기타 → Allow other applications on this computer to communicate with Zotero 를 체크하세요.' Then STOP."
say "RESULT: OK"
