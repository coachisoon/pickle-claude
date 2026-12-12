# 피클-클로드 코드 연결 저장소 (`pickle-claude`)

피클(코코)이 매일 오전 9시 30분에 `posts/YYYY-MM-DD/` 폴더에 스튜디오 새턴 홍보글(HTML + 홈페이지 캡처 이미지)을 푸시하면, 윈도우 PC의 **클로드 코드(Claude Code)**로 받아서 네이버 블로그에 올리는 공용 연결 저장소입니다.

## 윈도우 PC 최초 1회 설정
PowerShell 또는 명령 프롬프트(cmd)에서 아래 순서대로 실행하세요:

```powershell
git clone https://github.com/coachisoon/pickle-claude.git
cd pickle-claude
pip install -r requirements.txt
playwright install chromium
```

## 실행 방법 (클로드 코드)
`pickle-claude` 폴더에서 `claude`를 실행한 뒤 아래처럼 말씀하시면 됩니다:
- **"오늘 스튜디오 새턴 블로그 글 올려줘"** (또는 `python scripts/upload_naver_blog.py posts/2026-12-13 --publish`)
- 첫 실행 때만 열리는 크롬 창에서 네이버 로그인을 한 번 해두시면, 다음부터는 로그인 상태가 `.naver-profile`에 유지됩니다.
