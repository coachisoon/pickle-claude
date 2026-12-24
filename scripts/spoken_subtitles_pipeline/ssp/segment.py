# -*- coding: utf-8 -*-
"""v3 문장·의미 단위 분할 — 받아쓰기 토큰 -> 자막 단위(unit).

규칙 요약:
  - 오인식 교정 사전(fixes)을 토큰에 먼저 적용
  - 문장 종결(~요/다/죠/까/야/네, .?!), 담화 표지(근데/그래서…), 긴 쉼(≥0.60s), 쉼표 뒤 쉼에서 1차 분절
  - 31자 초과 시 DP로 의미 경계를 골라 재분할 (조사·관형사형·의존명사 앞에서 자르지 않음)
  - 끊긴 조각(≤3자 비종결, '그/이/저' 등)은 같은 화자 이웃과 합침

의미 단위 끊기 공통 룰(모든 회차 공통, 12-24 고정):
  ① 한 줄 최대 31자 이내(초과 병합 금지, 필요 시 2~3줄 의미 단위로 재분할)
  ② 관형어·부사·주어를 바로 뒤 피수식어·서술어와 찢지 않기 (예: `특별 스페셜` / `게스트` 금지)
  ③ 동일 단어 반복이 화자·쉼 경계에 걸리면 앞/뒤 의미에 맞춰 분리 (예: #38~#39 크리에이터)
  ④ `wl_*.json`으로 화자를 직접 확인한 뒤, 말 끝 맞장구·짧은 대답은 아랫줄 `- `로 분리
"""
import re

from .context import _word_fix_apply
from .text import (core, STARTERS, WEAK, render_txt, is_final_word, is_fragment,
                   STARTERS2, MODIF_RE, MODIF_WHITELIST, ADV2, JOSA_RE, CONN_RE,
                   STRONG_FINAL, DEP_PREV, DEP_NEXT, ATTACH_NEXT, NOUN_N, _ends_n, COUNTERS)

MAXLEN = 31


# ---------------------------------------------------------------- 토큰
def toks(ctx, c):
    """wl_<c>.json 토큰 목록 -> 교정·시간 보정을 적용한 토큰 목록."""
    out = []
    for k, w in enumerate(ctx.W[c]):
        key = (c, k)
        if key in ctx.fix_text:
            v = ctx.fix_text[key]
        elif ctx.fix_words:
            v = _word_fix_apply(w['w'], ctx.fix_words)
        else:
            v = w['w']
        if v is None:
            continue
        s, e = w['s'], w['e']
        tt = ctx.fix_time.get(key)
        if tt:
            if 's' in tt:
                s = tt['s']
            if 'e' in tt:
                e = tt['e']
        out.append(dict(idx=k, ch=c, s=s, e=e, c=w['c'], raw=w['w'], txt=v, pgap=0.0))
    return out


# ---------------------------------------------------------------- 경계 점수
def dscore3(part, i):
    """dp_split 경계 점수(클수록 자르기 좋다). part[i-1] 뒤 / part[i] 앞."""
    prev_raw = part[i - 1]['txt'].strip()
    next_raw = part[i]['txt'].strip()
    prev_w = core(prev_raw)
    next_w = core(next_raw)
    gap = part[i]['s'] - part[i - 1]['e']
    pg = max([part[i].get('pgap', 0.0)] + [t.get('pgap', 0.0) for t in part[i:min(len(part), i + 2)]])
    gap = max(gap, pg)
    sc = 0.0
    if prev_raw.endswith(','):
        sc += 2.0
    if gap >= 0.60:
        sc += 3.0
    elif gap >= 0.35:
        sc += 2.0
    elif gap >= 0.15:
        sc += 0.8
    if next_w in STARTERS2:
        sc += 2.2
    if STRONG_FINAL.search(prev_w) and len(prev_w) >= 2:
        sc += 2.5
    elif CONN_RE.search(prev_w) and len(prev_w) >= 2:
        sc += 1.4
    if prev_w.endswith('의'):
        sc -= 3.5
    if prev_w in ADV2:
        sc -= 8.0
    if prev_w in DEP_PREV or prev_w in COUNTERS:
        sc -= 8.0
    if prev_w in ('하나', '둘', '셋', '넷', '다섯', '여섯', '일곱', '여덟', '아홉', '열', '몇', '여러', '많은', '적은'):
        sc -= 5.0
    if next_w in DEP_NEXT or next_w in COUNTERS:
        sc -= 7.0
    if next_w in ATTACH_NEXT:
        sc -= 6.0
    # 조사 끝 — 명사 뒤 조사에서 자르면 어색
    if JOSA_RE.search(prev_w) and len(prev_w) >= 2 and prev_w not in MODIF_WHITELIST and prev_w not in (
            '그래서', '근데', '이제', '아니', '진짜', '그냥', '같이', '여기', '거기', '저기', '그렇게', '이렇게', '저렇게',
            '어떻게', '그거', '이거', '저거'):
        sc -= 6.0
    # 부사형(-게, -히) 끝에서 자르면 뒤 동사를 떼놓게 됨
    if prev_w.endswith(('게', '히', '스레')) and len(prev_w) >= 2 and prev_w not in MODIF_WHITELIST and prev_w not in ADV2:
        sc -= 5.0
    # 보조동사 연결(고 있다, 지 못하다, 아 주다 …) 앞에서 자르지 않기
    if prev_w.endswith(('고', '어', '아', '여', '지', '게')) and next_w.startswith(('있', '없', '계', '싶', '보', '주', '놓', '두', '버', '드', '말', '않', '못')):
        sc -= 4.0
    # 관형사형 끝 — 뒤 명사를 떼놓으면 안 됨
    if (MODIF_RE.search(prev_w) or _ends_n(prev_w)) and len(prev_w) >= 2 and prev_w not in MODIF_WHITELIST and prev_w not in ADV2 and prev_w not in NOUN_N:
        sc -= 8.0
    return sc


def dp_split3(part, maxlen=MAXLEN):
    """31자 이하가 되도록 토큰 경계에서 최적 분할(자막 수 최소화 + 의미 경계 우대)."""
    txt = render_txt(part)
    if len(txt) <= maxlen:
        return [part]
    n = len(part)
    NEG = -1e15
    best = [(NEG, None)] * (n + 1)
    best[0] = (0.0, None)
    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            seg = render_txt(part[i:j])
            L = len(seg)
            if L > maxlen:
                break
            if best[i][0] <= NEG / 2:
                continue
            sc = 0.0
            if L < 5:
                sc -= (5 - L) * 3.0
            elif L < 10:
                sc -= (10 - L) * 1.0
            elif L > 27:
                sc -= (L - 27) * 2.0
            if i > 0:
                sc += dscore3(part, i) - 1.2   # 자막 수 최소화(과다 분할 방지)
            tot = best[i][0] + sc
            if tot > best[j][0]:
                best[j] = (tot, i)
    if best[n][1] is None:
        return [part]
    cuts = []
    j = n
    while j > 0:
        i = best[j][1]
        if i > 0:
            cuts.append(i)
        j = i
    cuts = sorted(set(cuts))
    out = []
    prev = 0
    for c in cuts + [n]:
        out.append(part[prev:c])
        prev = c
    return out


def split_points3(tk, gap_split=0.60, comma_gap=0.25):
    """1차 분절 경계 index 목록(앞 토큰 기준)."""
    cuts = []
    n = len(tk)
    for i in range(1, n):
        prev, nxt = tk[i - 1], tk[i]
        gap = max(nxt['s'] - prev['e'], nxt.get('pgap', 0.0))
        ptxt = prev['txt'].strip()
        pcore = core(ptxt)
        ncore = core(nxt['txt'])
        cut = False
        if re.search(r'[.?!]$', ptxt):
            cut = True
        elif ncore in STARTERS and pcore not in WEAK and len(pcore) > 0:
            cut = dscore3(tk, i) > 0.0
        elif is_final_word(ptxt):
            if ncore in ('네', '명', '개', '번', '살', '시', '달', '가지', '마리', '권', '잔', '끼', '년', '월', '일', '주', '시간', '분', '초', '층', '대') and pcore == '네':
                cut = False
            elif pcore in WEAK:
                cut = False
            else:
                cut = True
        if not cut and gap >= gap_split:
            cut = True
        if not cut and ptxt.endswith(',') and gap >= comma_gap:
            cut = True
        if cut:
            cuts.append(i)
    return cuts


def build_units3(ctx, ch, gap_split=0.60):
    """한 화자의 토큰을 1차 분절 단위로 묶는다."""
    tk = toks(ctx, ch)
    cuts = split_points3(tk, gap_split=gap_split)
    bounds = [0] + cuts + [len(tk)]
    units = []
    for a, b in zip(bounds, bounds[1:]):
        part = tk[a:b]
        if not part:
            continue
        txt = render_txt(part)
        if not txt:
            continue
        units.append(dict(ch=ch, words=part, s=part[0]['s'], e=max(t['e'] for t in part), txt=txt))
    return units


def repair_fragments3(units, maxgap=2.8, maxlen=31):
    """끊긴 조각을 같은 화자 이웃과 합친다 (의미 단위 보정)."""
    us = list(units)
    changed = True
    while changed:
        changed = False
        for i, u in enumerate(us):
            if not is_fragment(u):
                continue
            if i + 1 < len(us):
                v = us[i + 1]
                comb = u['txt'] + ' ' + v['txt']
                fgap = 5.0 if len(u['txt']) >= 2 else maxgap
                if len(comb) <= maxlen and (v['s'] - u['e']) <= fgap and (max(x['e'] for x in v['words']) - u['s']) <= 6.0:
                    us[i] = dict(ch=u['ch'], words=u['words'] + v['words'], s=u['s'],
                                 e=max(x['e'] for x in v['words']), txt=comb)
                    del us[i + 1]
                    changed = True
                    break
    return us


def make_units3(ctx, repair=True):
    """전 화자 자막 단위 목록(시간순)."""
    units = []
    for c in ctx.CH:
        raw = []
        for u in build_units3(ctx, c):
            for part in dp_split3(u['words']):
                txt = render_txt(part)
                if not txt:
                    continue
                raw.append(dict(ch=c, words=part, s=part[0]['s'], e=max(t['e'] for t in part), txt=txt))
        if repair:
            raw = repair_fragments3(raw)
        units += raw
    units.sort(key=lambda x: (x['s'], ctx.CH.index(x['ch'])))
    return units
