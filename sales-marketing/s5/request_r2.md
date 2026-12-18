# S5 딥리서치 요청서 — 2회차 (질문 버전 v1.0)

- 블로그: AI Sales & Marketing
- 질문 번호: S5 · Market, Competition & Economics
- 회차: R2 (월간 딥리서치 순환) · 실행일 2026-12-19
- 조사 기간: 최근 3개월(2026-09-19 ~ 2026-12-19). 지표는 기간 안 최신 공개값. 기간 이전 자료는 비교 기준선으로만 표시
- 이전 아티클: 넣지 않음 (백지 조사). S1~S4에서 원문 확인한 출처는 재사용

## 월간 판정 질문
어떤 기업과 제품이 영업·마케팅 예산과 고객 접점을 확보하고 있으며, 도입 확대와 수익성을 결정하는 조건은 무엇인가?

## 주간 스캔 범위
주요 업체 전략, 출시·제휴·인수, 채택률, 가격·과금, ROI, 기존 SaaS와의 경쟁

## 한 줄 답 형식
1. **영역별 주도 기업·제품:** 광고·미디어 AI, CRM·영업, 고객 서비스 AI, 마케팅 콘텐츠, AI 검색 노출 측정 영역마다 선두와 방향(굳어짐·경합·흔들림)
2. **도입 확대·수익성 조건 순위:** 촉진·제약으로 나눠 순위

## 추적 지표 (v1.0)
| ID | 지표 | 단위 | 정의 | 우선 출처 |
|---|---|---|---|---|
| S5-T1 | 광고 플랫폼 AI 매출 | 달러 | 광고 플랫폼 AI 캠페인 매출 | Meta·Google 실적 |
| S5-T2 | CRM AI 매출 | 달러 | CRM 업체의 AI 에이전트 ARR | Salesforce·HubSpot 실적 |
| S5-T3 | AI 네이티브 가치·매출 | 달러 | 영업·마케팅 AI 신생 기업의 ARR·기업가치 | 투자 발표, 주요 언론 |
| S5-T4 | 과금 방식 | 달러 | 해결·성과당 가격, 좌석·사용량 과금 전환 | 기업 발표 |
| S5-T5 | 도입 고객 수 | 곳 | AI 에이전트를 실제 운영하는 고객 수 | 기업 발표 |
| S5-T6 | 기존 SaaS 성장·가치 | %·달러 | 기존 SaaS의 AI 매출 성장, 시가총액 변화 | 실적, 주요 언론 |
| S5-T7 | 마케팅 예산 중 AI | % | 마케팅 예산 중 AI 배분 | Gartner |
| S5-T8 | 한국 영업·마케팅 AI 시장 | % | 국내 플랫폼의 AI 광고·에이전트 수익화 | 기업 실적 발표 |

## 출처 기준
- 우선: 상장사 실적(SEC·IR), 기업 공식 발표
- 허용(등급 B): 주요 언론, 투자 보도
- 주의: 비상장사 ARR·기업가치는 보도 기준, 시장 반응 집계는 원자료 확인 필요 표시


## 우선 확인 출처 (출처 레지스트리)
- Salesforce 실적·보도자료 (Salesforce, 등급 A, quarterly): https://www.salesforce.com/news/press-releases/2026/12/02/fy27-q3-earnings/
- HubSpot 분기 실적(8-K) (HubSpot, 등급 A, quarterly): https://www.sec.gov/Archives/edgar/data/0001404655/000119312526447249/hubs-ex99_1.htm
- Klaviyo 분기 실적(8-K) (Klaviyo, 등급 A, quarterly): https://www.sec.gov/Archives/edgar/data/0001835830/000183583026000045/confidentialfiscalq32026ea.htm
- Braze 분기 실적(8-K) (Braze, 등급 A, quarterly): https://www.sec.gov/Archives/edgar/data/0001676238/000167623826000047/a20261031-brazeincxq327ear.htm
- Sprinklr 분기 실적 (Sprinklr, 등급 A, quarterly): https://www.sprinklr.com/newsroom/sprinklr-announces-third-quarter-fiscal-2027-results/
- Meta 분기 실적 (Meta, 등급 A, quarterly): https://investor.atmeta.com/investor-news/press-release-details/2026/Meta-Reports-Third-Quarter-2026-Results/default.aspx
- 네이버 실적 보도자료 (NAVER, 등급 A, quarterly): https://navercorp.com/media/pressReleasesDetail?seq=10034879
- 카카오 실적 보도자료 (카카오, 등급 A, quarterly): https://www.kakaocorp.com/page/detail/12190
- Gartner 마케팅 보도자료 (Gartner, 등급 A, event): https://www.gartner.com/en/newsroom/press-releases/2026-11-19-gartner-survey-finds-91-percent-of-c-level-executives-expect-ai-to-perform-at-least-25-percent-of-cmo-responsibilities-within-two-years1
- WPP Media This Year Next Year (WPP Media(보도: Marketing Dive), 등급 B, event): https://www.marketingdive.com/news/ad-growth-for-2026-gets-an-upgrade-but-resilience-will-be-tested/876558/
- dentsu Global Ad Spend Forecasts (dentsu, 등급 A, event): https://s3.amazonaws.com/media.mediapost.com/uploads/Dentsu_Global_Ad_Spend_Forecasts_Dec_2026.pdf
- iShares Expanded Tech-Software ETF(IGV) (BlackRock, 등급 A, weekly): https://www.ishares.com/us/products/239771/ishares-north-american-tech-software-etf

## 고정 검색어 (queries.json)
```json
{
 "question": "S5",
 "ko": [
  "네이버 광고 매출 AI 성과형 과금",
  "카카오 톡비즈 광고형 매출 AI 에이전트 수익화",
  "국내 광고비 전망 디지털 AI",
  "마케팅 AI 솔루션 인수 투자 유치",
  "AI 컨택센터 해결당 과금"
 ],
 "en": [
  "Agentforce ARR Salesforce earnings",
  "outcome-based pricing AI agent per resolution",
  "martech acquisition AI agents",
  "AI customer service startup ARR valuation",
  "generative search advertising forecast"
 ],
 "counter": [
  "SaaS revenue guidance cut AI seat compression",
  "AI agent pricing backlash customers credits",
  "software stocks AI disruption selloff"
 ],
 "watch": [
  "Salesforce",
  "HubSpot",
  "Adobe",
  "Klaviyo",
  "Braze",
  "Sprinklr",
  "Zendesk",
  "ServiceNow",
  "Sierra",
  "Decagon",
  "Meta",
  "Alphabet",
  "OpenAI(광고)",
  "WPP Media",
  "dentsu",
  "Gartner",
  "네이버",
  "카카오"
 ]
}
```

## 미확인 단서
- 없음 (`tools/intake.py leads S5` 결과 0건, 2026-12-19)

## 결과물
- 기간 안 사건·지표를 공식 발표·1차 자료·주요 언론에서 빈 구간 없이 모은다. 원문을 직접 연 것만 확인으로 표시한다.
- 한 줄 답 형식의 각 칸에 대한 현재 답과 근거, 판정 가능한 분석 전망 후보(6~18개월 마감, 조건·방법·반론 포함).
- 이전 아티클·이전 판정은 넣지 않았다(백지 조사).
