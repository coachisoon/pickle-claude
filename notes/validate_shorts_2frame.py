#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2틀(사진·지도) 쇼츠 원고 검증기 — 스포츠 쇼츠 / 국제 이슈 쇼츠 공용

사용법
  python notes/validate_shorts_2frame.py                          # 가장 최근 날짜 전 편
  python notes/validate_shorts_2frame.py --date 2026-12-14
  python notes/validate_shorts_2frame.py --date 2026-12-14 --league nba
  python notes/validate_shorts_2frame.py --world                  # world-shorts/ 아래 모든 날짜
  python notes/validate_shorts_2frame.py --world --date 2026-12-15

종료 코드 0 = 전부 PASS, 1 = 오류 있음.
저장소 루트(saturn-blog/repo)에서 실행하세요.
"""
import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

TEAMS = {
    "nba": "ATL BKN BOS CHA CHI CLE DAL DEN DET GSW HOU IND LAC LAL MEM MIA MIL MIN NOP NYK OKC ORL PHI PHX POR SAC SAS TOR UTA WAS".split(),
    "mlb": "ARI ATH ATL BAL BOS CHC CIN CLE COL CWS DET HOU KC LAA LAD MIA MIL MIN NYM NYY PHI PIT SD SEA SF STL TB TEX TOR WSH".split(),
    "nfl": "ARI ATL BAL BUF CAR CHI CIN CLE DAL DEN DET GB HOU IND JAX KC LAC LAR LV MIA MIN NE NO NYG NYJ PHI PIT SEA SF TB TEN WAS".split(),
    "epl": "ARS AVL BHA BOU BRE CHE COV CRY EVE FUL HUL IPS LEE LIV MCI MUN NEW NFO SUN TOT".split(),
}
COUNTRIES = ["USA", "FRANCE", "JAPAN", "CANADA", "CHINA", "GERMANY", "BRITAIN", "RUSSIA",
             "INDIA", "BRAZIL", "MEXICO", "KOREA", "AUSTRALIA", "ITALY", "SPAIN", "EU"]
ELEM_KEYS = {"○": "○", "_": "_", "왕관": "왕관", "X": "X", "순위:": "순위", "막대:": "막대",
             "코트:": "코트", "vs:": "vs"}
HANGUL = re.compile(r"[\uac00-\ud7a3]")
LICENSE = re.compile(r"(Public domain|퍼블릭|public domain|CC0|CC BY|PD-US|PD\b)")
COMMONS_URL = ("https://commons.wikimedia.org/wiki/File:",
               "https://upload.wikimedia.org/",
               "https://thumb.wikimedia.org/")


def has_license(cell, name, script):
    """라이선스는 화면 칸 또는 `## 사진 출처` 절(파일명이 있는 줄)에서 찾는다."""
    if LICENSE.search(cell):
        return True
    if "## 사진 출처" not in script:
        return False
    sec = script.split("## 사진 출처", 1)[1].split("\n## ", 1)[0]
    probe = name.split(".")[0][:20]
    for line in sec.splitlines():
        if probe and probe in line and LICENSE.search(line):
            return True
    return False


def hnum(s):
    """한글+공백 글자수 (템플릿의 '한글 13자' 기준 확인용)"""
    return sum(1 for c in s if "\uac00" <= c <= "\ud7a3" or c == " ")


def parse_rows(script_text):
    """## 원고 표의 (말자막, 틀, 화면) 행만 뽑는다."""
    lines = script_text.splitlines()
    try:
        i = lines.index("## 원고")
    except ValueError:
        return None
    j = i + 1
    while j < len(lines) and not lines[j].startswith("## "):
        j += 1
    body = [l.strip() for l in lines[i + 1:j] if l.strip().startswith("|")]
    if len(body) < 3:
        return []
    rows = []
    for l in body[1:]:  # 0 = 헤더, 1 = 구분선
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if len(cells) != 3:
            rows.append(("__BADCOL__", str(len(cells)), l[:60]))
            continue
        if set(cells[0]) <= set("- "):
            continue
        rows.append(tuple(cells))
    return rows


def check_dir(d, world=False, legacy_slots=False):
    errs, warns = [], []
    league = d.name.split("-")[0] if not world else "world"
    script = (d / "script.md").read_text(encoding="utf-8")
    if (d / "tts.txt").exists():
        errs.append("tts.txt 가 있음 (이 채널은 읽기 열·tts.txt 없음)")
    if "| 읽기 |" in script:
        errs.append("4열(읽기 열) 표가 남아 있음 — 3열 표로")
    if not (d / "subtitles.txt").exists():
        errs.append("subtitles.txt 없음")
        return errs, warns, 0
    subs = [x for x in (d / "subtitles.txt").read_text(encoding="utf-8").splitlines() if x.strip()]

    rows = parse_rows(script)
    if rows is None:
        errs.append("## 원고 섹션 없음")
        return errs, warns, 0
    if not rows:
        errs.append("원고 표를 읽지 못함")
        return errs, warns, 0
    if any(r[0] == "__BADCOL__" for r in rows):
        errs.append("열 개수가 3이 아닌 행이 있음")
        rows = [r for r in rows if r[0] != "__BADCOL__"]
    n = len(rows)

    # 1. 분량
    if not 25 <= n <= 35:
        errs.append(f"줄 수 {n} (25~35 필요)")

    # 2. 틀
    frames = [r[1] for r in rows]
    bad = sorted({f for f in frames if f not in ("사진", "지도")})
    if bad:
        errs.append(f"허용 밖 틀 {bad} (사진·지도만)")
    if frames and frames[0] != "사진":
        errs.append(f"첫 줄이 사진이 아님: {frames[0]}")

    # 3. 말자막
    for i, (sub, frame, scr) in enumerate(rows, 1):
        L = len(sub)
        if not 6 <= L <= 15:
            errs.append(f"{i}행 자막 {L}자 (6~15): {sub}")
        if hnum(sub) > 15:
            warns.append(f"{i}행 한글 {hnum(sub)}자: {sub}")
        if sub and sub[-1] in ",.、。":
            errs.append(f"{i}행 자막이 쉼표/마침표로 끝남: {sub}")
        for m in re.finditer(",", sub):
            left = sub[m.start() - 1] if m.start() > 0 else ""
            right = sub[m.start() + 1] if m.start() + 1 < len(sub) else ""
            if not (left.isdigit() and right.isdigit()):
                errs.append(f"{i}행 숫자 아닌 쉼표: {sub}")

    # 4. subtitles.txt 100% 일치
    if len(subs) != n:
        errs.append(f"subtitles.txt {len(subs)}줄 vs 원고 {n}줄")
    for i, (a, b) in enumerate(zip([r[0] for r in rows], subs), 1):
        if a != b:
            errs.append(f"{i}행 불일치 script[{a}] != subtitles[{b}]")

    # 5. 사진:지도 비율
    pc, mc = frames.count("사진"), frames.count("지도")
    if n and not 40 <= pc / n * 100 <= 60:
        errs.append(f"사진 비율 {pc / n * 100:.0f}% (40~60 필요)")

    # 6. 사진 자리 (2~3줄) + 게티 번호/자리 표기
    slots = []
    for i, (_, frame, scr) in enumerate(rows, 1):
        if frame == "사진":
            key = (slots[-1][0] if slots else scr) if scr.startswith(("같은 사진", "같은 파일")) else scr
            if slots and slots[-1][0] == key and slots[-1][1] + slots[-1][2] == i:
                slots[-1][2] += 1
            else:
                slots.append([key, i, 1])
    for key, start, cnt in slots:
        if not 2 <= cnt <= 3:
            errs.append(f"사진 자리 {start}행부터 {cnt}줄 (2~3줄 필요)")
        if not key or key.startswith(("같은 사진", "같은 파일")):
            errs.append(f"사진 {start}행 화면 칸이 비어 있음")
        if world:
            if "Getty" in key or "게티" in key or "gettyimages" in key:
                errs.append(f"국제 이슈 사진 칸에 게티 표기 금지: {key[:40]}")
            m = re.search(r"File:(.+?)\s+—\s+(\S+)", key)
            if not m:
                if legacy_slots and re.match(r"^사진\s*\d+", key):
                    pass
                else:
                    errs.append(f"커먼즈 형식 아님(`사진 N · File:파일명 — URL`): {key[:50]}")
            else:
                name, url = m.group(1).strip(), m.group(2).strip()
                if not url.startswith(COMMONS_URL):
                    errs.append(f"커먼즈 URL 아님: {url[:60]}")
                if not has_license(key, name, script):
                    errs.append(f"라이선스 표기 없음(칸 또는 ## 사진 출처): {name[:50]}")
                if not re.search(r"\.(jpg|jpeg|png|svg|webp|tif|tiff)", name, re.I):
                    warns.append(f"파일 확장자 확인: {name[:50]}")
        else:
            if not re.search(r"\b\d{9,10}\b", key):
                errs.append(f"게티 번호 없음: {key[:40]}")
            if re.search(r'낙서\s*"', key):
                errs.append(f"사진 칸에 낙서 지시: {key[:40]}")
    if world:
        files = [m.group(1).strip() for k, _, _ in slots
                 for m in [re.search(r"File:(.+?)\s+—", k)] if m]
        if len(files) != len(set(files)):
            dup = sorted({x for x in files if files.count(x) > 1})
            errs.append(f"같은 커먼즈 파일 재사용 {dup}")
    else:
        ids = re.findall(r"\b(\d{9,10})\b", " ".join(r[2] for r in rows if r[1] == "사진"))

    # 7. 지도 장면 (3~5줄 · 요소 2종 이상 · 순위/막대/코트 장면당 1회)
    scenes, cur = [], []
    for i, (_, frame, scr) in enumerate(rows, 1):
        if frame == "지도":
            if cur and "새 장면" in scr:
                scenes.append(cur)
                cur = []
            cur.append((i, scr))
        elif cur:
            scenes.append(cur)
            cur = []
    if cur:
        scenes.append(cur)
    for sc in scenes:
        first, last = sc[0][0], sc[-1][0]
        if len(sc) < 3:
            errs.append(f"지도 장면 {first}~{last}행 {len(sc)}줄 (지도는 3줄부터)")
        # 낙서 누적 단위는 '한 도시' — 같은 도시에 5줄 넘게 쌓이면 화면을 넘침
        run, run_tok, prev = 0, None, None
        for _, scr in sc:
            m = re.match(r"^(?:지도\s+)?([A-Z]{2,7})\b", scr.strip())
            tok = m.group(1) if m else prev
            run = run + 1 if tok == run_tok else 1
            run_tok = tok
            prev = tok
            if run > 5:
                errs.append(f"지도 장면 {first}~{last}행 {tok} 낙서 {run}줄 (한 도시 5줄까지)")
                break
        kinds = {v for _, scr in sc for k, v in ELEM_KEYS.items() if k in scr}
        if any('"' in scr and re.search(r'"[^"]+"', scr) for _, scr in sc):
            kinds.add("글씨")
        if len(kinds) < 2:
            errs.append(f"지도 장면 {first}~{last}행 요소 {sorted(kinds)} (2종 이상 필요)")
        for one in ("순위", "막대", "코트"):
            c = sum(1 for _, scr in sc if one in scr)
            if c > 1:
                errs.append(f"지도 장면 {first}~{last}행 {one} {c}회 (1회까지)")
        for _, scr in sc:
            for q in re.findall(r'"([^"]*)"', scr):
                body = q
                for k in list(ELEM_KEYS) + ["*", "대"]:
                    body = body.replace(k, " ")
                if HANGUL.search(body) and "코트" not in scr:
                    errs.append(f"낙서에 한글: {q}")
                if len(q) > 26:
                    warns.append(f"낙서 김({len(q)}자): {q}")
            if not re.search(r'"[^"]+"', scr) and not any(k in scr for k in ELEM_KEYS):
                errs.append(f"낙서 지시 없음: {scr[:40]}")

    # 8. 지도 표기 (스포츠=팀 약자, 국제=국가명)
    for i, (_, frame, scr) in enumerate(rows, 1):
        if frame != "지도":
            continue
        m = re.match(r"^(?:지도\s+)?([A-Z]{2,7})\b", scr.replace("새 장면", "").strip())
        tok = m.group(1) if m else None
        if not tok:
            errs.append(f"{i}행 지도 칸이 팀/국가 표기로 시작하지 않음: {scr[:40]}")
            continue
        if world:
            if tok not in COUNTRIES:
                warns.append(f"{i}행 국가명 확인: {tok}")
        else:
            pool = TEAMS.get(league)
            if pool and tok not in pool:
                errs.append(f"{i}행 {tok} 는 {league} 약자가 아님")

    # 9. 스포츠는 출처 섹션 필수
    if not world and "## 출처" not in script:
        errs.append("## 출처 섹션 없음")

    return errs, warns, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--league", choices=list(TEAMS))
    ap.add_argument("--world", action="store_true")
    ap.add_argument("--legacy-slots", action="store_true",
                    help="2026-12-16 이전 국제 이슈 원고의 '사진 N' 자리 표시를 허용")
    ap.add_argument("--path", action="append",
                    help="특정 폴더만 검증 (초안·테스트용, 여러 번 지정 가능)")
    a = ap.parse_args()

    base = ROOT / ("world-shorts" if a.world else "shorts")
    if a.path:
        dirs = [pathlib.Path(p) if pathlib.Path(p).is_absolute() else ROOT / p for p in a.path]
    elif a.date:
        day = base / a.date
        if a.league:
            dirs = sorted(day.glob(f"{a.league}-*"))
        else:
            dirs = [day] if a.world else sorted(p for p in day.iterdir() if p.is_dir())
    else:
        days = sorted(p for p in base.glob("*") if p.is_dir())
        day = days[-1] if days else base
        dirs = [day] if a.world else sorted(p for p in day.iterdir() if p.is_dir())
    dirs = [d for d in dirs if (d / "script.md").exists()]
    if not dirs:
        print("검증할 원고 폴더가 없습니다.")
        return 1

    total_err, total_warn, count = 0, 0, 0
    for d in dirs:
        errs, warns, n = check_dir(d, world=a.world, legacy_slots=a.legacy_slots)
        count += 1
        total_err += len(errs)
        total_warn += len(warns)
        tag = "PASS" if not errs else f"FAIL({len(errs)})"
        try:
            label = d.resolve().relative_to(ROOT)
        except ValueError:
            label = d.resolve()
        print(f"[{tag}] {label} · {n}줄")
        for e in errs:
            print("   ERR :", e)
        for w in warns:
            print("   WARN:", w)
    print(f"\n{count}편 · 오류 {total_err}건 · 경고 {total_warn}건")
    print("RESULT:", "PASS" if total_err == 0 else "FAIL")
    return 0 if total_err == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
