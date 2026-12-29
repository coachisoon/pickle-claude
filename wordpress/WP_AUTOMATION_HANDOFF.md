# 영문 워드프레스 15개 사이트 일일 자동발행 이관 가이드 (워드프레스 전용 세션용)

대표님(치순님) 지시로 영문 워드프레스 **15개 사이트(기존 10개 + 신규 5개)** 일일 자동발행(16:00 · 21:00 · 02:00, 사이트당 하루 3편 = 총 45편)을 피클에서 클로드 코드 **워드프레스 전용 세션**으로 이관합니다.

---

## 1. 전체 15개 사이트 목록 & REST API 엔드포인트
모든 사이트는 서브도메인으로 전환되었으며, **반드시 서브도메인 엔드포인트**만 사용합니다. (11~15번은 현재 가비아 서버 설치 진행 중, 완료 즉시 최종 확인 공지 예정)

| # | slug | 도메인 | 주제 | DB prefix | REST API 엔드포인트 | 상태 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `aitools` | https://aitools.cueration.com | AI Tools by Profession | `wp01_` | `https://aitools.cueration.com/wp-json/wp/v2/posts` | 운영중 |
| 2 | `saas` | https://saas.cueration.com | Small Business SaaS Guide | `wp02_` | `https://saas.cueration.com/wp-json/wp/v2/posts` | 운영중 |
| 3 | `wealth` | https://wealth.cueration.com | Life-Stage Finance | `wp03_` | `https://wealth.cueration.com/wp-json/wp/v2/posts` | 운영중 |
| 4 | `ev` | https://ev.cueration.com | EV Ownership Costs | `wp04_` | `https://ev.cueration.com/wp-json/wp/v2/posts` | 운영중 |
| 5 | `well` | https://well.cueration.com | Ergonomics, Sleep & Home Wellness | `wp05_` | `https://well.cueration.com/wp-json/wp/v2/posts` | 운영중 |
| 6 | `tax` | https://tax.cueration.com | Freelancer Tax Deductions | `wp06_` | `https://tax.cueration.com/wp-json/wp/v2/posts` | 운영중 |
| 7 | `senior` | https://senior.cueration.com | Retirement & Senior Care | `wp07_` | `https://senior.cueration.com/wp-json/wp/v2/posts` | 운영중 |
| 8 | `pet` | https://pet.cueration.com | Pet Insurance & Vet Costs | `wp08_` | `https://pet.cueration.com/wp-json/wp/v2/posts` | 운영중 |
| 9 | `homelab` | https://homelab.cueration.com | HomeLab Guides | `wp09_` | `https://homelab.cueration.com/wp-json/wp/v2/posts` | 운영중 |
| 10 | `learn` | https://learn.cueration.com | Career-Switch Courses | `wp10_` | `https://learn.cueration.com/wp-json/wp/v2/posts` | 운영중 |
| 11 | `insurance` | https://insurance.cueration.com | Insurance & Health Plans | `wp11_` | `https://insurance.cueration.com/wp-json/wp/v2/posts` | 설치중 |
| 12 | `credit` | https://credit.cueration.com | Credit & Business Loans | `wp12_` | `https://credit.cueration.com/wp-json/wp/v2/posts` | 설치중 |
| 13 | `legal` | https://legal.cueration.com | Everyday Legal & Business Formation | `wp13_` | `https://legal.cueration.com/wp-json/wp/v2/posts` | 설치중 |
| 14 | `home` | https://home.cueration.com | Home Repair & Remodeling Costs | `wp14_` | `https://home.cueration.com/wp-json/wp/v2/posts` | 설치중 |
| 15 | `cyber` | https://cyber.cueration.com | Cybersecurity & Business IT | `wp15_` | `https://cyber.cueration.com/wp-json/wp/v2/posts` | 설치중 |

- 로그인 사용자: `editor` (Basic Auth, WP Application Password 사용)
- Cloudflare Zone ID: `57d1ce4489df86049488b129d76f4ca0` (Worker 프록시 구조상 캐시 퍼지는 `purge_everything` 사용)

---

## 2. 원고 · 차트 이미지 · 모바일 표 · SEO 규격 (필수)

1. **키워드 & 팩트**:
   - 기발행 이력과 겹치지 않는 미국 고단가 실무형 롱테일 키워드 1개/사이트 선정.
   - 반드시 웹 검색으로 **2026년 공식 수치(가격·요율·세법·제원·공식 출처)**만 검증해 사용. 추측/지어내기 금지.
2. **영문 본문**:
   - **1,200~1,800단어 이상** 영문 실무형 기사 (비교표·체크리스트·FAQ 포함, AI 상투어 배제).
3. **비교표 모바일 규칙** (모바일 390×844 깨짐 방지):
   - 비교표는 **3~4열 이내**로 구성하고 반드시 `<figure class="wp-block-table"><table>...</table></figure>`로 감싼다.
4. **비교 차트 PNG 이미지 생성 규칙**:
   - Python(`matplotlib` + `Pillow`)으로 `#1F3C88` 계열의 영문 비교 차트/인포그래픽 PNG 생성.
   - 해상도: 가로 1200px 권장, **파일 크기 80KB 이하**, WP Media API 업로드 후 본문 삽입.
5. **SEO & 발행 & 캐시**:
   - `excerpt`로 메타 설명 대체 출력 또는 SSH+MySQL `wpXX_postmeta` 직접 반영.
   - `status: "publish"` 후 Cloudflare `purge_everything`, 라이브 URL HTTP 200 확인.

---

## 3. 기발행 30편 이력 (중복 주제 방지)

# 🌐 영문 워드프레스 10개 일일 자동발행 — 발행 이력

## 2026-12-28 16:00 회차 (1회차, 총 10편 완료)
1. **aitools** (`post_id: 17`): *AI Tools for Real Estate Agents in 2026: What 10 Tools Cost and Where the Money Goes* (`AI tools for real estate agents 2026`) — https://aitools.cueration.com/ai-tools-for-real-estate-agents-2026/ (HTTP 200)
2. **saas** (`post_id: 10`): *What a CRM Really Costs a 5-Person Small Business in 2026: 5 Systems Compared* (`small business CRM pricing 2026`) — https://saas.cueration.com/crm-cost-small-business-2026/ (HTTP 200)
3. **wealth** (`post_id: 10`): *2026 Retirement Contribution Limits: A Life-Stage Guide to IRAs, 401(k)s and HSAs* (`2026 retirement contribution limits`) — https://wealth.cueration.com/2026-retirement-contribution-limits/ (HTTP 200)
4. **ev** (`post_id: 10`): *EV Charging Costs in 2026: Home, Public and Gasoline Compared Per Mile* (`EV charging cost per mile 2026`) — https://ev.cueration.com/ev-charging-cost-2026/ (HTTP 200)
5. **well** (`post_id: 10`): *Standing Desks in 2026: What $250, $600 and $900 Actually Buy* (`standing desk prices 2026`) — https://well.cueration.com/standing-desk-prices-2026/ (HTTP 200)
6. **tax** (`post_id: 10`): *Freelancer Tax Deductions for 2026: Mileage, QBI, Retirement Limits and Section 179* (`freelancer tax deductions 2026`) — https://tax.cueration.com/freelancer-tax-deductions-2026/ (HTTP 200)
7. **senior** (`post_id: 10`): *What Medicare Costs in 2026: Part B Premium, Part D Cap and IRMAA Brackets* (`medicare costs 2026`) — https://senior.cueration.com/medicare-costs-2026/ (HTTP 200)
8. **pet** (`post_id: 10`): *Is Pet Insurance Worth It for Dogs in 2026? $836 Premium vs. $3,525 TPLO Surgery* (`is pet insurance worth it for dogs`) — https://pet.cueration.com/is-pet-insurance-worth-it-for-dogs-2026/ (HTTP 200)
9. **homelab** (`post_id: 10`): *What a 24/7 Home Server Costs to Run in 2026: Mini PC vs. Desktop vs. Rack Server* (`homelab electricity cost`) — https://homelab.cueration.com/home-server-electricity-cost-2026/ (HTTP 200)
10. **learn** (`post_id: 10`): *Switching to Cybersecurity in 2026: What Security+ ($439) and Google’s Certificate ($49/Month) Really Cost* (`career switch to cybersecurity cost`) — https://learn.cueration.com/career-switch-to-cybersecurity-cost-2026/ (HTTP 200)

## 2026-12-28 21:00 회차 (2회차, 총 10편 완료)
1. **aitools** (`post_id: 21`): *AI Coding Assistants in 2026: Copilot, Claude Code, Codex, Grok Build and Devin Desktop Compared by Price* (`AI coding assistant pricing 2026`) — https://aitools.cueration.com/ai-coding-assistant-pricing-2026/ (HTTP 200)
2. **saas** (`post_id: 15`): *Project Management Software Pricing in 2026: What Six Tools Cost a 10-Person Team* (`project management software pricing 2026`) — https://saas.cueration.com/project-management-software-pricing-2026/ (HTTP 200)
3. **wealth** (`post_id: 14`): *529 Plan Rules in 2026: The $20,000 K-12 Limit, $35,000 Roth Rollover and $19,000 Gift Exclusion* (`529 plan rules 2026`) — https://wealth.cueration.com/529-plan-rules-2026/ (HTTP 200)
4. **ev** (`post_id: 14`): *Level 2 Home EV Charger Installation Cost in 2026: $1,700 Average, Plus the 30C Credit That Ended June 30* (`Level 2 home charger installation cost 2026`) — https://ev.cueration.com/level-2-home-ev-charger-installation-cost-2026/ (HTTP 200)
5. **well** (`post_id: 15`): *What an Air Purifier Really Costs in 2026: Purchase Price, Filters, Power and Certified CADR* (`air purifier cost 2026`) — https://well.cueration.com/air-purifier-cost-cadr-2026/ (HTTP 200)
6. **tax** (`post_id: 12`): *S Corp vs. LLC in 2026: What the Election Really Saves at $50,000 to $200,000 of Profit* (`S-Corp vs LLC tax savings 2026`) — https://tax.cueration.com/s-corp-vs-llc-tax-savings-2026/ (HTTP 200)
7. **senior** (`post_id: 12`): *Social Security in 2026: The 2.8% COLA, the $24,480 Earnings Limit and the $6,000 Senior Deduction* (`Social Security COLA & earnings limit 2026`) — https://senior.cueration.com/social-security-cola-earnings-limit-2026/ (HTTP 200)
8. **pet** (`post_id: 12`): *Dog Dental Cleaning in 2026: $388 Average, $130 Extractions and What Pet Insurance Actually Pays* (`dog dental cleaning cost 2026`) — https://pet.cueration.com/dog-dental-cleaning-cost-2026/ (HTTP 200)
9. **homelab** (`post_id: 12`): *TrueNAS vs. Unraid vs. Proxmox in 2026: License Costs, Disk Rules and Which One Fits Your Server* (`TrueNAS vs Unraid vs Proxmox 2026`) — https://homelab.cueration.com/truenas-vs-unraid-vs-proxmox-2026/ (HTTP 200)
10. **learn** (`post_id: 12`): *PMP Certification Cost in 2026: $405 Member Exam, $655 Non-Member and the $135,000 Median Salary* (`PMP certification cost 2026`) — https://learn.cueration.com/pmp-certification-cost-2026/ (HTTP 200)

## 2026-12-29 02:00 회차 (3회차, 총 10편 완료)
1. **aitools** (`post_id: 25`): *What AI Research Tools Cost a Lawyer in 2026: Westlaw, CoCounsel, Lexis+ Protégé, Paxton and Harvey* (`AI tools for lawyers pricing 2026`) — https://aitools.cueration.com/ai-tools-for-lawyers-pricing-2026/ (HTTP 200)
2. **saas** (`post_id: 19`): *Small Business Accounting Software in 2026: QuickBooks vs. Xero vs. FreshBooks vs. Wave, Priced for 1 and 5 Users* (`small business accounting software pricing 2026`) — https://saas.cueration.com/small-business-accounting-software-pricing-2026/ (HTTP 200)
3. **wealth** (`post_id: 18`): *Backdoor Roth IRA Rules in 2026: The $7,500 Limit, New Phase-Outs and the Pro-Rata Rule That Decides the Tax* (`Backdoor Roth IRA rules 2026`) — https://wealth.cueration.com/backdoor-roth-ira-rules-2026/ (HTTP 200)
4. **ev** (`post_id: 18`): *EV Insurance vs. Gas Car in 2026: $3,159 vs. $2,218 a Year — and Why Newer Models Narrow the Gap to 18%* (`EV insurance cost vs gas car 2026`) — https://ev.cueration.com/ev-insurance-cost-vs-gas-car-2026/ (HTTP 200)
5. **well** (`post_id: 19`): *Ergonomic Office Chairs in 2026: What $369, $500, $1,500 and $2,300 Actually Buy* (`ergonomic office chair cost comparison 2026`) — https://well.cueration.com/ergonomic-office-chair-cost-comparison-2026/ (HTTP 200)
6. **tax** (`post_id: 16`): *Quarterly Estimated Tax Penalty in 2026: Safe Harbor Rules, IRS Rates and How to Avoid It* (`quarterly estimated tax penalty 2026`) — https://tax.cueration.com/quarterly-estimated-tax-penalty-safe-harbor-2026/ (HTTP 200)
7. **senior** (`post_id: 16`): *Medigap Plan G vs. Medicare Advantage in 2026: Premiums, Out-of-Pocket Limits and Who Pays Less* (`Medigap Plan G vs Medicare Advantage 2026`) — https://senior.cueration.com/medigap-plan-g-vs-medicare-advantage-2026/ (HTTP 200)
8. **pet** (`post_id: 16`): *Cat Vet Visit and Dental Cleaning Costs in 2026: Exam Fees, X-Rays, Extractions and What Insurance Pays* (`cat vet visit & dental cleaning cost 2026`) — https://pet.cueration.com/cat-vet-visit-dental-cleaning-cost-2026/ (HTTP 200)
9. **homelab** (`post_id: 16`): *Home Lab UPS Battery Backup Sizing in 2026: How Much Runtime You Need and What It Costs* (`home lab UPS sizing & cost 2026`) — https://homelab.cueration.com/homelab-ups-battery-backup-sizing-cost-2026/ (HTTP 200)
10. **learn** (`post_id: 16`): *AWS Solutions Architect Certification Cost in 2026: $150 Exam, Realistic Prep Budget and Return on Investment* (`AWS Solutions Architect certification cost 2026`) — https://learn.cueration.com/aws-solutions-architect-certification-cost-2026/ (HTTP 200)

### 운영 참고 메모
- REST `meta` 필드의 `_genesis_title`/`_genesis_description`은 The SEO Framework가 REST에 등록하지 않아 무시됨 → `excerpt`로 메타 설명 대체 출력(자동 동작 확인) 또는 필요시 SSH+mysql로 `wpXX_postmeta` 직접 반영.
- Cloudflare Worker 프록시 구조상 URL 단위 캐시 퍼지가 잘 먹지 않으므로, 수정 반영 후에는 zone(`57d1ce4489df86049488b129d76f4ca0`) `purge_everything` 사용.

