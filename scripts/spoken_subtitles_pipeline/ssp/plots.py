# -*- coding: utf-8 -*-
"""파형-자막 대조 확인 이미지(앞·중간·뒤 4장) 생성."""
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

FONT_CANDIDATES = [
    '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf',
    '/usr/share/fonts/truetype/noto/NotoSansCJKkr-Regular.ttf',
    '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
]


def setup_font(log=print):
    for p in FONT_CANDIDATES:
        if Path(p).exists():
            try:
                fm.fontManager.addfont(p)
                plt.rcParams['font.family'] = 'Noto Sans CJK KR'
                plt.rcParams['axes.unicode_minus'] = False
                return p
            except Exception:
                pass
    log('[경고] 한글 폰트를 찾지 못해 기본 폰트로 이미지를 그립니다(한글 라벨이 깨질 수 있음).')
    plt.rcParams['axes.unicode_minus'] = False
    return None


def default_windows(dur):
    """(이름, t0, t1) 4구간 — 영상 길이에 비례해 자동 선택."""
    f1 = (0.0, min(35.0, dur))
    f2a = min(75.0, max(0.0, dur * 0.30))
    f2b = min(f2a + 50.0, dur)
    mid_a = dur * 0.4525
    mid = (mid_a, min(mid_a + 30.0, dur))
    end_b = max(0.0, dur - 37.5) if dur > 80 else dur
    end_a = max(0.0, end_b - 40.0)
    end = (end_a, end_b)
    out = [('check_front1', f1[0], f1[1]), ('check_front2', f2a, f2b), ('check_mid', mid[0], mid[1]), ('check_end', end[0], end[1])]
    # 너무 짧은 영상에서 역전·중복 구간 정리
    cleaned = []
    for name, t0, t1 in out:
        t0 = max(0.0, min(t0, dur))
        t1 = max(0.0, min(t1, dur))
        if t1 - t0 >= 1.0:
            cleaned.append((name, t0, t1))
    return cleaned


def _draw(ctx, cues, mix, t0, t1, path, title):
    cur = [dict(i=k + 1, s=c['s'], e=c['e'], lines=c['lines']) for k, c in enumerate(cues)]
    vis = [c for c in cur if c['e'] > t0 and c['s'] < t1]
    sr = mix.sr
    a, b = int(t0 * sr), int(t1 * sr)
    x = np.arange(a, b) / sr
    w = mix.slice(t0, t1)
    fig, ax = plt.subplots(2, 1, figsize=(20, 7), height_ratios=[2, 1.1], sharex=True)
    ax[0].plot(x[:len(w)], w, lw=0.3, color='0.3')
    ax[0].set_title(title, fontsize=11)
    for k, c in enumerate(vis):
        s, e = c['s'], c['e']
        ax[0].axvspan(s, e, color='#7fd17f' if k % 2 == 0 else '#b2e0b2', alpha=0.25)
        ax[0].axvline(s, color='green', lw=1.4)
        ax[0].axvline(e, color='gray', lw=0.6, ls=':')
        txt = '#%d %s' % (c['i'], ' / '.join(c['lines'])[:16])
        ax[0].text(s + 0.02, (0.96 - 0.07 * (k % 3)), txt, transform=ax[0].get_xaxis_transform(), fontsize=6.5, color='darkgreen')
    # wl 첫 단어 시작(파란 점선)
    for c in cues[1:]:
        t = c['g'][0]['words'][0]['s']
        if t0 <= t <= t1:
            ax[0].axvline(t, color='blue', lw=0.9, ls='--', alpha=0.8)
            ax[1].axvline(t, color='blue', lw=0.9, ls='--', alpha=0.6)
    # 화자별 파형 피크
    aa, bb = int(t0 * 100), int(t1 * 100)
    bb = min(bb, ctx.N)
    for i, ch in enumerate(ctx.CH):
        ax[1].plot(np.arange(aa, bb) / 100.0, ctx.pk[i, aa:bb] + i * 260, lw=0.7, label=ch)
    ax[1].set_yticks([130 + i * 260 for i in range(len(ctx.CH))])
    ax[1].set_yticklabels(ctx.CH)
    ax[1].legend(loc='upper right', fontsize=8)
    ax[1].set_xlabel('time (s)')
    for axx in ax:
        axx.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig(path, dpi=110)
    plt.close()
    return path


def make_checks(ctx, cues, mix, out_dir, log=print, windows=None):
    """check_front1/front2/mid/end.png 를 out_dir 에 생성."""
    setup_font(log=log)
    out_dir = Path(out_dir)
    dur = mix.duration
    wins = windows or default_windows(dur)
    saved = []
    for name, t0, t1 in wins:
        if name == 'check_front1':
            title = '%.0f-%.0fs: waveform + subs.srt cues(green) + wl first-word starts(blue dashed)' % (t0, t1)
        else:
            title = '%.0f-%.0fs: waveform + subs.srt cues(green) + wl first-word starts(blue dashed)' % (t0, t1)
        p = out_dir / f'{name}.png'
        _draw(ctx, cues, mix, t0, t1, p, title)
        saved.append(p)
        log(f'[png] {p}')
    return saved
