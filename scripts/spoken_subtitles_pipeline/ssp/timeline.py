# -*- coding: utf-8 -*-
"""동시 발화 2줄 묶기 + 자막 타임라인 확정.

싱크 규칙(v3):
  - 시작 = 그 자막 첫 단어의 '파형 상승점'(onset2). 앞 자막 때문에 뒤로 밀지 않는다.
    (단, 최소 노출 0.55초를 지키기 위해 앞 자막 시작 + 0.55초보다 이르면 그만큼만 늦춘다 → pushed)
  - 끝 = 다음 자막 시작 전, 전 채널 파형의 마지막 발화 지점 + 0.25초(또는 다음 시작까지).
    다음 자막 시작과 1초 미만으로 떨어지면 다음 시작 시각까지 붙여 화면에 유지한다.
  - 첫 자막은 0.00초 시작.
  - 의미 단위 끊기 공통 룰 ⑤: 앞 자막 끝 연장(0.55초 최소 노출) 시 다음 줄 시작을 뒤로 밀지 않는다.
    (다음 줄 시작 = 실제 발화 시작 기준. 단 최소 노출을 지키기 위한 0.55초 보정만 예외 → pushed)
"""
import numpy as np

from .context import fmt_time, FPS, THR
from .segment import make_units3
from .onsets import onset2, run_end_of

MIN_CUE = 0.55


def overlap(a, b):
    return min(a['e'], b['e']) - max(a['s'], b['s'])


def group_units(u, min_ov=0.30, min_start=0.20, max_next_len=24):
    """동시 발화 2줄 자막: 바로 뒤 유닛이 다른 화자이고 충분히 겹칠 때만 [윗줄, 아랫줄]."""
    groups = []
    i = 0
    n = len(u)
    while i < n:
        cur = u[i]
        if i + 1 < n:
            nxt = u[i + 1]
            ov = overlap(cur, nxt)
            if (nxt['ch'] != cur['ch'] and ov >= min_ov and nxt['s'] >= cur['s'] + min_start
                    and nxt['s'] < cur['e'] - 0.02 and len(nxt['txt']) <= max_next_len):
                groups.append([cur, nxt])
                i += 2
                continue
        groups.append([cur])
        i += 1
    return groups


def speech_end(ctx, group):
    """그룹(1~2줄)의 마지막 발화가 실제로 끝나는 지점(초)."""
    ends = []
    for un in group:
        lw = un['words'][-1]
        e = run_end_of(ctx, un['ch'], lw['s'], lw['e'])
        if e is None or e < lw['e'] - 0.3:
            e = lw['e'] + 0.12
        e = min(e, lw['e'] + 0.6)
        ends.append(e)
    return max(ends)


def build_cues(ctx):
    """unit 그룹 -> 시작 시각(S), 출처(SRC), 발화 끝(SP)."""
    u = make_units3(ctx)
    g = group_units(u)
    n = len(g)
    S = [0.0] * n
    SRC = [''] * n
    SP = [0.0] * n
    for k, gr in enumerate(g):
        fw = gr[0]['words'][0]
        if k == 0:
            s, src = 0.0, 'first'
        else:
            s, src = onset2(ctx, fw['ch'], fw['s'], fw['e'])
        S[k] = s
        SRC[k] = src
        SP[k] = speech_end(ctx, gr)
    # 같은 화자 직전 자막과 같은 발화 덩어리에서 시작하면 onset이 겹침 -> wl 시작점 사용
    for k in range(1, n):
        if S[k] <= S[k - 1] + 0.02 and g[k][0]['ch'] == g[k - 1][0]['ch']:
            fw = g[k][0]['words'][0]
            S[k] = fw['s']
            SRC[k] = 'wl(연속2)'
    return g, S, SRC, SP


def build(ctx):
    """최종 자막 큐 목록 [{g, s, e, s_raw, src, sp_end, pushed, lines}, ...]."""
    g, S, SRC, SP = build_cues(ctx)
    n = len(g)
    order = sorted(range(n), key=lambda k: (S[k], k))
    cues = []
    for k in order:
        cues.append(dict(g=g[k], s_raw=S[k], src=SRC[k], sp_end=SP[k]))
    audio_end = ctx.audio_end()

    # 0.55초 최소 유지 — 앞 자막 시작 + 0.55를 넘기도록(연쇄 밀림 최소화)
    if cues:
        cues[0]['s'] = 0.0
        cues[0]['pushed'] = 0.0
    else:
        return cues
    for j in range(1, len(cues)):
        if cues[j]['s_raw'] < cues[j - 1]['s'] + MIN_CUE:
            cues[j]['s'] = cues[j - 1]['s'] + MIN_CUE
            cues[j]['pushed'] = cues[j]['s'] - cues[j]['s_raw']
        else:
            cues[j]['s'] = cues[j]['s_raw']
            cues[j]['pushed'] = 0.0

    # 끝 시각 — 다음 자막 시작 전 실제 발화(전 채널 파형)가 끝난 지점 기준
    def last_active_before(t_limit, lookback=15.0):
        b = max(0, min(ctx.N, int(round(t_limit * FPS))))
        a = max(0, b - int(lookback * FPS))
        if b <= a:
            return None
        seg = ctx.pk[:, a:b].max(axis=0)
        idx = np.nonzero(seg >= THR)[0]
        if len(idx) == 0:
            return None
        return (a + int(idx[-1]) + 1) / 100.0

    for j, c in enumerate(cues):
        nxt = cues[j + 1]['s'] if j + 1 < len(cues) else audio_end
        last = last_active_before(nxt - 0.02)
        if last is None or last < c['s'] - 0.1:
            last = c['sp_end']
        if nxt - last < 1.0:
            c['e'] = nxt
        else:
            c['e'] = min(nxt, max(last + 0.25, c['s'] + MIN_CUE))
        if c['e'] - c['s'] < MIN_CUE - 1e-9:
            c['e'] = min(nxt, c['s'] + MIN_CUE)

    # 마지막 자막은 최대 끝(audio_end)이 첫 단어 끝과 같아 0.55초에 못 미칠 수 있다 → 파형 길이 안에서 0.55초까지 늘린다
    if cues and cues[-1]['e'] - cues[-1]['s'] < MIN_CUE - 1e-9:
        cues[-1]['e'] = min(ctx.N / 100.0, cues[-1]['s'] + MIN_CUE)

    for c in cues:
        c['lines'] = [c['g'][0]['txt']] + ['- ' + x['txt'] for x in c['g'][1:]]
    return cues


def write_srt(cues, path):
    parts = []
    for i, c in enumerate(cues, 1):
        parts.append('%d\n%s --> %s\n%s' % (i, fmt_time(c['s'] * 1000), fmt_time(c['e'] * 1000), '\n'.join(c['lines'])))
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(parts) + '\n\n')


def stats(cues):
    """규격 검증 요약."""
    n = len(cues)
    L = [len(l) for c in cues for l in c['lines']]
    D = [c['e'] - c['s'] for c in cues]
    return dict(
        cues=n,
        chars_mean=(sum(L) / len(L)) if L else 0.0,
        chars_max=max(L) if L else 0,
        over31=sum(1 for x in L if x > 31),
        dur_min=min(D) if D else 0.0,
        under055=sum(1 for x in D if x < 0.549),
        reversed=sum(1 for a, b in zip(cues, cues[1:]) if b['s'] < a['s']),
        overlap=sum(1 for a, b in zip(cues, cues[1:]) if a['e'] > b['s'] + 0.001),
        three_plus=sum(1 for c in cues if len(c['lines']) > 2),
        two_line=sum(1 for c in cues if len(c['lines']) == 2),
        commas=sum(1 for c in cues for l in c['lines'] if ',' in l),
        pushed=sum(1 for c in cues if c.get('pushed', 0) > 0.005),
        pushed_max=max([c.get('pushed', 0) for c in cues], default=0.0),
    )
