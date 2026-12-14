#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""world-shorts 원고 규격 검증 (사진·지도 2틀)"""
import re, sys, pathlib

BASE = pathlib.Path("world-shorts/2026-12-15")
script = (BASE / "script.md").read_text(encoding="utf-8")
subs = (BASE / "subtitles.txt").read_text(encoding="utf-8").splitlines()

# --- 원고 표 파싱 ---
rows = []
for line in script.splitlines():
    if not line.strip().startswith("|"):
        continue
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) != 3:
        continue
    if cells[0] in ("말자막",) or set(cells[0]) <= set("- "):
        continue
    rows.append(cells)

errs, warns = [], []
n = len(rows)

# 1. 줄 수
if not 25 <= n <= 35:
    errs.append(f"줄 수 {n} (25~35 필요)")

# 2. 틀 종류
frames = [r[1] for r in rows]
bad = sorted({f for f in frames if f not in ("사진", "지도")})
if bad:
    errs.append(f"허용 밖 틀: {bad}")
if frames[0] != "사진":
    errs.append(f"첫 줄이 사진이 아님: {frames[0]}")

# 3. 자막 길이·문장부호
for i, (sub, frame, scr) in enumerate(rows, 1):
    L = len(sub)
    if not 6 <= L <= 15:
        errs.append(f"{i}행 자막 길이 {L}자: {sub}")
    if sub[-1] in ",.、。":
        errs.append(f"{i}행 자막이 쉼표/마침표로 끝남: {sub}")
    for m in re.finditer(",", sub):
        p = m.start()
        left = sub[p-1] if p > 0 else ""
        right = sub[p+1] if p+1 < len(sub) else ""
        if not (left.isdigit() and right.isdigit()):
            errs.append(f"{i}행 숫자 아닌 쉼표: {sub}")
    if re.search(r"[,.]\s", sub) or sub.endswith("."):
        errs.append(f"{i}행 문장부호 뒤 공백/끝 마침표: {sub}")

# 4. subtitles.txt 일치
if len(subs) != n:
    errs.append(f"subtitles.txt {len(subs)}줄 vs 원고 {n}줄")
for i, (a, b) in enumerate(zip([r[0] for r in rows], subs), 1):
    if a != b:
        errs.append(f"{i}행 불일치: script[{a}] != subtitles[{b}]")

# 5. 사진:지도 비율
pc = frames.count("사진")
mc = frames.count("지도")
if n:
    ratio = pc / n * 100
    if not 40 <= ratio <= 60:
        errs.append(f"사진 비율 {ratio:.0f}% (40~60 필요)")

# 6. 사진 자리(2~3줄)
slots = []
for i, (sub, frame, scr) in enumerate(rows, 1):
    if frame == "사진":
        slots.append((i, scr))
groups = []
for i, scr in slots:
    if groups and groups[-1][0] == scr:
        groups[-1][2] += 1
    else:
        groups.append([scr, i, 1])
for scr, start, cnt in groups:
    if not 2 <= cnt <= 3:
        errs.append(f"사진 자리 '{scr}'( {start}행~ ) {cnt}줄 (2~3줄 필요)")
    if scr == "":
        errs.append(f"사진 {start}행 화면 칸이 비어 있음")

# 7. 지도 장면
ELEMS = {"○": "○", "_": "_", "왕관": "왕관", "X": "X", "순위:": "순위", "막대:": "막대", "코트:": "코트", "vs:": "vs"}
scene = []
scenes = []
for i, (sub, frame, scr) in enumerate(rows, 1):
    if frame == "지도":
        scene.append((i, scr))
    else:
        if scene:
            scenes.append(scene)
        scene = []
if scene:
    scenes.append(scene)

for sc in scenes:
    first, last = sc[0][0], sc[-1][0]
    if not 3 <= len(sc) <= 5:
        errs.append(f"지도 장면 {first}~{last}행 {len(sc)}줄 (3~5줄 필요)")
    kinds = set()
    for _, scr in sc:
        for k, v in ELEMS.items():
            if k in scr:
                kinds.add(v)
        body = scr
        for mark in ("낙서", "같은 줄 옆", "아랫줄", "새 장면"):
            body = body.replace(mark, " ")
        body = body.replace("지도", "").replace('"', "").strip()
        # 낙서 텍스트만 추출
        for q in re.findall(r'"([^"]*)"', scr):
            q2 = q
            for k in ("○", "_", "왕관", "순위:", "막대:", "코트:", "vs:", "X"):
                q2 = q2.replace(k, " ")
            q2 = q2.replace("*", " ")
            if re.search(r"[^\x20-\x7E]", q2):
                errs.append(f"{last}행 낙서에 한글/기타 문자: {q}")
            if len(q) > 26:
                warns.append(f"{last}행 낙서 김({len(q)}자): {q}")
    if len(kinds) < 2:
        errs.append(f"지도 장면 {first}~{last}행 요소 {sorted(kinds)} (2종 이상 필요)")
    for one in ("순위", "막대", "코트"):
        c = sum(1 for _, scr in sc if one in scr)
        if c > 1:
            errs.append(f"지도 장면 {first}~{last}행 {one} {c}회 (1회까지)")

# 8. 국가 표기
for i, (sub, frame, scr) in enumerate(rows, 1):
    if frame == "지도":
        if not re.match(r"^(USA|FRANCE|JAPAN|CANADA|CHINA|EU)\b", scr):
            errs.append(f"{i}행 지도 국가 표기 확인: {scr}")

print(f"줄 수: {n} · 사진 {pc} · 지도 {mc} ({pc/n*100:.0f}:{mc/n*100:.0f})")
print(f"지도 장면 {len(scenes)}개 · 사진 자리 {len(groups)}개")
print(f"자막 길이 min/max: {min(len(r[0]) for r in rows)}/{max(len(r[0]) for r in rows)}")
for w in warns:
    print("WARN:", w)
for e in errs:
    print("ERR :", e)
print("RESULT:", "PASS" if not errs else f"FAIL ({len(errs)}건)")
sys.exit(0 if not errs else 1)
