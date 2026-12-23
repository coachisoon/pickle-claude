# -*- coding: utf-8 -*-
"""sound.m4a 디코딩과 100fps RMS(발화 시작점 독립 검증용)."""
import subprocess
from pathlib import Path

import numpy as np

SR = 16000
HOP = 160       # 10ms (100fps) — peaks.bin 과 같은 격자


def decode_audio(m4a, raw_out, sr=SR, ffmpeg='ffmpeg'):
    """sound.m4a -> 16k mono signed 16-bit raw PCM."""
    subprocess.run([ffmpeg, '-v', 'error', '-y', '-i', str(m4a), '-f', 's16le', '-ac', '1', '-ar', str(sr), str(raw_out)],
                   check=True)
    return Path(raw_out)


class AudioMix:
    """혼합 오디오 메모리맵 + 10ms 단위 RMS(dB)."""

    def __init__(self, raw_path, sr=SR, hop=HOP, chunk_frames=20000):
        self.path = Path(raw_path)
        self.sr = sr
        self.hop = hop
        self.mix = np.memmap(self.path, dtype=np.int16, mode='r')
        self.nf = len(self.mix) // hop
        self.rms = np.empty(self.nf, dtype=np.float32)
        for a in range(0, self.nf, chunk_frames):
            b = min(self.nf, a + chunk_frames)
            seg = np.asarray(self.mix[a * hop:b * hop], dtype=np.float32) / 32768.0
            seg = seg.reshape(b - a, hop)
            self.rms[a:b] = 20 * np.log10(np.sqrt((seg ** 2).mean(axis=1)) + 1e-9)
        self.act = self.rms > -52.0
        self.duration = len(self.mix) / sr

    def slice(self, t0, t1):
        """[t0,t1] 구간 파형(float32, -1~1)."""
        a = max(0, int(t0 * self.sr))
        b = min(len(self.mix), int(t1 * self.sr))
        return np.asarray(self.mix[a:b], dtype=np.float32) / 32768.0
