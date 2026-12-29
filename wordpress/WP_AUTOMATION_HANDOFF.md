# WordPress 15개 영문 사이트 자동발행 인수인계서

> 최종 갱신: 2026-12-29 11:37 KST (15개 전체 설치 및 검증 완료)

## 1. 운영 사이트 목록 (15개 · 모두 `*.cueration.com`)

| # | slug | URL | 주제 | REST 계정 |
| --- | --- | --- | --- | --- |
| 1 | `aitools` | https://aitools.cueration.com | AI Tools by Profession | `editor` |
| 2 | `saas` | https://saas.cueration.com | Small Business SaaS Guide | `editor` |
| 3 | `wealth` | https://wealth.cueration.com | Life-Stage Finance | `editor` |
| 4 | `ev` | https://ev.cueration.com | EV Ownership Costs | `editor` |
| 5 | `well` | https://well.cueration.com | Ergonomics, Sleep & Home Wellness | `editor` |
| 6 | `tax` | https://tax.cueration.com | Freelancer Tax Deductions | `editor` |
| 7 | `senior` | https://senior.cueration.com | Retirement & Senior Care | `editor` |
| 8 | `pet` | https://pet.cueration.com | Pet Insurance & Vet Costs | `editor` |
| 9 | `homelab` | https://homelab.cueration.com | HomeLab Guides | `editor` |
| 10 | `learn` | https://learn.cueration.com | Career-Switch Courses | `editor` |
| 11 | `insurance` | https://insurance.cueration.com | Insurance & Health Plans | `editor` |
| 12 | `credit` | https://credit.cueration.com | Credit & Business Loans | `editor` |
| 13 | `legal` | https://legal.cueration.com | Everyday Legal & Business Formation | `editor` |
| 14 | `home` | https://home.cueration.com | Home Repair & Remodeling Costs | `editor` |
| 15 | `cyber` | https://cyber.cueration.com | Cybersecurity & Business IT | `editor` |

- **주의**: 앱 비밀번호·토큰은 보안상 이 문서에 포함하지 않았습니다. (`main` 방 `#403` 공개키 암호화 전달 완료)
- **신규 5개(`insurance`~`cyber`)**: 2026-12-29 11:37 기준 WordPress 7.2 · GeneratePress 3.6.1 · 모바일 표 CSS · The SEO Framework · Cache Enabler · 4개 기본 페이지 · 4개 카테고리 · `editor` REST API(200) 모두 설정 및 검증 완료.

## 2. 발행 스케줄 및 규칙 (하루 3회 × 15개 = 45편)

- **발행 시각 (KST)**: 매일 **16:00 / 21:00 / 02:00** (미국 동부 오전·오후·저녁)
- **글 규격**: 1,500~2,500단어 영문 비교/비용/가이드 글, 표는 3~4열 이내(`<figure class="wp-block-table">`), `#1F3C88` 팔레트 차트 이미지(80KB 이하) 포함, TSF 메타(`_genesis_title`, `_genesis_description`) 입력.
- **발행 후 처리**: Cloudflare 캐시 퍼지(`purge_everything`) + 라이브 HTTP 200 확인.
- **코코 측 자동발행 스케줄**: `paused: true`로 중지 상태 유지.
