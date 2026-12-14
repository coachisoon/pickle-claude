#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""영화 쇼츠(2틀) 원고 검증기 — TMDB 백드롭 방식

`notes/validate_shorts_2frame.py`(스포츠·국제 이슈)와 같은 항목을 검사하되,
사진 칸 검사만 TMDB 형식으로 바꾼 판본입니다.

사진 칸 형식
  사진 N · 영화명 (TMDB ID) — https://image.tmdb.org/t/p/original/xxxx.jpg
  같은 자리 줄은 `같은 사진`으로 씁니다.

사용법(저장소 루트에서)
  python notes/validate_shorts_movie.py --date 2026-12-15
  python notes/validate_shorts_movie.py --path movie-shorts/2026-12-15
  python notes/validate_shorts_movie.py --date 2026-12-15 --check-images   # 이미지 URL HTTP 200 확인

종료 코드 0 = 전부 PASS, 1 = 오류 있음.
"""
import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = ROOT / "movie-shorts"

# 지도에 찍히는 국가·도시 표기(영화 쇼츠는 시장·촬영지 국가 단위)
COUNTRIES = ["USA", "CHINA", "KOREA", "JAPAN", "UK", "BRITAIN", "FRANCE", "GERMANY", "CANADA",
             "INDIA", "BRAZIL", "MEXICO", "AUSTRALIA", "ITALY", "SPAIN", "RUSSIA", "EU",
             "HUNGARY", "GEORGIA", "NEW ZEALAND", "CZECH"]
ELEM_KEYS = {"○": "○", "_": "_", "왕관": "왕관", "X": "X", "순위:": "순위", "막대:": "막대",
             "코트:": "코트", "vs:": "vs"}
HANGUL = re.compile(r"[\uac00-\ud7a3]")
PHOTO_RE = re.compile(r"^사진\s*(\d+)\s*·\s*(.+?)\s*\(TMDB\s*(\d+)\)\s*—\s*"
                      r"(https://image\.tmdb\.org/t/p/original/\S+\.(?:jpg|jpeg|png))$")
SAME = ("같은 사진", "같은 파일")


def hnum(s):
    return sum(1 for c in s if "\uac00" <= c <= "\ud7a3" or c == " ")


def parse_rows(script_text):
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
    for l in body[1:]:
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if len(cells) != 3:
            rows.append(("__BADCOL__", str(len(cells)), l[:60]))
            continue
        if set(cells[0]) <= set("- "):
            continue
        rows.append(tuple(cells))
    return rows


def check_images(pairs):
    """(url, byte-size) 목록으로 HTTP 200·이미지 여부를 확인한다."""
    import urllib.request
    out = []
    for url, tag in pairs:
        req = urllib.request.Request(url, method="HEAD",
                                     headers={"User-Agent": "Mozilla/5.0"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                bad = r.status != 200 or not r.headers.get("Content-Type", "").startswith("image/")
                out.append((tag, r.status, r.headers.get("Content-Type"), r.headers.get("Content-Length"), bad))
        except Exception as e:  # noqa: BLE001
            out.append((tag, "ERR", str(e), None, True))
    return out


def check_dir(d, do_images=False):
    errs, warns = [], []
    script = (d / "script.md").read_text(encoding="utf-8")
    if (d / "tts.txt").exists():
        errs.append("tts.txt 가 있음 (이 채널은 읽기 열·tts.txt 없음)")
    if "| 읽기 |" in script:
        errs.append("4열(읽기 열) 표가 남아 있음 — 3열 표로")
    if not (d / "subtitles.txt").exists():
        errs.append("subtitles.txt 없음")
        return errs, warns, 0, []

    subs = [x for x in (d / "subtitles.txt").read_text(encoding="utf-8").splitlines() if x.strip()]
    rows = parse_rows(script)
    if rows is None:
        errs.append("## 원고 섹션 없음")
        return errs, warns, 0, []
    if not rows:
        errs.append("원고 표를 읽지 못함")
        return errs, warns, 0, []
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
        if sub and sub[-1] in ",.、。":
            errs.append(f"{i}행 자막이 쉼표/마침표로 끝남: {sub}")
        for m in re.finditer(",", sub):
            left = sub[m.start() - 1] if m.start() > 0 else ""
            right = sub[m.start() + 1] if m.start() + 1 < len(sub) else ""
            if not (left.isdigit() and right.isdigit()):
                errs.append(f"{i}행 숫자 아닌 쉼표: {sub}")
        if re.search(r"[<>|]", sub):
            errs.append(f"{i}행 금지 문자(<>|): {sub}")

    # 4. subtitles.txt 문자 단위 일치
    if len(subs) != n:
        errs.append(f"subtitles.txt {len(subs)}줄 vs 원고 {n}줄")
    for i, (a, b) in enumerate(zip([r[0] for r in rows], subs), 1):
        if a != b:
            errs.append(f"{i}행 불일치 script[{a}] != subtitles[{b}]")

    # 5. 사진:지도 비율
    pc, mc = frames.count("사진"), frames.count("지도")
    if n and not 40 <= pc / n * 100 <= 60:
        errs.append(f"사진 비율 {pc / n * 100:.0f}% (40~60 필요)")

    # 6. 사진 자리(2~3줄) + TMDB 형식
    slots = []
    for i, (_, frame, scr) in enumerate(rows, 1):
        if frame != "사진":
            continue
        key = (slots[-1][0] if slots else scr) if scr.startswith(SAME) else scr
        if slots and slots[-1][0] == key and slots[-1][1] + slots[-1][2] == i:
            slots[-1][2] += 1
        else:
            slots.append([key, i, 1])
    src_section = ""
    m_sec = re.search(r"^## 사진 출처.*$", script, re.M)
    if m_sec:
        rest = script[m_sec.end():]
        m_next = re.search(r"^## ", rest, re.M)
        src_section = rest[:m_next.start()] if m_next else rest
    img_pairs = []
    for key, start, cnt in slots:
        if not 2 <= cnt <= 3:
            errs.append(f"사진 자리 {start}행부터 {cnt}줄 (2~3줄 필요)")
        if not key or key.startswith(SAME):
            errs.append(f"사진 {start}행 화면 칸이 비어 있음")
            continue
        if "Getty" in key or "게티" in key or "commons.wikimedia" in key:
            errs.append(f"영화 쇼츠 사진 칸은 TMDB만: {key[:50]}")
            continue
        m = PHOTO_RE.match(key)
        if not m:
            errs.append(f"TMDB 형식 아님(`사진 N · 영화명 (TMDB ID) — URL`): {key[:60]}")
            continue
        num, title, tid, url = m.group(1), m.group(2).strip(), m.group(3), m.group(4)
        if not title:
            errs.append(f"사진 {start}행 작품명 없음")
        if not src_section:
            errs.append("`## 사진 출처 (TMDB)` 절 없음")
        else:
            probe = f"TMDB {tid}"
            if probe not in src_section:
                errs.append(f"출처 절에 TMDB {tid} 없음")
            if url not in src_section:
                errs.append(f"출처 절에 이미지 URL 없음: {url}")
            if re.search(r"해상도|원본 \d{3,5}×\d{3,5}", src_section) is None:
                warns.append("출처 절에 해상도 표기 확인")
        img_pairs.append((url, f"사진 {num}"))
    ids = [PHOTO_RE.match(k).group(3) for k, _, _ in slots if k and PHOTO_RE.match(k)]
    dup = sorted({x for x in ids if ids.count(x) > 1})
    if dup:
        errs.append(f"같은 TMDB 작품 재사용 {dup}")
    if len(img_pairs) < 5:
        warns.append(f"사진 {len(img_pairs)}장 (영화 쇼츠는 6~8장 권장)")

    # 7. 지도 장면(3~5줄·요소 2종 이상·한 국가 5줄까지·순위/막대/코트 1회)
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
        if len(sc) > 5:
            errs.append(f"지도 장면 {first}~{last}행 {len(sc)}줄 (한 장면 5줄까지)")
        run, run_tok = 0, None
        for _, scr in sc:
            m = re.match(r"^(?:지도\s+)?([A-Z]{2}(?: [A-Z]{2,})*)\b", scr.replace("새 장면", "").strip())
            tok = m.group(1) if m else run_tok
            run = run + 1 if tok == run_tok else 1
            run_tok = tok
            if run > 5:
                errs.append(f"지도 장면 {first}~{last}행 {tok} 낙서 {run}줄 (한 국가 5줄까지)")
                break
        kinds = {v for _, scr in sc for k, v in ELEM_KEYS.items() if k in scr}
        if any(re.search(r'"[^"]+"', scr) for _, scr in sc):
            kinds.add("글씨")
        if len(kinds) < 2:
            errs.append(f"지도 장면 {first}~{last}행 요소 {sorted(kinds)} (낙서 2종 이상 필요)")
        for one in ("순위", "막대", "코트"):
            c = sum(1 for _, scr in sc if one in scr)
            if c > 1:
                errs.append(f"지도 장면 {first}~{last}행 {one} {c}회 (1회까지)")
        # 장면 안 국가 표기 1개
        toks = set()
        for _, scr in sc:
            m = re.match(r"^(?:지도\s+)?([A-Z]{2,7})\b", scr.replace("새 장면", "").strip())
            if m:
                toks.add(m.group(0).strip())
        if len(toks) > 2:
            warns.append(f"지도 장면 {first}~{last}행 낙서 시작 표기 {sorted(toks)} (장면마다 1개 권장)")
        for _, scr in sc:
            for q in re.findall(r'"([^"]*)"', scr):
                body = q
                for k in list(ELEM_KEYS) + ["*", "대"]:
                    body = body.replace(k, " ")
                if HANGUL.search(body):
                    errs.append(f"낙서에 한글: {q}")
                if len(q) > 26:
                    warns.append(f"낙서 김({len(q)}자): {q}")
            if not re.search(r'"[^"]+"', scr) and not any(k in scr for k in ELEM_KEYS):
                errs.append(f"낙서 지시 없음: {scr[:40]}")

    # 8. 지도 국가 표기
    for i, (_, frame, scr) in enumerate(rows, 1):
        if frame != "지도":
            continue
        m = re.match(r"^(?:지도\s+)?([A-Z]{2,7}(?: [A-Z]{2,})?)\b", scr.replace("새 장면", "").strip())
        tok = m.group(1) if m else None
        if not tok:
            errs.append(f"{i}행 지도 칸이 국가 표기로 시작하지 않음: {scr[:40]}")
            continue
        if tok not in COUNTRIES:
            errs.append(f"{i}행 {tok} 는 지도 국가 표기가 아님(USA·CHINA·KOREA·UK…)")

    # 9. 출처 섹션
    if "## 출처" not in script:
        errs.append("## 출처 섹션 없음")
    else:
        src = script.split("## 출처", 1)[1]
        if "계산" not in src:
            warns.append("## 출처에 파생 수치 계산식 표기 확인")
        urls = re.findall(r"https?://\S+", src)
        if len(urls) < 3:
            warns.append(f"## 출처 URL {len(urls)}개 (원자료 3개 이상 권장)")

    imgs = check_images(img_pairs) if do_images else []
    return errs, warns, n, imgs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--path", action="append")
    ap.add_argument("--check-images", action="store_true")
    a = ap.parse_args()

    if a.path:
        dirs = [pathlib.Path(p) if pathlib.Path(p).is_absolute() else ROOT / p for p in a.path]
    elif a.date:
        dirs = [BASE / a.date]
    else:
        days = sorted(p for p in BASE.glob("*") if p.is_dir())
        dirs = [days[-1]] if days else []
    dirs = [d for d in dirs if (d / "script.md").exists()]
    if not dirs:
        print("검증할 원고 폴더가 없습니다.")
        return 1

    total_err, total_warn, count = 0, 0, 0
    for d in dirs:
        errs, warns, n, imgs = check_dir(d, do_images=a.check_images)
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
        for tag2, status, ctype, clen, bad in imgs:
            print(f"   IMG {'BAD' if bad else 'OK '} {tag2} {status} {ctype} {clen}")
    print(f"\n{count}편 · 오류 {total_err}건 · 경고 {total_warn}건")
    print("RESULT:", "PASS" if total_err == 0 else "FAIL")
    return 0 if total_err == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
