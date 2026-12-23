# -*- coding: utf-8 -*-
"""파형 상승점(onset) 기반 싱크 검출."""
from .context import FPS, THR


def active_runs(ctx, ch, t0, t1, thr=THR, gap=0.05, minlen=2):
    """[t0,t1] 구간에서 그 화자 채널이 thr 이상으로 활성인 구간 목록(초)."""
    i = ctx.CH.index(ch)
    a = max(0, int(round(t0 * FPS)))
    b = min(ctx.N, int(round(t1 * FPS)))
    if b <= a:
        return []
    x = ctx.pk[i, a:b] >= thr
    out = []
    j = 0
    n = len(x)
    gg = int(round(gap * FPS))
    while j < n:
        if x[j]:
            k = j
            last = j
            while k < n:
                if x[k]:
                    last = k
                elif k - last > gg:
                    break
                k += 1
            if last - j + 1 >= minlen:
                out.append((round((a + j) / FPS, 2), round((a + last + 1) / FPS, 2)))
            j = last + 1
        else:
            j += 1
    return out


def pick_run2(rr, ws, we):
    """단어 [ws,we] 와 가장 잘 맞는 활성 구간을 고른다(단어는 run의 시작 쪽)."""
    we2 = max(we, ws + 0.20)
    need = max(0.05, 0.30 * min(we2 - ws, 0.8))
    cand = []
    cand_short = []
    for s, e in rr:
        ov = min(e, we2) - max(s, ws)
        if ov >= need:
            (cand if (e - s) >= 0.18 else cand_short).append((s, e))
    if cand:
        return min(cand, key=lambda r: r[0])
    if cand_short:
        return min(cand_short, key=lambda r: r[0])
    after = [r for r in rr if ws - 0.15 <= r[0] <= we2 + 0.9 and (r[1] - r[0]) >= 0.18]
    if after:
        return min(after, key=lambda r: r[0])
    after = [r for r in rr if ws - 0.15 <= r[0] <= we2 + 0.9 and (r[1] - r[0]) >= 0.06]
    if after:
        return min(after, key=lambda r: r[0])
    return None


def onset2(ctx, ch, ws, we):
    """첫 단어의 실제 발화 시작(초). 파형 우선, 연속 발화로 경계가 없으면 wl 시작점."""
    rr = active_runs(ctx, ch, ws - 0.75, max(we, ws + 0.2) + 0.75)
    r = pick_run2(rr, ws, we)
    if r is None:
        return ws, 'wl'
    s, e = r
    if s <= ws - 0.45:
        return ws, 'wl(연속)'
    return s, 'peak'


def run_end_of(ctx, ch, ws, we):
    """그 단어가 속한 발화 run의 끝(초)."""
    rr = active_runs(ctx, ch, max(0, ws - 0.25), max(we, ws + 0.2) + 0.9)
    r = pick_run2(rr, ws, we)
    if r is None:
        return None
    return r[1]
