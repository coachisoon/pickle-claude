#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""말자막 v3 공통 파이프라인.

사용 예:
  # 이전 회차 폴더에 바로 덮어쓰기(직전 subs.srt 는 bak/subs_before_pickle.srt 로 자동 백업)
  python3 run_pipeline.py --dir /workspace/saturn-blog/repo/inteep007 --speakers 인팁걸,게스트,친언니

  # 원본 폴더는 건드리지 않고 테스트 출력 폴더에만 쓰기
  python3 run_pipeline.py --dir /workspace/saturn-blog/repo/inteep006 --out ./output_test --dry-run

  # 회차 폴더에 fixes.json 이 있거나 presets/<회차명>.fixes.json 이 있으면 자동 적용
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ssp.audio import decode_audio, AudioMix          # noqa: E402
from ssp.context import Ctx, parse_srt                 # noqa: E402
from ssp.plots import make_checks                      # noqa: E402
from ssp.timeline import build, write_srt, stats       # noqa: E402
from ssp.verify import write_report                    # noqa: E402


def md5_of(path):
    if not path.exists():
        return None
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def resolve_fixes(arg, src: Path):
    if arg:
        p = Path(arg).expanduser()
        if not p.is_absolute():
            p = Path.cwd() / p
        p = p.resolve()
        if not p.exists():
            raise FileNotFoundError(f'--fixes 파일이 없습니다: {p}')
        return p
    for cand in (src / 'fixes.json', ROOT / 'presets' / f'{src.name}.fixes.json'):
        if cand.exists():
            return cand.resolve()
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description='말자막 v3 공통 파이프라인 — 받아쓰기·파형으로 subs.srt 재생성 및 검증')
    ap.add_argument('--dir', required=True, help='회차 폴더 (wl_*.json, peaks.bin, sound.m4a, subs.srt 가 있는 곳)')
    ap.add_argument('--speakers', default=None,
                    help="화자 목록(peaks.bin 채널 행 순서). 예: 인팁걸,게스트,친언니. 생략 시 wl_*.json 자동 탐색·매칭")
    ap.add_argument('--fixes', default=None, help='오인식 교정 사전 JSON 경로 (기본: <회차>/fixes.json, presets/<회차명>.fixes.json 자동)')
    ap.add_argument('--out', default=None, help='출력 폴더 (기본: --dir 와 같은 폴더에 덮어쓰기)')
    ap.add_argument('--dry-run', action='store_true', help='원본 폴더를 수정하지 않고 --out(기본 ./output_test)에만 출력')
    ap.add_argument('--no-png', action='store_true', help='파형-자막 대조 PNG 생성 생략')
    args = ap.parse_args(argv)

    t0 = time.time()
    src = Path(args.dir).expanduser()
    if not src.is_absolute():
        src = Path.cwd() / src
    src = src.resolve()
    if not src.is_dir():
        ap.error(f'회차 폴더가 없습니다: {src}')

    if args.out:
        out = Path(args.out).expanduser()
        if not out.is_absolute():
            out = Path.cwd() / out
        out = out.resolve()
    elif args.dry_run:
        out = (ROOT / 'output_test').resolve()
    else:
        out = src
    if args.dry_run and out == src:
        out = (ROOT / 'output_test').resolve()
    inplace = (out == src)
    out.mkdir(parents=True, exist_ok=True)

    fixes_path = resolve_fixes(args.fixes, src)
    speakers = [s.strip() for s in args.speakers.split(',')] if args.speakers else None

    print(f'[1/5] 입력 로드: {src}')
    ctx = Ctx(src, speakers=speakers, fixes_path=fixes_path)
    print(f'      화자: {", ".join(ctx.CH)} | 파형 {ctx.N / 100.0:.2f}초 | 교정 사전: {fixes_path.name if fixes_path else "없음"}')

    print('[2/5] 의미 단위 분할 · 2줄 동시발화 · 파형 기준 싱크 계산')
    cues = build(ctx)
    st = stats(cues)

    prev_srt = src / 'subs.srt'
    prev_md5 = md5_of(prev_srt)
    prev_count = len(parse_srt(prev_srt)) if prev_srt.exists() else None

    # ---- 백업
    bak_compare = None
    src_bak = src / 'bak' / 'subs_before_pickle.srt'
    if inplace:
        if not src_bak.exists() and prev_srt.exists():
            src_bak.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(prev_srt, src_bak)
            print(f'[backup] {prev_srt.name} -> {src_bak}')
        elif src_bak.exists():
            print(f'[backup] 기존 원본 백업 유지: {src_bak}')
        bak_compare = src_bak if src_bak.exists() else None
    else:
        bak_compare = src_bak if src_bak.exists() else None
    bak_count = len(parse_srt(bak_compare)) if bak_compare else None

    # ---- subs.srt
    out_srt = out / 'subs.srt'
    write_srt(cues, out_srt)
    cur = parse_srt(out_srt)
    if len(cur) != len(cues):
        raise RuntimeError(f'출력 subs.srt 파싱 개수({len(cur)})가 계산한 자막 수({len(cues)})와 다릅니다.')
    out_md5 = md5_of(out_srt)
    print(f'[3/5] subs.srt 생성: {out_srt} ({len(cur)}개, md5 {out_md5})')

    # ---- 오디오 디코딩 (RMS 발화 시작 검증 · 대조 이미지)
    tmpdir = None
    mix = None
    try:
        sound = src / 'sound.m4a'
        if sound.exists():
            tmpdir = tempfile.TemporaryDirectory(prefix='ssp_audio_')
            rawp = Path(tmpdir.name) / 'sound16k.raw'
            decode_audio(sound, rawp)
            mix = AudioMix(rawp)
        else:
            print('[경고] sound.m4a 가 없어 RMS 발화 검증·확인 이미지를 생략합니다.')
    except Exception as e:  # noqa: BLE001
        print(f'[경고] 오디오 디코딩 실패({e}) — RMS 발화 검증·확인 이미지를 생략합니다.')
        mix = None

    try:
        print('[4/5] verify_report.md 작성')
        notes = []
        if not inplace:
            notes.append(f'출력 폴더 `{out}` 에만 기록했습니다. 원본 폴더 `{src}` 는 수정하지 않았습니다.')
        if prev_md5 is not None and prev_md5 == out_md5:
            notes.append('출력 subs.srt 가 실행 전 subs.srt 와 바이트 단위로 동일합니다.')
        report = write_report(ctx, cues, cur, out / 'verify_report.md', bak=bak_compare, prev_count=prev_count,
                              bak_count=bak_count, mix=mix, episode=src.name, extra_notes=notes)

        pngs = []
        if not args.no_png:
            print('[5/5] 파형-자막 대조 이미지 생성')
            if mix is not None:
                pngs = make_checks(ctx, cues, mix, out, log=print)
            else:
                print('[경고] 오디오가 없어 대조 이미지를 생성하지 못했습니다.')
        else:
            print('[5/5] PNG 생성 생략(--no-png)')
    finally:
        if tmpdir is not None:
            tmpdir.cleanup()

    st = stats(cues)
    fail = []
    if st['over31']:
        fail.append(f"31자 초과 {st['over31']}")
    if st['under055']:
        fail.append(f"0.55초 미만 {st['under055']}")
    if st['reversed']:
        fail.append(f"시간 역전 {st['reversed']}")
    if st['overlap']:
        fail.append(f"겹침 {st['overlap']}")
    if st['three_plus']:
        fail.append(f"3줄 이상 {st['three_plus']}")

    print('-' * 60)
    print(f"[done] {src.name}: 자막 {st['cues']}개 ({st['two_line']}개 2줄 동시발화)")
    print(f"       한 줄 최대 {st['chars_max']}자 / 31자 초과 {st['over31']} | 최소 길이 {st['dur_min']:.2f}초 / 0.55초 미만 {st['under055']}")
    print(f"       시간 역전 {st['reversed']} | 겹침 {st['overlap']} | 3줄 이상 {st['three_plus']} | 쉼표 {st['commas']}줄")
    print(f"       싱크: 최소노출 보정 {st['pushed']}개(최대 {st['pushed_max']:.2f}초), 파형 상승점 출처 {sum(1 for c in cues if c['src'].startswith('peak'))}개")
    print(f"       결과: {'규격 통과' if not fail else '위반 — ' + ', '.join(fail)}  ({time.time() - t0:.1f}초)")
    print(f"       출력: {out_srt}")
    print(f"             {out / 'verify_report.md'}" + (f", PNG {len(pngs)}장" if pngs else ''))
    return 0 if not fail else 2


if __name__ == '__main__':
    sys.exit(main())
