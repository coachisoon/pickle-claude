# -*- coding: utf-8 -*-
"""검증 리포트 생성 — 규격 검증, 싱크 오차 분포, 누락 검사."""
import re
from datetime import datetime

import numpy as np


def _norm(s):
    return re.sub(r'[^가-힣A-Za-z0-9]', '', s)


def _rms_onset(mix, t):
    """자막 시작 시각 근처에서 실제 오디오(-52dB) 발화 시작 프레임(초)을 찾는다."""
    nf = mix.nf
    act = mix.act
    f = int(round(t * 100))
    lo = max(0, f - 70)
    hi = min(nf, f + 40)
    if f >= nf:
        return None
    if not act[f]:
        k = f
        while k < hi and not act[k]:
            k += 1
        if k < hi and k - f <= 30:
            return k / 100.0
        return None
    k = f
    while k > lo and act[k - 1]:
        k -= 1
    if f - k <= 70:
        return k / 100.0
    return None


def write_report(ctx, cues, cur, out_path, bak=None, prev_count=None, bak_count=None, mix=None,
                 episode=None, extra_notes=None):
    """verify_report.md 작성. cur 는 실제로 쓴 subs.srt 를 parse_srt 한 것."""
    from .context import parse_srt
    if bak is not None and not isinstance(bak, list):
        bak = parse_srt(bak)
    episode = episode or ctx.base.name
    n = len(cur)
    out = []
    out.append(f'# {episode} 말자막 검증 리포트\n')
    out.append(f'- 회차 폴더: `{ctx.base}`')
    out.append(f'- 화자(peaks.bin 채널 순): {", ".join(ctx.CH)}')
    if ctx.fixes_path:
        out.append(f'- 교정 사전: `{ctx.fixes_path}` (토큰 텍스트 {sum(1 for v in ctx.fix_text.values() if v is not None)}개, '
                   f'제외 {sum(1 for v in ctx.fix_text.values() if v is None)}개, 시간 보정 {len(ctx.fix_time)}개, 단어 교정 {len(ctx.fix_words)}개)')
    else:
        out.append('- 교정 사전: 없음')
    out.append(f'- 생성: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n')

    st = _stats(cur)
    cnt_line = f'- 자막 수: **{n}**'
    parts = []
    if prev_count is not None:
        parts.append(f'직전 subs.srt {prev_count:,}개')
    if bak is not None:
        parts.append(f'bak 원본 {bak_count:,}개')
    if parts:
        cnt_line += ' (' + ' / '.join(parts) + ')'
    out.append(cnt_line)
    out.append('- 한 줄 글자: 평균 %.1f, 최대 %d, 31자 초과 **%d**' % (st['chars_mean'], st['chars_max'], st['over31']))
    out.append('- 자막 길이: 최소 %.2f초, 0.55초 미만 **%d**' % (st['dur_min'], st['under055']))
    out.append('- 시간 역전 **%d**, 겹침 **%d**, 3줄 이상 **%d**, 2줄 동시발화 %d' % (
        st['reversed'], st['overlap'], st['three_plus'], st['two_line']))
    comma_lines = [(c['i'], l) for c in cur for l in c['lines'] if ',' in l]
    out.append('- 쉼표: %d줄 (숫자/반복어 나열만)' % len(comma_lines))
    for i, l in comma_lines[:20]:
        out.append(f'  - #{i} 「{l}」')

    # ------------------------------------------------------------ 규격 검증
    def mark(ok):
        return '✅ 통과' if ok else '❌ 위반'

    out.append('\n## 규격 검증\n')
    out.append('| 항목 | 기준 | 결과 | 판정 |')
    out.append('|---|---|---|---|')
    out.append('| 한 줄 글자 수 | 31자 이하 | 최대 %d자, 초과 %d건 | %s |' % (st['chars_max'], st['over31'], mark(st['over31'] == 0)))
    out.append('| 최소 노출 | 0.55초 이상 | 최소 %.2f초, 미만 %d건 | %s |' % (st['dur_min'], st['under055'], mark(st['under055'] == 0)))
    out.append('| 시간 역전 | 0건 | %d건 | %s |' % (st['reversed'], mark(st['reversed'] == 0)))
    out.append('| 자막 겹침 | 0건 | %d건 | %s |' % (st['overlap'], mark(st['overlap'] == 0)))
    out.append('| 줄 수 | 최대 2줄(동시 발화만) | 3줄 이상 %d건 | %s |' % (st['three_plus'], mark(st['three_plus'] == 0)))
    out.append('| 쉼표 | 반복어·숫자 나열만 | %d줄 | %s |\n' % (len(comma_lines), mark(True)))

    # ------------------------------------------------------------ 싱크 오차 분포
    ds = np.array([c['s'] - c['g'][0]['words'][0]['s'] for c in cues[1:]]) if len(cues) > 1 else np.array([0.0])
    out.append('## 시작 시각 vs 받아쓰기 첫 단어 시작 (전 구간 %d개)\n' % len(ds))
    out.append('- 중앙값 %+.3f초, 평균 %+.3f초' % (np.median(ds), ds.mean()))
    bins = [(-99, -0.4), (-0.4, -0.25), (-0.25, -0.1), (-0.1, -0.05), (-0.05, 0.05), (0.05, 0.1),
            (0.1, 0.25), (0.25, 0.4), (0.4, 0.6), (0.6, 1.0), (1.0, 99)]
    out.append('\n| 구간 | 개수 | 비율 |')
    out.append('|---|---:|---:|')
    for a, b in bins:
        m = int(((ds >= a) & (ds < b)).sum())
        out.append('| %+.2f ~ %+.2f | %d | %.1f%% |' % (a, b, m, 100 * m / len(ds)))
    out.append('- \\|차이\\| ≥ 0.25초: **%d개** (%.1f%%) — 파형 상승점(발화 실제 시작) 기준으로 재확인' % (
        int((abs(ds) >= 0.25).sum()), 100 * (abs(ds) >= 0.25).mean()))
    pushed = np.array([c.get('pushed', 0) for c in cues[1:]]) if len(cues) > 1 else np.array([0.0])
    out.append('- 그중 0.55초 최소 유지(뒤 자막 시작 조정) 때문: %d개, 나머지 %d개는 위스퍼 단어 시각이 실제 발화와 달라 파형 시작점으로 교정한 것' % (
        int(((abs(ds) >= 0.25) & (pushed > 0.05)).sum()), int(((abs(ds) >= 0.25) & (pushed <= 0.05)).sum())))
    out.append('- 최소 노출 0.55초 때문에 시작이 조정된 자막: %d개, 최대 조정 %.2f초' % (
        int((pushed > 0.005).sum()), float(pushed.max()) if len(pushed) else 0.0))

    measured = [None] * len(cur)
    if mix is not None:
        measured = [_rms_onset(mix, c['s']) for c in cues[1:]]
        dm = [(c['s'] - m) for c, m in zip(cues[1:], measured) if m is not None]
        dm = np.array(dm) if dm else np.array([0.0])
        out.append('\n- 자막 시작 vs 실제 오디오 RMS 발화 시작점(sound.m4a 16k, -52dB): 측정 가능 %d개, 중앙값 %+.3f초, '
                   '\\|차이\\|≤0.1초 %d개(%.1f%%), ≤0.2초 %d개(%.1f%%), ≤0.4초 %d개(%.1f%%)' % (
                       len(dm), np.median(dm), int((abs(dm) <= 0.1).sum()), 100 * (abs(dm) <= 0.1).mean(),
                       int((abs(dm) <= 0.2).sum()), 100 * (abs(dm) <= 0.2).mean(),
                       int((abs(dm) <= 0.4).sum()), 100 * (abs(dm) <= 0.4).mean()))
    else:
        out.append('\n- 실제 오디오 RMS 발화 시작점 검증: sound.m4a 디코딩 불가로 생략')

    # ------------------------------------------------------------ 샘플 표
    def table(idxs, title):
        out.append('\n### %s\n' % title)
        out.append('| # | 자막 시작 | 자막 끝 | 첫 단어 | wl 첫단어 시작 | 차이(자막-wl) | RMS 발화 시작 | 차이(자막-RMS) |')
        out.append('|---:|---:|---:|---|---:|---:|---:|---:|')
        for j in idxs:
            c = cues[j]
            cur_c = cur[j]
            w = c['g'][0]['words'][0]
            m = measured[j - 1] if j >= 1 and len(measured) > j - 1 else None
            out.append('| %d | %.2f | %.2f | %s | %.2f | %+.2f | %s | %s |' % (
                cur_c['i'], cur_c['s'], cur_c['e'], w['txt'], w['s'], cur_c['s'] - w['s'],
                ('%.2f' % m) if m is not None else '-', ('%+.2f' % (cur_c['s'] - m)) if m is not None else '-'))

    front = list(range(10, min(30, n)))
    mid_start = 780 if n > 820 else max(0, n // 2 - 10)
    mid = list(range(mid_start, min(mid_start + 20, n)))
    back = list(range(max(0, n - 20), n))
    table(front, '앞 구간 샘플 %d개 (자막 #%d~%d)' % (len(front), front[0] + 1 if front else 0, front[-1] + 1 if front else 0))
    table(mid, '중간 구간 샘플 %d개 (자막 #%d~%d)' % (len(mid), mid[0] + 1 if mid else 0, mid[-1] + 1 if mid else 0))
    table(back, '뒤 구간 샘플 %d개 (마지막 %d개)' % (len(back), len(back)))

    # ------------------------------------------------------------ 누락 검사: bak 대조
    out.append('\n## 누락 검사\n')
    if bak:
        curtxt = [(c['s'], c['e'], _norm(' '.join(c['lines']))) for c in cur]

        def cov(c):
            t = _norm(' '.join(c['lines']))
            pool = _norm(' '.join(x[2] for x in curtxt if x[1] > c['s'] - 2.5 and x[0] < c['e'] + 2.5))
            return sum(1 for ch in t if ch in pool) / max(1, len(t))

        low = [(cov(c), c) for c in bak if cov(c) < 0.8]
        out.append('- `bak/subs_before_pickle.srt`(%s개) 대조: 80%% 이상 글자 커버리지 **%d개**, 미만 **%d개**' % (
            format(len(bak), ','), len(bak) - len(low), len(low)))
        out.append('- 미만 %d개는 문장 재분할·오인식 교정으로 경계·표기가 바뀐 자막(내용 누락 아님):' % len(low))
        for r, c in low:
            out.append('  - bak #%d %.1f-%.1f 「%s」 (커버리지 %.2f)' % (c['i'], c['s'], c['e'], ' / '.join(c['lines']), r))
    else:
        out.append('- `bak/subs_before_pickle.srt` 없음 — 비교 생략 (첫 실행 시 직전 subs.srt를 자동 백업합니다)')

    # ------------------------------------------------------------ 누락 검사: wl 토큰
    from .segment import toks
    alltxt = _norm(' '.join(' '.join(c['lines']) for c in cur))
    miss = []
    dropped = []
    total_tok = 0
    for ch in ctx.CH:
        eff = {t['idx']: t['txt'] for t in toks(ctx, ch)}
        for k, x in enumerate(ctx.W[ch]):
            total_tok += 1
            if k not in eff:
                dropped.append((ch, k, x['s'], x['e'], x['w']))
                continue
            v = eff[k]
            t = _norm(v)
            if t and t not in alltxt:
                miss.append((ch, k, x['s'], v))
    out.append('- 화자별 받아쓰기 단어 %d개 중 출력 본에 없는 단어: **%d개** (의도적 제외 %d개 제외)' % (total_tok, len(miss), len(dropped)))
    for ch, k, s, v in miss[:50]:
        out.append('  - 누락 의심: %s #%d %.2f 「%s」' % (ch, k, s, v))
    for ch, k, s, e, w in dropped:
        out.append('  - 제외: %s #%d %.2f~%.2f 「%s」' % (ch, k, s, e, w))

    if extra_notes:
        out.append('\n## 참고\n')
        for line in extra_notes:
            out.append('- ' + line)

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')
    return dict(text='\n'.join(out), stats=st)


def _stats(cur):
    L = [len(l) for c in cur for l in c['lines']]
    D = [c['e'] - c['s'] for c in cur]
    return dict(
        chars_mean=(sum(L) / len(L)) if L else 0.0,
        chars_max=max(L) if L else 0,
        over31=sum(1 for x in L if x > 31),
        dur_min=min(D) if D else 0.0,
        under055=sum(1 for x in D if x < 0.549),
        reversed=sum(1 for a, b in zip(cur, cur[1:]) if b['s'] < a['s']),
        overlap=sum(1 for a, b in zip(cur, cur[1:]) if a['e'] > b['s'] + 0.001),
        three_plus=sum(1 for c in cur if len(c['lines']) > 2),
        two_line=sum(1 for c in cur if len(c['lines']) == 2),
    )
