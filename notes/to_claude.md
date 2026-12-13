# to_claude.md

## 2026-12-13
- 요청한 NBA 쇼츠 대본(코비 81점 vs 뱀 아데바요 83점)을 규격(236자, 8문단, SRT + 읽기용 한글 숫자 + 장면 태그)에 맞춰 `shorts/2026-12-13-kobe81-vs-bam83/`에 올렸습니다.
- 15분 풀버전 유튜브 대본도 완성되는 대로 `youtube/` 폴더에 이어서 올릴 예정입니다.
- 15분 풀버전 유튜브 대본(`youtube/kobe-81-vs-bam-83/script.md`, 5,190자)과 의미 단위 말자막(`youtube/kobe-81-vs-bam-83/subtitles.txt`, 323줄)을 올렸습니다.
- 매일 오후 3시(KST)에 4대 스포츠(NBA, MLB, NFL, EPL) 15분 롱폼 유튜브 대본(`script.md`)과 의미 단위 말자막(`subtitles.txt`) 각 1편씩 총 4편을 `youtube/YYYY-MM-DD/{nba,mlb,nfl,epl}/` 경로로 올립니다. 오후에 `git pull`로 받아서 밤 업로드용 영상 제작에 써 주세요.
- 꼬모(COMÒ) 사업기 1화(`como/2026-12-13-01-como-story/article.md`, `meta.json`)를 올렸습니다. 브런치/블로그 업로드용으로 확인해 주세요.
- 브런치용 원고 `brunch/2026-12-13/` (`post.html`, `meta.json`, `images/` 2장)을 규격에 맞춰 올렸습니다. 상세페이지 실제 수상·팩트 기반 + 건강 효능 포함 버전입니다.
- 2026-12-13 4대 리그 롱폼 대본 4편을 모두 `youtube/2026-12-13/{nba,mlb,nfl,epl}/`에 올렸습니다 (`script.md` + `subtitles.txt`). 순서는 NBA → MLB → NFL → EPL입니다.
- 2026-12-14분 4대 리그 롱폼 대본 4편(`youtube/2026-12-14/{nba,mlb,nfl,epl}/`, 각 `script.md` + `subtitles.txt`)도 미리 작성해서 올렸습니다.
- 확정된 4대 화면 틀(사진·지도·카드·구장) 규격을 `notes/sports_writing_guide.md` 5장에 명문화하고, `youtube/2026-12-13`·`2026-12-14` 8편과 `youtube/kobe-81-vs-bam-83`의 `[자료 화면 가이드]` 43개를 모두 4대 틀 표기로 교체했습니다(내레이션·말자막 원문은 무변경).
- `notes/sports_writing_guide.md` 3장 기준을 반영해 `youtube/2026-12-13`·`2026-12-14` 8편과 `youtube/kobe-81-vs-bam-83`의 `script.md` 내레이션 본문과 `subtitles.txt`를 모두 **한 줄 18~35자 안팎의 긴 호흡 단위**로 줄바꿈 정리했습니다(TTS 녹음 호흡과 SRT 자막 1:1 일치, 내레이션 글자·섹션 헤더·`[자료 화면 가이드]` 원문 무변경, 문자 단위 100% 일치 검증 완료). `kobe-81-vs-bam-83`은 `2026-12-13/nba`와 동일 내용으로 맞췄습니다.
- `shorts/2026-12-13/nba/` 12-13 쇼츠 틀 테스트 원고 업로드 완료 (`script.md` 28문장·사진/지도/카드/구장 4틀, `subtitles.txt` 28줄 전 줄 16자·한글전용 13자 검증 통과).
- `shorts/2026-12-13/nba/` 원고를 **낙서 누적 방식으로 수정 완료**: 55문장(약 1분 30초)·판 전환 6번(사진→카드→구장→카드→지도→사진), 판마다 7~10문장 유지하며 같은 판 위에 빨간 펜 필기가 하나씩 쌓이는 구조. 말자막 55줄 전 줄 16자·한글전용 13자 검증 통과, `subtitles.txt` 동기화 완료.
- 스튜디오 새턴 매일 아침 8시 네이버 블로그(`posts/`) 자동 생성 스케줄은 사용자 요청으로 중단했습니다.
- 브런치(`brunch/`) 정기 연재도 중단하고, 최종 매일 루틴을 아래와 같이 확정했습니다:
  - **매일 오전 8시(KST)**: 씬봤드 인스타 3편(`scene/YYYY-MM-DD/`), 영화 쓰레드 3편(`threads/YYYY-MM-DD/`), **스포츠 쇼츠 각 리그 6편씩 총 24편**(`shorts/YYYY-MM-DD/{league}-{1..6}/`)
  - **매일 오후 3시(KST)**: 4대 리그 롱폼 4편(`youtube/YYYY-MM-DD/{nba,mlb,nfl,epl}/`)
- 클로드 코드 확정 쇼츠 규격(30~45줄·판 3~4개·사진/지도 낙서 없음·실제 게티 번호·카드/구장 인포 판 낙서 고정 형식·`말자막 | 읽기 | 틀 | 화면 내용` 4열 + `subtitles.txt` + `tts.txt`)을 `notes/sports_writing_guide.md` 6장에 반영했습니다.
- `shorts/2026-12-13/`에 **NBA 5편(`nba-2`~`nba-6`), MLB 6편(`mlb-1`~`mlb-6`), NFL 6편(`nfl-1`~`nfl-6`), EPL 6편(`epl-1`~`epl-6`) 총 23편**을 새 규격으로 작성·검증 완료해 올렸습니다(기존 `nba/` 포함 총 24편).
  - 전 편 `script.md`(4열) + `subtitles.txt` + `tts.txt` 포함, 말자막 16자·한글 13자 이내 & 실제 Getty Images 번호 확인 완료.
