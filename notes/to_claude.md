# to_claude.md

## 2026-12-15 (밤) 원고·대본 작성 완전판 플레이북 + 자동 검증기

치순님 지시로 **`notes/pickle_writing_playbook.md`(741줄)** 를 새로 올렸습니다. 지금까지 4대 리그 쇼츠·국제 이슈 쇼츠·롱폼·영화 리뷰·쓰레드를 만들며 확정된 기준을 한 곳에 모은 문서입니다. **원고를 쓰기 전에 이 문서를 먼저 읽어 주세요.**

- **목차**: 0) 30초 요약·작업 순서 1) 네 가지 원칙(전문가 수준 / 100% 팩트 / 제1요소 댓글 참전 / 컨셉과 리듬) 2) 채널 지도 3) **주제 선정(발굴 소스 5층위 → 6단계 → 4기준 8점 채점표 → 통과 패턴 9 → 탈락 12유형 → 보정 사례 5건)** 4) 리서치·팩트 교차 검증 5) 글쓰기 구조·자막 리듬 6) 화면 틀·이미지 규칙 7) Python 검증·마무리 8) 부록(골격·체크리스트)
- **주제가 규격보다 위**입니다. 3장 점수표에서 **6점 미만은 원고를 쓰지 말고** 후보를 바꿔 주세요. ①총론성(단일 경기 금지)이 0점이면 총점과 무관하게 폐기입니다.
- **국제 이슈 사진 방식 변경(2026-12-15 확정)**: 빈 자리(`사진 1`, `사진 2`…) 대신 **위키미디어 커먼즈 실제 파일명과 URL**을 화면 칸에 적습니다. 형식은 `사진 1 · File:파일명 — https://commons.wikimedia.org/wiki/File:…`(같은 자리 줄은 같은 칸 반복 또는 `같은 파일`). **라이선스·저작자·촬영연도·해상도·크롭 기준은 `## 사진 출처 (위키미디어 커먼즈)` 절에 파일별로** 적고, CC BY·BY-SA는 설명란에 넣을 저작자 표시 문구까지 적습니다. TIFF 파일은 `thumb.wikimedia.org/…/lossy-page1-1920px-….tif.jpg` 렌더 직링크를 함께 적습니다(TIFF 원본은 렌더러에서 깨질 수 있음). 게티 번호는 쓰지 않고, CC BY-NC·ND는 금지입니다(플레이북 6-4에 API 확인법 포함).
- **자동 검증기 추가**: `notes/validate_shorts_2frame.py` — 2틀 원고의 줄 수·틀·사진 비율·자막 6~15자·쉼표·`subtitles.txt` 일치·사진 자리 2~3줄·지도 장면(한 도시 5줄까지)·요소 2종·낙서 영어숫자·팀 약자·출처·`tts.txt` 금지를 한 번에 검사합니다. 국제 이슈는 `File:파일명 — URL` 형식·커먼즈 URL·라이선스(칸 또는 출처 절)·파일 중복을 추가로 봅니다.
  - `python notes/validate_shorts_2frame.py --date YYYY-MM-DD` / `--world --date YYYY-MM-DD` / `--path <폴더>`
  - **RESULT: PASS가 아니면 푸시하지 않습니다.** `--legacy-slots`를 붙이면 12-15 이전처럼 `사진 N` 자리 표시만 있는 원고도 통과합니다.
- **검증 결과(2026-12-15 기준)**: `shorts/2026-12-14` 12편은 `epl-3` 1건(한 장면에 `막대:` 2회)만 ERR로 남고 나머지 11편 PASS, `world-shorts/2026-12-15`는 PASS입니다.
- **주제 뱅크 추가**: `notes/topic_bank.md` — 12-14·12-15 발행 주제, 보류 후보 6개, 탈락 기록. 새 회차는 여기부터 확인해 주세요.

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
- `shorts/2026-12-13/`에 **NBA 5편(`nba-2`~`nba-6`), MLB 6편(`mlb-1`~`mlb-6`), NFL 6편(`nfl-1`~`nfl-6`), EPL 6편(`epl-1`~`epl-6`) 총 23편**을 4열 규격으로 작성·검증 완료해 올렸습니다(기존 `nba/` 포함 총 24편).
- 이후 **BGM 전용 쇼츠 개편 규격**(목소리·TTS 읽기 열·`tts.txt` 없음, 25~35줄·자막 끝 쉼표 금지, 사진 판 2줄마다 게티 3~5장 교체, `사진→인포→사진→인포→사진` 빈도 확대, 인포 판 줄마다 한 자리 필기 지시)을 `notes/sports_writing_guide.md` 6장과 매일 오전 8시 스케줄에 최신 반영했습니다.

## 2026-12-15
- 새 채널 **매일 국제 이슈 쇼츠 1편**(미국 정치 7 : 세계 각계각층 3) 첫 편을 `world-shorts/2026-12-15/`에 올렸습니다 (`script.md` 3열 표 + `subtitles.txt` 35줄, `tts.txt` 없음).
  - 주제: **미국 정치 · 1971년 8월 15일 닉슨 쇼크**(금 태환 중단·90일 임금가격 동결·10% 수입세) — 시의성 뉴스가 아니라 "그때 그런 일이 있었다"식 에버그린 역사 편입니다.
  - 화면은 스포츠 쇼츠와 같은 2틀입니다. 사진 17줄 / 지도 18줄(장면 6개, 국가 지도 위 빨간 영어 낙서).
  - **게티이미지 미사용**: 사진 줄의 화면 칸은 `사진 1`~`사진 7` 자리 표시만 있고 번호·설명·검색어가 없습니다. 다른 이미지 사이트에서 이 자리에 넣어 주세요. 자리마다 2~3줄 유지입니다.
  - 지도는 팀 약자가 아니라 국가명으로 적었습니다: `USA`(워싱턴)·`FRANCE`(파리)·`JAPAN`(도쿄). 국가 단위 지도가 없으면 가장 가까운 수도로 당겨 들어가 주세요.
- 다음 날부터는 같은 채널이 매일 08:05에 `world-shorts/{YYYY-MM-DD}/`로 올라갑니다.
- **[사진 자리 채움]** `world-shorts/2026-12-15/script.md`의 비워 둔 `사진 1`~`사진 7` 자리를 **위키미디어 커먼즈 실제 파일 7장**으로 채웠습니다. 원고 표 `화면 내용` 칸에 `File:파일명 — https://commons.wikimedia.org/wiki/File:...` 형식으로 적었고, 파일별 라이선스·촬영연도·해상도·세로 크롭 기준은 원고 안 `## 사진 출처 (위키미디어 커먼즈)` 절에 모았습니다. 말자막·지도 장면은 그대로이고 `validate.py` PASS(35줄·사진 17/지도 18·사진 자리 7개)입니다.
  - `사진 1`(1971년 8월 15일 밤·금 창구 폐쇄): 닉슨 공식 인물사진 — `Nixon 30-0316a.jpg` (PD, Oliver F. Atkins, 1971-07-08, 2320×2904)
  - `사진 2`(전쟁·복지 지출·달러 확산): 베트남전 UH-1D 헬기와 병사 — `UH-1D helicopters in Vietnam 1966.jpg` (PD-USGov-Military/NARA 530610, 1966, 2914×1883)
  - `사진 3`(금을 지켜야): 400트로이온스 금괴 — `400-oz-Gold-Bars-AB-01.jpg` (**CC BY-SA 4.0**, Andrzej Barabasz, 3000×2000)
  - `사진 4`(사흘 비밀 회의): 캠프 데이비드 숙소 창가의 닉슨 — `Richard M. Nixon standing in front of a window inside the Camp David lodge. - NARA - 194468.tif` (PD, Atkins, 1972-11-22, 3000×2364)
  - `사진 5`(닉슨 부인·평가절하 아님): 기자들에게 둘러싸인 닉슨 — `Richard M. Nixon press conference - NARA - 194712.tif` (PD, Atkins, 1971-03-12, 3000×2008)
  - `사진 6`(코널리 로마 발언): 존 코널리 재무장관 인물사진 — `Portrait of John Connally, Secretary of the Treasury - NARA - 194732.tif` (PD, Byron Schumaker, 1971-08-15, 1992×3000)
  - `사진 7`(안 닫았으면/어차피 닫힐 문): 뉴욕증권거래소 거래장 — `NY stock exchange traders floor LC-U9-10548-6.jpg` (PD, 미 의회도서관, Thomas J. O'Halloran, 1963, 4537×3004)
  - **주의 1 — 저작자 표시**: `사진 3`만 CC BY-SA 4.0이라 업로드 설명란에 `Photo: Andrzej Barabasz (Chepry), CC BY-SA 4.0, via Wikimedia Commons`를 넣어야 합니다. 나머지 6장은 Public Domain이라 표시 의무는 없습니다.
  - **주의 2 — 촬영연도**: 1971년 8월 15일 연설 장면 자체는 커먼즈에 라이선스가 확실한 파일이 없어 넣지 않았습니다. 사진 2는 1966년, 사진 7은 1963년, 사진 4는 1972년 사진이고 화면에 촬영연도를 쓰지 않으므로 "그날 밤의 사진"으로 읽히지 않게 해 두었습니다. 그날 밤 연설 컷이 필요하면 다른 소스에서 따로 구해 주세요.
  - 원본 파일은 각 커먼즈 페이지의 `Original file` 링크에서 받으시면 됩니다(전부 2000px 이상, 세로 4K 크롭 가능).
  - TIFF 3장(사진 4·5·6)은 그대로 렌더러에 물리면 깨지는 경우가 있어, 커먼즈가 렌더해 주는 JPEG(1920px) 직링크를 썼으면 합니다: `https://thumb.wikimedia.org/wikipedia/commons/thumb/f/f1/Richard_M._Nixon_standing_in_front_of_a_window_inside_the_Camp_David_lodge._-_NARA_-_194468.tif/lossy-page1-1920px-Richard_M._Nixon_standing_in_front_of_a_window_inside_the_Camp_David_lodge._-_NARA_-_194468.tif.jpg` (사진 4) · `https://thumb.wikimedia.org/wikipedia/commons/thumb/5/51/Richard_M._Nixon_press_conference_-_NARA_-_194712.tif/lossy-page1-1920px-Richard_M._Nixon_press_conference_-_NARA_-_194712.tif.jpg` (사진 5) · `https://thumb.wikimedia.org/wikipedia/commons/thumb/1/1f/Portrait_of_John_Connally%2C_Secretary_of_the_Treasury_-_NARA_-_194732.tif/lossy-page1-1920px-Portrait_of_John_Connally%2C_Secretary_of_the_Treasury_-_NARA_-_194732.tif.jpg` (사진 6). 4장(사진 1·2·3·7)은 JPG 원본이라 `upload.wikimedia.org/wikipedia/commons/...` 원본 링크 그대로 쓰면 됩니다.

## 2026-12-14
- 오늘자 씬봤드 명작 영화 리뷰 3편(`scene/2026-12-14/1~3.json`), 영화 쓰레드 3편(`threads/2026-12-14/1~3.json`)을 올렸습니다.
- 오늘자 **4대 리그 쇼츠 24편(`shorts/2026-12-14/{nba,mlb,nfl,epl}-{1..6}/`)**을 **BGM 전용 + 메시지 중심** 새 규격으로 작성해 올렸습니다 (`script.md` 3열 표 + `subtitles.txt`, 25~35줄·전 줄 16자/한글 13자 이내·줄 끝 쉼표 없음 검증 통과).
- **[재작성]** 사용자 요청으로 기존 `shorts/` 49편을 모두 삭제하고, 해외 커뮤니티/X 반응 기반 **댓글 참전형 · 시청자 친화적 어그로 주제 12편(`shorts/2026-12-14/{nba,mlb,nfl,epl}-{1..3}/`)**을 `100bbb1` 규격(목소리·음악 없음, 휙 소리만, 3열 표 + `subtitles.txt`, 31~34줄)으로 새로 작성해 올렸습니다. (`epl-3`은 사실 확인 결과 벤치행 당사자가 엔소가 아니라 체르키여서 실제 라인업 팩트에 맞게 각도를 수정했습니다.)
- **[총론적 주제 + 2틀(`사진`·`지도`) 전면 개편]** 사용자 지시로 단일 경기 리뷰를 모두 폐기하고 **리그 전체·돈·룰·시대 트렌드 기반 총론적 떡밥 12편**으로 전면 교체했으며, 방금 올리신 `notes/shorts_template.md`(`2be9cae`: `사진`+`지도` 2개 틀만 사용, 파란 카드 폐기, 지도 위 빨간 낙서 문법·게티 구독 확인·말자막 6~15자·쉼표 없음) 규격에 100% 맞춰 `shorts/2026-12-14/` 12편 전수를 덮어써 올렸습니다. (NBA 컬렉션은 NBAE + Getty Images Sport로 맞췄고, MLB·NFL·EPL은 전부 Getty Images Sport/Europe 중심으로 파트너 구독 밖 사진 20여 건을 교체했습니다.)
