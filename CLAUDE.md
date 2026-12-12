# CLAUDE.md — 스튜디오 새턴 네이버 블로그 자동 업로드 가이드 (Windows)

이 리포지토리는 피클(코코)이 매일 오전 9시 30분(KST)에 생성·푸시하는 **스튜디오 새턴** 네이버 블로그 글(`posts/YYYY-MM-DD/`)을 받아서, 치순님 PC의 네이버 로그인 세션으로 네이버 블로그에 업로드하는 공간입니다.

## 폴더 구조
- `posts/YYYY-MM-DD/meta.json` — 제목, 태그 목록
- `posts/YYYY-MM-DD/post.html` — 운영자 시점의 일반 블로그 스타일 본문 HTML (`<img>` 위치 그대로 본문 중간에 삽입됨)
- `images/` — 스튜디오 새턴 홈페이지(`https://cueration.com/saturn/`) 캡처 이미지
- `scripts/upload_naver_blog.py` — Playwright 기반 네이버 블로그 업로더 (`.naver-profile/`에 로그인 세션 유지, HTML 서식 클립보드 붙여넣기 + 본문 중간 이미지 삽입 지원)

## Claude Code 작업 절차
사용자가 "오늘 블로그 올려줘" 또는 업로드를 요청하면 다음 순서로 실행하세요:
1. `git pull` 로 최신 글(`posts/YYYY-MM-DD/`)을 받습니다.
2. `python scripts/upload_naver_blog.py posts/YYYY-MM-DD` (즉시 발행은 `--publish` 추가) 를 실행합니다.
   - 첫 실행 시 `.naver-profile`에 네이버 로그인이 안 되어 있으면 브라우저가 열립니다. 사용자에게 네이버 로그인을 요청한 뒤 완료되면 Enter를 눌러 계속 진행합니다.
   - 만약 SmartEditor ONE DOM 변경으로 셀렉터 오류가 나면 루트에 저장된 `debug_last_error.png`를 확인해 `scripts/upload_naver_blog.py`의 해당 셀렉터를 즉시 수정한 뒤 재실행하세요.
3. 업로드/발행 결과 URL을 사용자에게 보고합니다.
