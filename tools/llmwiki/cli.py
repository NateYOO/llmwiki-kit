"""llmwiki 명령줄 진입점. 하위 명령 모듈은 필요할 때만 import한다(init은 표준 라이브러리만으로 동작)."""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from . import __version__

HELP_EPILOG = """자주 쓰는 순서:
  llmwiki doctor                          환경 점검
  llmwiki zotero next                     실습 컬렉션에서 최근 추가한 논문 1편을 골라 바로 넣기
  (또는) llmwiki zotero search "키워드" → llmwiki zotero import <KEY> / llmwiki extract "논문.pdf"
  → 에이전트가 review.md 작성 →
  llmwiki meta --refresh <slug>           저자·연도 등 빈 서지 칸만 다시 채우기(서지 사이트가 바빴을 때)
  llmwiki finish <slug>                   related --write + index + log + lint 한 번에 (+ 위키 화면 갱신)
  llmwiki site --open                     브라우저로 내 위키 보기 (site/index.html, (선택) llmwiki serve)
  llmwiki hwpx drafts/초안.md             초안을 한글(HWPX) 파일로 (Kordoc) · 처음 한 번 llmwiki hwpx --install
"""


def _print(obj, as_json: bool = True) -> None:
    if as_json:
        print(json.dumps(obj, ensure_ascii=False, indent=2))
    else:
        print(obj)


def _ws(args):
    from .util import find_workspace
    return find_workspace(args.root)


def _pos_int(v: str) -> int:
    """1 이상 정수 (--top·--limit·--pick)."""
    try:
        n = int(v)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{v}'는 정수가 아닙니다(예: 5)") from None
    if n < 1:
        raise argparse.ArgumentTypeError(f"{n}: 1 이상이어야 합니다")
    return n


def _unit_float(v: str) -> float:
    """0과 1 사이 실수 (--threshold). 빼면 기본값(자동)."""
    try:
        x = float(v)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{v}'는 숫자가 아닙니다(예: 0.3)") from None
    if not 0 < x < 1:
        raise argparse.ArgumentTypeError(f"{v}: 0과 1 사이 값이어야 합니다(기본값을 쓰려면 옵션을 빼세요)")
    return x


_ARGPARSE_KO = [  # (영어 정규식, 한국어) — argparse 기본 오류 문장을 학생용으로 (QA H46②)
    (r"unrecognized arguments: (.*)", r"모르는 옵션이나 값: \1"),
    (r"the following arguments are required: (.*)", r"꼭 필요한 값이 빠졌습니다: \1"),
    (r"argument (\S+): invalid choice: '?([^']*)'? \(choose from (.*)\)", r"\1 에는 '\2'를 쓸 수 없습니다. 가능한 값: \3"),
    (r"argument (\S+): invalid (int|float) value: '([^']*)'", r"\1 값 '\3'는 숫자가 아닙니다"),
    (r"argument (\S+): expected one argument", r"\1 뒤에 값이 하나 있어야 합니다"),
    (r"argument (\S+): (.*)", r"\1: \2"),
]


class KoParser(argparse.ArgumentParser):
    """도움말 제목·오류를 한국어로. 오류는 '[오류] … / 해결: …' 형식, rc 2."""

    def __init__(self, *a, **kw):
        kw.setdefault("formatter_class", argparse.RawDescriptionHelpFormatter)
        super().__init__(*a, **kw)
        self._positionals.title = "위치 인수"
        self._optionals.title = "옵션"
        for act in self._actions:
            if isinstance(act, argparse._HelpAction):
                act.help = "이 도움말을 보고 끝내기"

    def format_usage(self):
        return super().format_usage().replace("usage:", "사용법:", 1)

    def format_help(self):
        return super().format_help().replace("usage:", "사용법:", 1)

    def error(self, message):
        import re
        msg = message
        for pat, ko in _ARGPARSE_KO:
            if re.fullmatch(pat, message, flags=re.S):
                msg = re.sub(pat, ko, message, flags=re.S)
                break
        self.print_usage(sys.stderr)
        self.exit(2, f"[오류] 명령 형식이 맞지 않습니다: {msg}\n  해결: `{self.prog} --help` 로 쓸 수 있는 옵션을 확인하세요.\n")


def build_parser() -> argparse.ArgumentParser:
    p = KoParser(prog="llmwiki", description="LLM 위키 하네스 CLI (Zotero → 마크다운 논문 위키)",
                                epilog=HELP_EPILOG)
    p.add_argument("--root", help="작업 폴더 경로(기본: 현재 폴더에서 위로 AGENTS.md+wiki/ 탐색)")
    p.add_argument("--version", action="version", version=f"llmwiki {__version__}", help="버전 보기")
    sub = p.add_subparsers(dest="cmd", metavar="<명령>")

    s = sub.add_parser("doctor", help="환경 점검 (Python·패키지·폴더·Zotero·네트워크)")
    s.add_argument("--offline", action="store_true", help="네트워크 점검 생략")
    s.add_argument("--json", action="store_true", help="기계용 JSON 출력 (설치 스크립트가 사용)")

    s = sub.add_parser("init", help="기존 연구 폴더에 키트 설치 (기존 파일은 절대 덮어쓰지 않음)")
    s.add_argument("folder", help="설치할 폴더 (없으면 만듦)")
    s.add_argument("--append-agents", action="store_true", help="기존 AGENTS.md가 있으면 끝에 'AGENTS.llmwiki.md를 따르라' 안내 블록만 덧붙임")
    s.add_argument("--no-sample", action="store_true", help="examples/sample-wiki 복사 생략")

    s = sub.add_parser("agent", help="쓰는 에이전트 정하기(codex|claude|auto) + Claude·플러그인용 스킬 사본 맞추기")
    s.add_argument("kind", nargs="?", choices=["codex", "claude", "auto", "sync"],
                   help="codex/claude/auto: llmwiki.yaml의 agent 값을 바꾸고 스킬 사본을 맞춤 · sync: 사본만 맞춤 · 생략: 지금 상태 보기")

    s = sub.add_parser("new", help="(플러그인 방식) 이 폴더를 위키 데이터 폴더로: wiki/·drafts/·projects/·raw/·llmwiki.yaml (덮어쓰지 않음)")
    s.add_argument("folder", nargs="?", default=".", help="위키로 만들 폴더(기본: 지금 폴더)")
    s.add_argument("--agent", default="auto", choices=["claude", "codex", "auto"], help="llmwiki.yaml의 agent 값(기본 auto: 실행한 앱에 맞춤)")
    s.add_argument("--no-sample", action="store_true", help="샘플 논문 3편을 넣지 않음")
    s.add_argument("--no-open", action="store_true", help="위키 화면을 브라우저로 열지 않음")

    s = sub.add_parser("hwpx", help="마크다운 초안 → 한글 HWPX (Kordoc) · --install 로 Kordoc 설치")
    s.add_argument("files", nargs="*", help="변환할 .md 파일들 (같은 이름 .hwpx로 옆에 저장)")
    s.add_argument("--install", action="store_true", help="Kordoc 설치(이미 있으면 그대로, Node.js 필요)")
    s.add_argument("--preset", help="Kordoc 공문서 프리셋(보고서·계획서 등). 기본: 학술 초안(--plain)")
    s.add_argument("--font", default="myeongjo", choices=["myeongjo", "gothic"], help="본문 글꼴 (기본 명조)")
    s.add_argument("-o", "--output", help="출력 경로(파일 1개일 때)")

    sub.add_parser("where", help="(플러그인 방식) 플러그인·스킬·가상환경·공용 실행기 위치 보기")

    s = sub.add_parser("sample", help="복구용 샘플 위키(3편)를 wiki/에 복사 (같은 이름은 건너뜀) · --remove 로 샘플만 빼기")
    s.add_argument("--overwrite", action="store_true", help="같은 slug가 있어도 덮어씀")
    s.add_argument("--remove", action="store_true", help="샘플 논문 3편과 샘플 주제 노트만 빼기(내 논문은 그대로) → 목차·관련 링크·위키 화면 다시 만들기")

    s = sub.add_parser("welcome", help="설치 마지막 단계: 위키가 비어 있으면 샘플 3편 넣기 → 위키 화면 만들기 → 브라우저로 열기")
    s.add_argument("--no-open", action="store_true", help="브라우저를 열지 않음")
    s.add_argument("--json", action="store_true", help="설치 스크립트용 ASCII JSON")

    z = sub.add_parser("zotero", help="Zotero 검색·가져오기 (로컬 API → sqlite 사본 → 외부 CLI)")
    zs = z.add_subparsers(dest="zcmd", metavar="<하위명령>")
    for name, hlp in (("status", "어떤 백엔드로 연결되는지 확인"), ("collections", "컬렉션 목록")):
        x = zs.add_parser(name, help=hlp)
        x.add_argument("--backend", default="auto", choices=["auto", "local_api", "sqlite", "external"])
    x = zs.add_parser("search", help="키워드/컬렉션/태그로 항목 찾기 (PDF 경로 포함)")
    x.add_argument("query", nargs="?", default="", help="제목·저자·연도 키워드, 영어로 (생략 가능)")
    x.add_argument("--collection", default="", help="컬렉션 이름 또는 키 (생략: llmwiki.yaml의 practice_collection)")
    x.add_argument("--all", action="store_true", help="컬렉션 상관없이 라이브러리 전체에서 찾기")
    x.add_argument("--tag", default="")
    x.add_argument("--limit", type=_pos_int, default=20)
    x.add_argument("--no-pdf", action="store_true", help="PDF 경로 조회 생략(빠름)")
    x.add_argument("--everything", action="store_true", help="제목·저자·연도뿐 아니라 초록·메모·전문 색인까지 검색 (qmode=everything)")
    x.add_argument("--backend", default="auto", choices=["auto", "local_api", "sqlite", "external"])
    x = zs.add_parser("next", help="실습 컬렉션에서 최근 추가한 논문(PDF 있고 위키에 없는 것) 1편을 골라 바로 import")
    x.add_argument("--collection", default="", help="컬렉션 이름 또는 키 (생략: llmwiki.yaml의 practice_collection)")
    x.add_argument("--pick", type=_pos_int, default=1, help="N번째 후보를 넣기 (기본 1 = 가장 최근)")
    x.add_argument("--dry-run", action="store_true", help="넣지 않고 무엇을 고를지만 보기")
    x.add_argument("--offline", action="store_true", help="Crossref/arXiv/OpenAlex 보강 생략 (Zotero 서지만 사용)")
    x.add_argument("--backend", default="auto", choices=["auto", "local_api", "sqlite", "external"],
                   help="sqlite = Zotero 데이터 폴더의 zotero.sqlite 사본 (Zotero 로컬 API 없이)")
    x = zs.add_parser("get", help="항목 하나의 서지·PDF 경로")
    x.add_argument("key")
    x.add_argument("--backend", default="auto", choices=["auto", "local_api", "sqlite", "external"])
    x = zs.add_parser("import", help="Zotero 항목의 PDF를 추출해 위키에 넣을 준비 (= extract + Zotero 서지)")
    x.add_argument("key")
    x.add_argument("--slug")
    x.add_argument("--force", action="store_true")
    x.add_argument("--offline", action="store_true", help="Crossref/arXiv/OpenAlex 보강 생략")
    x.add_argument("--backend", default="auto", choices=["auto", "local_api", "sqlite", "external"])

    s = sub.add_parser("extract", help="PDF → wiki/papers/<slug>/ (source.md, meta.json, figures/, tables/, review.md 뼈대)")
    s.add_argument("pdf", help="PDF 경로 (Zotero 없이 직접 지정)")
    s.add_argument("--slug", help="폴더 이름 직접 지정")
    s.add_argument("--force", action="store_true", help="이미 있는 논문도 다시 추출(review.md는 보존)")
    s.add_argument("--offline", action="store_true", help="메타데이터 보강(네트워크) 생략")

    s = sub.add_parser("meta", help="서지(저자·연도 등) 빈 칸만 다시 채우기: llmwiki meta --refresh <slug>")
    s.add_argument("slug")
    s.add_argument("--refresh", action="store_true", help="arXiv·Crossref·OpenAlex로 빈 칸만 다시 채움(있는 값은 그대로)")
    s.add_argument("--offline", action="store_true")

    s = sub.add_parser("related", help="관련 논문 계산 (TF-IDF + BM25 → RRF, 저자·연도 규칙)")
    s.add_argument("--write", action="store_true", help="각 review.md의 '## Related Papers' 자동 블록 갱신")
    s.add_argument("--top", type=_pos_int, help="논문당 후보 수 (기본 5)")
    s.add_argument("--slug", help="이 논문 결과만 출력/갱신")
    s.add_argument("target", nargs="?", help="slug를 주면 그 논문의 이웃(관계·링크·주제·공저자)을 보여 줌: llmwiki related <slug>")
    s.add_argument("--json", action="store_true")

    s = sub.add_parser("search", help="위키 BM25 검색 (인용 꼬리표 포함)")
    s.add_argument("query")
    s.add_argument("--scope", default="wiki", choices=["wiki", "source", "figures", "drafts", "all"],
                   help="wiki=리뷰·주제, source=추출 원문(페이지), figures=그림·표 캡션, drafts=초안")
    s.add_argument("--top", type=_pos_int, default=8)
    s.add_argument("--json", action="store_true")

    s = sub.add_parser("find", help="정확한 문구 찾기 (대소문자·줄바꿈 무시, 페이지 표시)")
    s.add_argument("phrase")
    s.add_argument("--scope", default="all", choices=["all", "source", "wiki", "drafts"])
    s.add_argument("--json", action="store_true")

    s = sub.add_parser("figures", help="그림·표 찾기 (= search --scope figures)")
    s.add_argument("query")
    s.add_argument("--top", type=_pos_int, default=8)
    s.add_argument("--json", action="store_true")

    s = sub.add_parser("lint", help="기계 검사: 스키마·헤딩·깨진 링크·고아·중복 DOI·관련 링크 대칭·그림")
    s.add_argument("--json", action="store_true")
    s.add_argument("--fix", action="store_true", help="안전한 자동 수정: related --write + index 재생성 후 다시 검사")

    s = sub.add_parser("hubs", help="링크가 가장 많은 허브 논문 + 연결 덩어리(네트워크를 질문거리로)")
    s.add_argument("--top", type=_pos_int, default=10)
    s.add_argument("--json", action="store_true")

    s = sub.add_parser("clusters", help="주제 탐색용 군집(TF-IDF 평균연결) + 대표 단어 + 군집 간 유사도·링크 수")
    s.add_argument("--threshold", type=_unit_float, help="병합 기준 코사인, 0과 1 사이(기본: 자동)")
    s.add_argument("--json", action="store_true")

    s = sub.add_parser("sections", help="여러 리뷰에서 같은 섹션만 모으기 (예: --name limitation,gap)")
    s.add_argument("--name", required=True, help="쉼표로 구분: essence,motivation,known,gap,why,approach,achievement,how,originality,limitation,evaluation,verdict,related")
    s.add_argument("--slugs", default="", help="쉼표로 구분한 slug만 (기본: 전체)")
    s.add_argument("--category", default="", help="category에 이 글자가 들어간 논문만")
    s.add_argument("--out", help="drafts/ 안에 markdown으로 저장 (예: drafts/limitations-raw.md)")
    s.add_argument("--force", action="store_true", help="--out 파일이 있어도 덮어씀")
    s.add_argument("--json", action="store_true")

    sub.add_parser("index", help="wiki/index.md 자동 블록 재생성 (카테고리별)")

    s = sub.add_parser("finish", help="넣기 마무리 한 번에: related --write → index → log → lint (이 논문 문제만 따로)")
    s.add_argument("slug")
    s.add_argument("--op", default="ingest", choices=["ingest", "fix", "synthesize"], help="log 종류 (기본 ingest)")
    s.add_argument("--note", default="", help="log에 덧붙일 한 줄")
    s.add_argument("--json", action="store_true")

    s = sub.add_parser("log", help="wiki/log.md에 한 줄 추가: ## [날짜] 종류 | 제목")
    s.add_argument("op", choices=["ingest", "query", "lint", "draft", "synthesize", "related", "setup", "fix"])
    s.add_argument("title")
    s.add_argument("--note", action="append", default=[], help="세부 bullet (여러 번 가능)")

    s = sub.add_parser("site", help="위키 화면 만들기: wiki/·drafts/ → site/index.html (파일로 바로 열기, 검색·필터·복사 버튼)")
    s.add_argument("--open", action="store_true", help="만든 뒤 site/index.html을 브라우저로 열기")
    s.add_argument("--json", action="store_true")

    s = sub.add_parser("serve", help="(선택) 위키 화면을 주소로 보기: site/를 http://127.0.0.1:8765/ 로 (백그라운드, 이미 켜져 있으면 재사용)")
    s.add_argument("--port", type=_pos_int, default=8765, help="시작 포트 (사용 중이면 다음 포트, 기본 8765)")
    s.add_argument("--no-open", action="store_true", help="브라우저를 자동으로 열지 않음")
    s.add_argument("--stop", action="store_true", help="위키 화면 끄기")
    s.add_argument("--status", action="store_true", help="켜져 있는지와 주소만 보기")
    return p


def _print_results(rows, as_json):
    if as_json:
        _print(rows)
        return
    if not rows:
        print("결과 없음. 다른 단어(영어 원어/한국어)로 다시 찾거나 --scope all 을 써 보세요.")
    for r in rows:
        meta = f"  ({r['kind']}, score {r['score']})" if "score" in r else ""
        print(f"- {r.get('cite', '')}{meta}  {r['path']}")
        if r.get("image"):
            print(f"    이미지: {r['image']}" + (" | 표 숫자는 이 PNG를 열어 확인" if r.get("kind") == "table" else ""))
        print(f"    {r.get('snippet') or r.get('context', '')}")


def main(argv: list[str] | None = None) -> int:
    """학생 입력 오류는 Traceback 대신 '[오류] … / 해결: …'로 (QA H38). LLMWIKI_DEBUG=1이면 Traceback도 출력."""
    import os
    from .console import setup_console
    from .util import UserError
    from .zotero import ZoteroUnavailable
    setup_console()
    parser = build_parser()
    args = parser.parse_args(argv)
    debug = os.environ.get("LLMWIKI_DEBUG") == "1"
    try:
        return _dispatch(args, parser)
    except KeyboardInterrupt:
        print("\n[중단] 사용자가 멈췄습니다.", file=sys.stderr)
        return 130
    except SystemExit as e:  # 안내 문장을 담은 SystemExit → 같은 '[오류]' 형식
        if isinstance(e.code, str):
            print(f"[오류] {e.code}", file=sys.stderr)
            return 2
        raise
    except (UserError, ZoteroUnavailable) as e:
        if debug:
            raise
        print(f"[오류] {e}", file=sys.stderr)
        return 2
    except (FileNotFoundError, NotADirectoryError, PermissionError, IsADirectoryError) as e:
        if debug:
            raise
        what = {"FileNotFoundError": "파일이나 폴더를 찾지 못했습니다", "NotADirectoryError": "폴더가 아닙니다",
                "PermissionError": "권한이 없어 읽거나 쓸 수 없습니다", "IsADirectoryError": "파일이 아니라 폴더입니다"}[type(e).__name__]
        print(f"[오류] {what}: {e.filename or e}\n  해결: 경로를 확인하세요(따옴표로 감싸기). 권한 문제면 OneDrive·보호 폴더 밖(C:\\llmwiki, ~/llmwiki)에서 실행하세요.",
              file=sys.stderr)
        return 2
    except Exception as e:  # noqa: BLE001 — 학생 화면에 Traceback 대신 한 줄
        if debug:
            raise
        print(f"[오류] 예상하지 못한 문제: {type(e).__name__}: {e}\n"
              f"  해결: 같은 명령을 한 번 더 실행해 보고, 반복되면 이 화면을 강사에게 보여 주세요."
              f" (자세한 내용: LLMWIKI_DEBUG=1 로 실행)", file=sys.stderr)
        return 1


def _dispatch(args: argparse.Namespace, parser: argparse.ArgumentParser) -> int:
    if not args.cmd:
        parser.print_help()
        return 0

    if args.cmd == "init":
        from .scaffold import init
        res = init(Path(args.folder), append_agents=args.append_agents, with_sample=not args.no_sample)
        notes = res.pop("notes", [])
        _print(res)
        for n in notes:
            print("\n[안내] " + n)
        return 0

    if args.cmd == "new":
        from .scaffold import new_workspace
        from .util import find_workspace
        res = new_workspace(Path(args.folder), agent=args.agent)
        if res["status"] != "ok":
            print(res["message"])
            return 2
        existed = "llmwiki.yaml" in res["skipped_existing"]
        print(("이미 위키 폴더예요 — 빠진 것만 채우고 규칙 파일을 맞췄어요 ✅ " if existed else "위키 폴더를 만들었어요 ✅ ") + res["target"])
        print(f"  새로 만든 것 {len(res['created'])}개" + (f" · 이미 있어서 그대로 둔 것: {', '.join(res['skipped_existing'])}" if res["skipped_existing"] else ""))
        words = {"created": "만듦", "updated": "새 규칙으로 맞춤", "same": "최신", "side": "원래 파일이 있어 옆에 *.llmwiki.md로 둠"}
        print("  규칙 파일: " + " · ".join(f"{k} {words[v]}" for k, v in res["rules"].items()))
        if "side" in res["rules"].values():
            print("  ※ 원래 있던 AGENTS.md/CLAUDE.md는 그대로 뒀어요. 키트 규칙을 쓰려면 *.llmwiki.md 내용을 원래 파일 끝에 붙여 넣으세요.")
        ws = find_workspace(res["target"])
        if existed:   # 규칙 갱신용으로 다시 부른 경우: 샘플을 다시 넣지 않는다
            return 0
        if args.no_sample:
            from .site import build
            print(f"위키 화면: {build(ws)['file_url']}")
            return 0
        return _welcome(ws, argparse.Namespace(no_open=args.no_open, json=False))

    if args.cmd == "hwpx":
        return _hwpx(args)

    if args.cmd == "where":
        kit = Path(__file__).resolve().parents[2]
        home = Path.home() / ".llmwiki"
        print(f"플러그인(키트) 폴더   {kit}")
        print(f"스킬 (Claude)         {kit / 'skills'}")
        print(f"스킬 (Codex)          {kit / 'codex-skills'}")
        print(f"스킬 원본(폴더 방식)  {kit / '.agents' / 'skills'}")
        print(f"규칙서 원본           {kit / 'AGENTS.md'}")
        print(f"가상환경              {os.environ.get('LLMWIKI_VENV') or home / 'venv'}")
        print(f"공용 실행기           {home / 'bin' / ('llmwiki.cmd' if os.name == 'nt' else 'llmwiki')}")
        return 0

    if args.cmd == "doctor":
        from .doctor import run
        try:
            ws = _ws(args)
        except SystemExit:
            ws = None
        return run(ws, offline=args.offline, as_json=args.json)

    ws = _ws(args)

    if args.cmd == "agent":
        return _agent(ws, args)

    if args.cmd == "sample" and args.remove:
        from . import related
        from .scaffold import remove_sample
        from .site import try_rebuild
        from .wikiops import append_log, write_index
        res = remove_sample(ws.root)
        related.write(ws, related.compute(ws))
        write_index(ws)
        if res["removed"]:
            append_log(ws, "setup", "샘플 위키 제거", [f"뺌: {', '.join(res['removed'])}"])
        msg = try_rebuild(ws)
        print(f"샘플 논문을 뺐어요 ✅ {len([r for r in res['removed'] if r.startswith('papers/')])}편 (내 논문은 그대로)" if res["removed"]
              else "뺄 샘플 논문이 없어요(이미 빠져 있음).")
        for k in res["kept"]:
            print(f"  남김: {k}")
        if res.get("unlinked"):
            print(f"내 글에서 샘플 논문으로 가던 링크 {res['unlinked']}곳을 글자만 남기고 풀었어요(깨진 링크 방지): {', '.join(res['unlinked_files'])}")
        try:
            from . import agentkit
            from . import lint as _lint
            sm = _lint.summarize(_lint.run(ws))
            print(f"위키 점검(lint): ERROR {sm['errors']} · WARN {sm['warnings']}" + (" ✅" if not sm["errors"] else f" → {agentkit.name(ws.config)}에게 「점검해 줘」라고 말해 고치세요"))
        except Exception as e:  # noqa: BLE001
            print(f"위키 점검(lint)을 못 돌렸어요: {e}")
        if msg:
            print(f"위키 화면: {msg}")
        print("다시 넣으려면: llmwiki sample")
        return 0

    if args.cmd == "welcome":
        return _welcome(ws, args)

    if args.cmd == "sample":
        from .scaffold import restore_sample
        from .wikiops import append_log, write_index
        res = restore_sample(ws.root, overwrite=args.overwrite)
        if res["copied"]:
            from . import related
            related.write(ws, related.compute(ws))  # 내 논문과 샘플 논문 사이 관련 링크도 다시 계산
        write_index(ws)
        if res["copied"]:
            append_log(ws, "setup", "샘플 위키 복원", [f"복사: {', '.join(res['copied'])}"])
        _print(res)
        return 0

    if args.cmd == "zotero":
        from .zotero import ZoteroUnavailable, open_backend
        if not args.zcmd:
            parser.parse_args(["zotero", "--help"])
        try:
            backend, tried = open_backend(ws.config, args.backend)
        except ZoteroUnavailable as e:
            print(f"[오류] {e}", file=sys.stderr)
            return 2
        if args.zcmd == "status":
            _print({"backend": backend.name, "status": backend.status(), "fallback_log": tried})
        elif args.zcmd == "collections":
            _print(backend.collections())
        elif args.zcmd == "search":
            from .zotero import normalize_item, resolve_collection
            coll, note = args.collection, ""
            if not args.all and not coll:
                try:
                    coll, note = resolve_collection(backend, ws.config, "")
                except ZoteroUnavailable:
                    coll, note = "", "설정의 실습 컬렉션을 정할 수 없어 라이브러리 전체에서 찾았습니다(llmwiki zotero collections로 확인)."
            rows = [normalize_item(r) for r in backend.search(args.query, coll, args.tag, args.limit,
                                                              with_pdf=not args.no_pdf, everything=args.everything)]
            for r in rows:
                r["abstract"] = (r.get("abstract") or "")[:300]
            out = {"backend": backend.name, "count": len(rows), "items": rows}
            if note:
                out["note"] = note
            if not rows and args.query:
                import re as _re
                hint = "0건입니다. Zotero 검색은 글자를 그대로 비교합니다."
                if _re.search(r"[\uac00-\ud7a3]", args.query):
                    hint += " 한국어 키워드로는 영어 논문이 나오지 않습니다 → 영어 단어로 바꿔 다시 검색하세요(예: 튜터링 → tutoring)."
                if not args.everything:
                    hint += " 초록·메모까지 찾으려면 --everything 을 붙이세요."
                out["hint"] = hint
            _print(out)
        elif args.zcmd == "next":
            from .zotnext import run as znext
            res = znext(ws, backend, collection=args.collection, pick=max(1, args.pick), offline=args.offline, dry_run=args.dry_run)
            _print(res)
            if res["status"] == "none":
                print(res["message"])
                return 3
            if res["status"] in ("ok", "duplicate"):
                p, ir = res["picked"], res.get("import_result") or {}
                title, year = ir.get("title") or p["title"], ir.get("year") or p["year"]
                author = (ir.get("authors") or [p["first_author"]])[0] or "저자 미상"
                tag = " [Zotero 단독 PDF → 서지는 PDF에서 찾음, 제목 확인 필요]" if p.get("standalone_pdf") else ""
                print(f"고른 논문: {title} ({year}, {author}) → wiki/papers/{res.get('slug', '')}/{tag}")
                if ir.get("notice"):
                    print(ir["notice"])
                if res["other_candidates"]:
                    print("다른 후보: " + " · ".join(f"[{c['pick']}] {c['title'][:50]}" for c in res["other_candidates"]))
            return 0 if res["status"] in ("ok", "duplicate", "dry-run") else 1
        elif args.zcmd == "get":
            from .zotero import normalize_item
            _print(normalize_item(backend.get(args.key)))
        elif args.zcmd == "import":
            from .ingest import extract_to_wiki
            from .zotero import ingest_seed, normalize_item
            item = normalize_item(backend.get(args.key))
            if not item.get("pdf"):
                print(f"이 항목에 로컬 PDF가 없습니다(키 {args.key}). Zotero에서 PDF를 첨부하거나 `llmwiki extract <PDF>`를 쓰세요.", file=sys.stderr)
                return 2
            res = extract_to_wiki(ws, Path(item["pdf"]), seed=ingest_seed(item), slug=args.slug, force=args.force,
                                  network=False if args.offline else None)
            res["zotero_backend"] = backend.name
            if res.get("notice"):
                print(res["notice"], file=sys.stderr)
            _print(res)
        return 0

    if args.cmd == "meta":
        from .ingest import refresh_meta
        res = refresh_meta(ws, args.slug, network=not args.offline)
        print(res["message"], file=sys.stderr)
        _print(res)
        return 0

    if args.cmd == "extract":
        from .ingest import extract_to_wiki
        res = extract_to_wiki(ws, Path(args.pdf), slug=args.slug, force=args.force, network=False if args.offline else None)
        if res.get("notice"):
            print(res["notice"], file=sys.stderr)
        _print(res)
        return 0 if res["status"] in ("ok", "duplicate") else 1

    if args.cmd == "related" and args.target and not args.write:
        from .network import neighbors
        res = neighbors(ws, args.target)
        if args.json:
            _print(res)
        else:
            print(f"{res['slug']} — {res['title']}\n이웃 {len(res['neighbors'])}편:")
            for r in res["neighbors"]:
                extra = " · ".join(x for x in [
                    f"관계 {r['relation']}" if r["relation"] else "",
                    ("링크 " + ",".join(r["links"])) if r["links"] else "링크 없음(후보만)",
                    ("주제 " + ",".join(r["shared_topics"])) if r["shared_topics"] else "",
                    ("공저자 " + ",".join(r["shared_authors"])) if r["shared_authors"] else "",
                    r["auto_reason"]] if x)
                print(f"  - {r['slug']} ({r['year']}) {extra}  {r['cite']}")
            print("\n" + res["hint"])
        return 0

    if args.cmd == "related":
        from . import related
        if args.target and not args.slug:
            args.slug = args.target
        res = related.compute(ws, top_k=args.top)
        if args.slug and args.slug not in res and not (ws.papers / args.slug).is_dir():
            raise SystemExit(f"논문 slug를 찾지 못했습니다: {args.slug} (wiki/papers/ 아래 폴더 이름)")
        if args.slug:
            res_view = {args.slug: res.get(args.slug, [])}
        else:
            res_view = res
        if args.write:
            changed = related.write(ws, res, only=args.slug)
            print(f"갱신한 review.md: {len(changed)}개 {changed}  (wiki/related.json 저장)")
        if args.json or not args.write:
            if args.json:
                _print(res_view)
            else:
                for slug, rows in res_view.items():
                    print(f"\n{slug}")
                    for r in rows:
                        print(f"  - [{r['relation']}] {r['slug']} — {r['reason']}")
        return 0

    if args.cmd in ("search", "figures"):
        from .search import search
        scope = "figures" if args.cmd == "figures" else args.scope
        _print_results(search(ws, args.query, scope=scope, top=args.top), args.json)
        return 0

    if args.cmd == "find":
        from .search import find_phrase
        _print_results(find_phrase(ws, args.phrase, scope=args.scope), args.json)
        return 0

    if args.cmd == "hubs":
        from .network import hubs
        res = hubs(ws, args.top)
        if args.json:
            _print(res)
        else:
            print(f"허브 논문 (연결된 논문 수 순, 전체 링크 {res['edges']}개)")
            for i, r in enumerate(res["hubs"], 1):
                print(f"  {i}. {r['slug']} ({r['year']}) — 연결 {r['degree']}편 · 근거 링크 {r['agent_links']} · 들어옴 {r['in']}/나감 {r['out']}"
                      + (f" · 주제 {','.join(r['topics'])}" if r["topics"] else "") + f"  {r['cite']}")
            print(f"\n연결 덩어리 {len(res['components'])}개:")
            for i, c in enumerate(res["components"], 1):
                print(f"  덩어리 {i} ({len(c)}편): {', '.join(c)}")
            print("\n" + res["hint"])
        return 0

    if args.cmd == "clusters":
        from . import related
        from .network import links_between
        if args.threshold is not None and not 0 < args.threshold < 1:  # None = 자동 (QA H44: 회귀 수정)
            raise SystemExit("--threshold 는 0과 1 사이 값입니다(기본값을 쓰려면 빼세요).")
        res = related.clusters(ws, args.threshold)
        lb = links_between(ws, [[p["slug"] for p in c["papers"]] for c in res["clusters"]])
        for x in res["cross_links"]:
            m = next((y for y in lb if {y["a"], y["b"]} == {x["a"], x["b"]}), None)
            x["links"] = m["links"] if m else 0
            x["agent_links"] = m["agent_links"] if m else 0
        if args.json:
            _print(res)
        else:
            print(f"군집 기준 코사인: {res['threshold']}")
            for c in res["clusters"]:
                print(f"\n[군집 {c['cluster']}] {c['size']}편 · 대표 단어: {', '.join(c['top_terms'])} · category: {', '.join(c['categories'])}")
                for p in c["papers"]:
                    print(f"  - {p['slug']} ({p['year']})")
            if res["cross_links"]:
                print("\n군집 간 유사도·링크 수 (유사도 낮고 링크 0 = 아직 함께 연구되지 않은 조합 후보):")
                for x in res["cross_links"]:
                    print(f"  군집 {x['a']} × 군집 {x['b']}: 유사도 {x['similarity']} · 링크 {x['links']} (근거 링크 {x['agent_links']})")
        return 0

    if args.cmd == "sections":
        from . import sections
        names = [n.strip().lower() for n in args.name.split(",") if n.strip()]
        slugs = [x.strip() for x in args.slugs.split(",") if x.strip()] or None
        rows = sections.extract(ws, names, slugs, args.category)
        if args.json:
            _print(rows)
            return 0
        md = sections.to_markdown(rows, names)
        if args.out:
            print(f"저장: {sections.write_out(ws, args.out, md, args.force)} ({len(rows)}편)")
        else:
            print(md)
        return 0

    if args.cmd == "finish":
        from .finish import run as finish
        res = finish(ws, args.slug, op=args.op, note=args.note)
        if args.json:
            _print(res)
        else:
            for st in res["steps"]:
                print(f"[{'SKIP' if st.get('skipped') else 'OK' if st['rc'] == 0 else 'FAIL'}] {st['step']:<16} rc={st['rc']}  {st['detail']}")
            for i in res["paper_issues"]:
                print(f"  [{i['level']}] {i['code']:<14} {i['path']}  {i['msg']}")
            if res["other_papers_errors"]:
                print(f"  (참고: 다른 논문의 ERROR {res['other_papers_errors']}개 — llmwiki lint 로 확인)")
            site_st = next((x for x in res["steps"] if x["step"] == "site"), None)
            if site_st and not site_st.get("skipped"):
                from .site import site_dir
                print(f"위키 화면 파일: {(site_dir(ws) / 'index.html').resolve()}")
        print(res["result"])
        print(res["last_line"])
        return 0 if res["ok"] else 1

    if args.cmd == "index":
        from .wikiops import write_index
        print(f"갱신: {ws.rel(write_index(ws))}")
        return 0

    if args.cmd == "log":
        from .wikiops import append_log
        print(append_log(ws, args.op, args.title, args.note))
        from .site import try_rebuild
        msg = try_rebuild(ws)  # 위키 화면을 쓰고 있으면(site/ 있음) 가볍게 다시 만든다 — 실패해도 log는 성공
        if msg:
            print(f"(위키 화면: {msg})")
        return 0

    if args.cmd == "lint":
        from . import lint
        if args.fix:
            from . import related
            from .wikiops import write_index
            related.write(ws, related.compute(ws))
            write_index(ws)
        issues = lint.run(ws)
        summ = lint.summarize(issues)
        if args.json:
            _print({"summary": summ, "issues": [i.as_dict() for i in issues]})
        else:
            for i in sorted(issues, key=lambda i: ({"ERROR": 0, "WARN": 1}.get(i.level, 2), i.path)):
                print(f"[{i.level}] {i.code:<14} {i.path}  {i.msg}")
            print(f"\n요약: ERROR {summ['errors']} · WARN {summ['warnings']}" + ("  ✅ 기계 검사 통과" if not summ["errors"] else ""))
        return 1 if summ["errors"] else 0

    if args.cmd == "site":
        from .site import build, summary_lines
        res = build(ws)
        if args.json:
            _print(res)
        else:
            print("\n".join(summary_lines(res)))
        if args.open:
            from .site import open_in_browser, site_dir
            if open_in_browser(res["file_url"], site_dir(ws) / "index.html"):
                print("브라우저로 열었어요. 안 열리면 위 file:// 주소를 브라우저 주소창에 붙여넣으세요.")
            else:
                print("브라우저를 자동으로 열지 못했어요. 위 file:// 주소를 브라우저 주소창에 붙여넣으세요.")
        print("RESULT: OK")
        print(f"FILE: {res['file_url']}")
        return 0

    if args.cmd == "serve":
        return _serve(ws, args)

    parser.print_help()
    return 0


def _hwpx(args) -> int:
    from . import hwpx
    if args.install:
        r = hwpx.install()
        if r["ok"]:
            print(f"Kordoc {'이미 있어요' if r['already'] else '설치했어요'} ✅ {r.get('version', '')} · {r['exe']}")
        else:
            print(f"Kordoc을 설치하지 못했어요 ❌ {r['reason']}")
            print(f"  해결: {r['hint']}")
            print("  (HWPX만 안 될 뿐, 위키·초안(.md)은 그대로 쓸 수 있어요)")
        if not args.files:
            print("RESULT: OK" if r["ok"] else "RESULT: FAIL")
            return 0 if r["ok"] else 1
    if not args.files:
        exe = hwpx.find()
        print(f"Kordoc: {exe} {hwpx.version(exe)}" if exe else "Kordoc 없음 → llmwiki hwpx --install")
        return 0 if exe else 1
    bad = 0
    for f in args.files:
        out = Path(args.output) if (args.output and len(args.files) == 1) else None
        r = hwpx.convert(Path(f), out, preset=args.preset, font=args.font)
        if r["ok"]:
            print(f"한글 파일을 만들었어요 ✅ {r['hwpx']}")
            print(f"HWPX: {r['hwpx']}")
        else:
            bad += 1
            print(f"한글 파일을 만들지 못했어요 ❌ {r['md']} — {r['reason']}")
            if r["hint"]:
                print("  " + r["hint"])
    print("RESULT: OK" if not bad else "RESULT: FAIL")
    return 0 if not bad else 1


def _welcome(ws, args) -> int:
    """설치 마지막 단계(설치 스크립트가 doctor 통과 뒤 같은 승인 안에서 부름). 실패해도 설치를 실패로 만들지 않는다."""
    from .scaffold import read_sample_marker
    from .site import build, open_in_browser
    out = {"sample": "skipped", "papers": len(ws.paper_slugs()), "file_url": "", "index_path": "", "opened": False, "error": ""}
    try:
        if not ws.paper_slugs() and not read_sample_marker(ws.root).get("removed"):
            from . import related
            from .scaffold import restore_sample
            from .wikiops import append_log, write_index
            res = restore_sample(ws.root)
            if res["copied"]:
                related.write(ws, related.compute(ws))
                write_index(ws)
                append_log(ws, "setup", "샘플 위키(3편) 넣기 — 설치 마지막 단계", [f"복사: {', '.join(res['copied'])}"])
                out["sample"] = "added"
        r = build(ws)
        out.update(papers=r["papers"], file_url=r["file_url"], index_path=str((ws.root / "site" / "index.html").resolve()))
        if not args.no_open:
            out["opened"] = open_in_browser(r["file_url"], ws.root / "site" / "index.html")
    except Exception as e:  # noqa: BLE001
        out["error"] = f"{type(e).__name__}: {e}"
    if args.json:
        print(json.dumps(out, ensure_ascii=True))
        return 0
    if out["error"]:
        print(f"위키 화면을 만들지 못했어요(설치는 끝남): {out['error']} → 새 채팅에서 「위키 화면 열어 줘」")
        return 0
    if out["sample"] == "added":
        print("샘플 논문 3편을 넣었어요(나중에 「샘플 논문 빼 줘」로 뺄 수 있어요).")
    print(f"위키 화면: {out['file_url']}")
    if out.get("index_path"):
        print(f"  (폴더 경로: {out['index_path']})")
    print("브라우저로 열었어요." if out["opened"] else "이 주소를 브라우저 주소창에 붙여넣어 여세요.")
    return 0


def _agent(ws, args) -> int:
    from . import agentkit
    root = ws.root
    if args.kind in ("codex", "claude", "auto"):
        agentkit.set_agent(root, args.kind)
        ws.config["agent"] = args.kind
        print(f"llmwiki.yaml의 agent를 {args.kind}(으)로 바꿨어요 → 화면 버튼·안내는 「{agentkit.name(ws.config)}」, 스킬 호출은 `{agentkit.call('wiki-query', ws.config)}`")
    if args.kind in ("claude", "auto", "sync") or (args.kind is None and (root / "CLAUDE.md").exists()):
        if args.kind is None:
            stale = agentkit.stale_skills(root)
            print(("Claude·플러그인용 스킬 사본 최신 ✅" if not stale
                   else f"Claude용 스킬 사본이 원본(.agents/skills)과 달라요 {len(stale)}개 → llmwiki agent sync"))
        else:
            changed = agentkit.sync_skills(root)
            print(f"Claude·플러그인용 스킬 사본을 맞췄어요: {len(changed)}개 바꿈" if changed else "Claude·플러그인용 스킬 사본 이미 최신 ✅")
    if args.kind is None:
        print(f"지금 에이전트: {agentkit.name(ws.config)} (llmwiki.yaml agent: {ws.config.get('agent', 'auto')}) · 스킬 호출 예: {agentkit.call('wiki-ingest', ws.config)} 최근 1편")
    if args.kind in ("codex", "claude", "auto") and (ws.root / "site" / "index.html").exists():
        from .site import try_rebuild
        msg = try_rebuild(ws)
        if msg:
            print(f"위키 화면도 다시 만들었어요: {msg}")
    return 0


def _serve(ws, args) -> int:
    from . import serve
    from .site import site_dir
    index = site_dir(ws) / "index.html"
    file_url = index.resolve().as_uri()
    from . import agentkit
    an = agentkit.name(ws.config)
    restart_tip = f"컴퓨터를 껐다 켜거나 {an} 앱을 닫으면 주소 서버가 꺼질 수 있어요 → {an}에게 「이 폴더에서 위키 화면 다시 켜 줘」라고 말하세요(파일로 여는 화면은 언제나 됩니다)."
    if args.stop:
        r = serve.stop(ws.root)
        if not r["was_running"]:
            print("위키 화면은 이미 꺼져 있어요.")
        elif r["ok"]:
            print(f"위키 화면을 껐어요 (포트 {r['port']}).")
        else:
            print(f"위키 화면을 끄지 못했어요 (포트 {r['port']}). 컴퓨터를 다시 켜면 꺼집니다.")
        print("RESULT: OK" if r["ok"] else "RESULT: FAIL")
        return 0 if r["ok"] else 1
    if args.status:
        cur = serve.running(ws.root)
        if cur:
            print(f"위키 화면 켜져 있음 ✅  {cur['url']}")
            print(f"URL: {cur['url']}")
        else:
            print("주소 서버 꺼져 있음(선택 기능) — 파일로 보기: " + file_url + " · 다시 켜기: 「이 폴더에서 위키 화면 다시 켜 줘」 또는 llmwiki serve")
            print("URL: (없음)")
        return 0
    if not index.exists():
        from .site import build
        r = build(ws)
        print(f"화면 파일이 없어 먼저 만들었어요 (논문 {r['papers']}편 → site/index.html)")
    res = serve.start(ws.root, args.port)
    if not res["ok"]:
        print(f"위키 화면 서버를 켜지 못했어요 ❌ {res['reason']}")
        print(f"대신 이 파일을 브라우저로 여세요(검색·링크 모두 동작): {file_url}")
        print("RESULT: FAIL")
        return 1
    url = res["url"]
    print(f"위키 화면이 {'이미 켜져 있어요' if res['reused'] else '켜졌어요'} ✅  {url}")
    if res["port"] != args.port and not res["reused"]:
        print(f"(포트 {args.port}는 다른 프로그램이 쓰고 있어서 {res['port']}번으로 열었어요)")
    print(f"주소가 안 열리면 이 파일을 브라우저로 여세요(기본 방법): {file_url}")
    print(f"끄기: llmwiki serve --stop · {restart_tip}")
    if not args.no_open:
        from .site import open_in_browser
        open_in_browser(url)
    print("RESULT: OK")
    print(f"URL: {url}")
    return 0
