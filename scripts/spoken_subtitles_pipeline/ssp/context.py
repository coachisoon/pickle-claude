# -*- coding: utf-8 -*-
"""회차 폴더 로딩과 공통 자료구조.

입력 회차 폴더 규격:
  sound.m4a          전체 혼합 오디오 (m4a, 모노)
  peaks.bin          화자별 파형 피크 (uint8, 100프레임/초, 행=화자 채널)
  wl_<화자>.json     화자별 받아쓰기 [[start, end, word, conf], ...]
  subs.srt           직전 자막(1차본). 없어도 새로 생성은 가능
  fixes.json         (선택) 이 회차 전용 오인식 교정 사전
"""
from __future__ import annotations

import json
import re
from itertools import permutations
from pathlib import Path

import numpy as np

FPS = 100          # peaks.bin 1프레임 = 10ms
THR = 8            # 파형 활성 임계값 (peaks uint8 기준)


def _core(s: str) -> str:
    return re.sub(r'[,.?!]+$', '', s.strip()).strip()


def parse_srt(path):
    """SRT -> [{i, s(초), e(초), lines}]"""
    txt = Path(path).read_text(encoding='utf-8-sig').replace('\r\n', '\n')
    out = []
    for b in [x for x in txt.strip().split('\n\n') if x.strip()]:
        lines = b.split('\n')
        if len(lines) < 2:
            continue
        m = re.match(r'(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)', lines[1])
        if not m:
            continue
        g = m.groups()

        def f(gg):
            return (int(gg[0]) * 3600 + int(gg[1]) * 60 + int(gg[2])) * 1000 + int(gg[3])

        out.append(dict(i=int(lines[0]), s=f(g[0:4]) / 1000.0, e=f(g[4:8]) / 1000.0, lines=lines[2:]))
    return out


def fmt_time(ms):
    """밀리초 -> HH:MM:SS,mmm"""
    ms = int(round(ms))
    h = ms // 3600000
    ms %= 3600000
    m = ms // 60000
    ms %= 60000
    s = ms // 1000
    ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _word_fix_apply(raw, fix_words):
    """단어 원문 기반 교정. 값이 None이면 버림, 문자열이면 교체(끝 문장부호 유지)."""
    if not fix_words:
        return raw
    if raw in fix_words:
        return fix_words[raw]
    c = _core(raw)
    if c in fix_words:
        rep = fix_words[c]
        if rep is None:
            return None
        m = re.search(r'[,.;:?!]+$', raw)
        tail = m.group(0) if m else ''
        return rep + tail
    return raw


def _speaker_correlation(pk, wl_data, thr=THR, max_words=400):
    """wl_*.json 의 단어 시간대와 peaks.bin 행의 활성도 상관관계 점수.

    반환: names(정렬), score[i][row] (0~1)
    """
    names = sorted(wl_data)
    rows = pk.shape[0]
    score = np.zeros((len(names), rows), dtype=np.float64)
    for i, name in enumerate(names):
        d = wl_data[name]
        step = max(1, len(d) // max_words)
        sample = d[::step]
        for r in range(rows):
            hit = tot = 0
            for w in sample:
                a = max(0, int(round(w[0] * FPS)))
                b = max(a + 2, int(round(w[1] * FPS)))
                if b > pk.shape[1]:
                    continue
                seg = pk[r, a:b]
                tot += 1
                if float((seg >= thr).mean()) >= 0.30:
                    hit += 1
            score[i, r] = (hit / tot) if tot else 0.0
    return names, score


def load_fixes(path, speakers, log=print):
    """fixes.json 로드.

    형식 A(권장):
      {
        "tokens": {"<화자>": {"<토큰 idx>": "새 텍스트" | null | {"text": "...", "s": 0.0, "e": 0.0}}},
        "words":  {"<받아쓰기 원문>": "새 텍스트" | null}
      }
    형식 B(축약, tokens만):
      {"<화자>": {"<토큰 idx>": "새 텍스트" | null}}
    """
    fix_text, fix_time, fix_words = {}, {}, {}
    if path is None:
        return fix_text, fix_time, fix_words
    raw = json.loads(Path(path).read_text(encoding='utf-8'))
    if isinstance(raw, dict) and ('tokens' in raw or 'words' in raw):
        tokens = raw.get('tokens', {}) or {}
        words = raw.get('words', {}) or {}
    else:
        tokens = raw or {}
        words = {}
    n_text = n_drop = n_time = 0
    for ch, d in tokens.items():
        if ch not in speakers:
            log(f"[경고] fixes: 알 수 없는 화자 '{ch}' 항목은 무시합니다.")
            continue
        for k, v in d.items():
            idx = int(k)
            if v is None:
                fix_text[(ch, idx)] = None
                n_drop += 1
            elif isinstance(v, str):
                fix_text[(ch, idx)] = v
                n_text += 1
            elif isinstance(v, dict):
                if 'text' in v:
                    fix_text[(ch, idx)] = v['text']
                    if v['text'] is None:
                        n_drop += 1
                    else:
                        n_text += 1
                tt = {}
                if v.get('s') is not None:
                    tt['s'] = float(v['s'])
                if v.get('e') is not None:
                    tt['e'] = float(v['e'])
                if tt:
                    fix_time[(ch, idx)] = tt
                    n_time += 1
    fix_words = dict(words)
    log(f"[fixes] {Path(path).name}: 텍스트 교정 {n_text}개, 제외 {n_drop}개, 시간 보정 {n_time}개, 단어 교정 {len(fix_words)}개")
    return fix_text, fix_time, fix_words


class Ctx:
    """한 회차의 입력 일체를 담는 컨텍스트."""

    def __init__(self, base, speakers=None, fixes_path=None, log=print):
        self.base = Path(base)
        self.log = log
        self.fixes_path = Path(fixes_path) if fixes_path else None

        wl_files = sorted(self.base.glob('wl_*.json'))
        if not wl_files:
            raise FileNotFoundError(f"{self.base} 에 wl_*.json 파일이 없습니다.")
        wl_data = {}
        for p in wl_files:
            wl_data[p.stem[3:]] = json.loads(p.read_text(encoding='utf-8'))

        pk_raw = np.fromfile(self.base / 'peaks.bin', dtype=np.uint8)
        if pk_raw.size == 0:
            raise ValueError("peaks.bin 이 비어 있습니다.")

        if speakers:
            speakers = [s.strip() for s in speakers if s.strip()]
            missing = [s for s in speakers if s not in wl_data]
            extra = [s for s in wl_data if s not in speakers]
            if missing:
                raise FileNotFoundError(f"wl_<화자>.json 이 없는 화자: {missing}")
            if extra:
                raise ValueError(f"--speakers 에 빠진 wl_*.json 화자: {extra}")
            rows = len(speakers)
            if pk_raw.size % rows != 0:
                raise ValueError(f"peaks.bin 크기({pk_raw.size})가 화자 수({rows})로 나눠지지 않습니다.")
            self.CH = list(speakers)
            self.pk = pk_raw.reshape(rows, -1).astype(np.float32)
            self.channel_map = {ch: i for i, ch in enumerate(self.CH)}
        else:
            names = sorted(wl_data)
            n = len(names)
            if pk_raw.size % n != 0:
                raise ValueError(f"peaks.bin 크기({pk_raw.size})가 화자 수({n})로 나눠지지 않습니다. --speakers 로 행 순서를 지정하세요.")
            pk = pk_raw.reshape(n, -1).astype(np.float32)
            _, score = _speaker_correlation(pk, wl_data)
            best = None
            for perm in permutations(range(n)):
                val = sum(score[i, perm[i]] for i in range(n))
                if best is None or val > best[0]:
                    best = (val, perm)
            perm = best[1]
            self.CH = [None] * n
            for i, r in enumerate(perm):
                self.CH[r] = names[i]
            self.pk = pk
            self.channel_map = {ch: i for i, ch in enumerate(self.CH)}
            diag = ', '.join(f"{self.CH[r]}→행{r}({score[names.index(self.CH[r]), r]:.2f})" for r in range(n))
            log(f"[speakers] wl_*.json 자동 매칭: {diag}")
            if best[0] / max(1, n) < 0.5:
                log("[경고] 화자-채널 상관관계가 낮습니다. --speakers 로 직접 지정하세요.")

        self.N = self.pk.shape[1]
        self.W = {}
        for c in self.CH:
            rows_ = [dict(s=w[0], e=w[1], w=w[2], c=w[3], ch=c) for w in wl_data[c]]
            rows_.sort(key=lambda x: (x['s'], x['e']))
            self.W[c] = rows_

        self.fix_text, self.fix_time, self.fix_words = load_fixes(self.fixes_path, self.CH, log=log)

    def audio_end(self):
        """마지막으로 살아 있는 받아쓰기 단어의 끝(초) — 영상 자막의 최대 끝 시각."""
        end = 0.0
        for c in self.CH:
            for k, w in enumerate(self.W[c]):
                key = (c, k)
                if key in self.fix_text and self.fix_text[key] is None:
                    continue
                e = self.fix_time.get(key, {}).get('e', w['e'])
                if e > end:
                    end = e
        return end
