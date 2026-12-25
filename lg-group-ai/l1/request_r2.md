# L1 딥리서치 요청서 — 2회차 (질문 버전 v1.0)

- 블로그: LG Group AI
- 질문 번호: L1 · AI Data Center / Infra
- 회차: R2 (월간 딥리서치 순환) · 실행일 2026-12-26
- 조사 기간: 최근 3개월(2026-09-26 ~ 2026-12-26). 지표는 기간 안 최신 공개값. 기간 이전 자료는 비교 기준선으로만 표시
- 이전 아티클: 넣지 않음 (백지 조사)

## 고정 질문
LG는 AI 데이터센터의 냉각·전력·구축·운영 수요를 어떤 제품과 계약으로 확보하고 있으며, 그 수요는 계약·매출로 어디까지 확인되는가?

## 주간 스캔 범위
AIDC 설계·구축·운영(DBO), AI 데이터센터 운영(AIDC), GPU 클라우드, 데이터센터 냉각(DTC·CDU·칠러·액침), 전력·ESS·UPS·DC Grid, 워크로드 기반 운영 최적화, One LG 해외 패키지

## 한 줄 답 형식
1. **제품군별 수요 확보 단계:** 냉각 · 전력/ESS · 구축(DBO) · 운영(AIDC·코로케이션·GPU 클라우드)마다 발표·전시 → 실증·협의 → 계약(고객 공개) → 공급·매출
2. **계약 원장:** 고객·규모·기간·상태를 계약 단위로 기록 (고객 비공개 계약은 따로 표시)

## 추적 지표 (v1.0)
| ID | 지표 | 단위 | 정의 | 우선 출처 |
|---|---|---|---|---|
| L1-T1 | 냉각 수주 | 원·GW | LG전자 AIDC 냉각 수주액·장기 공급 계약 규모 | LG전자 발표 |
| L1-T2 | 냉각 사업 규모 | 원 | ES사업본부 매출, 칠러·AIDC 냉각 매출 목표 | LG전자 실적 |
| L1-T3 | 전력·ESS 수주 | 원 | LG에너지솔루션 ESS 신규 수주(AI 데이터센터 포함) | LG에너지솔루션 실적 |
| L1-T4 | ESS 매출·생산능력 | %·GWh | ESS 매출 성장·비중, 북미 ESS 생산능력 | LG에너지솔루션 실적 |
| L1-T5 | 구축(DBO) 수주 | 원 | LG CNS 데이터센터 설계·구축·운영 수주 | LG CNS 공시·보도 |
| L1-T6 | 운영·임대 계약 | 원 | 코로케이션·AIDC 입주 계약 규모와 고객 | DART 공시, 보도 |
| L1-T7 | AIDC 용량·GPU | MW·장·원 | 계열사 AIDC 용량, GPU 수용·투자 | 기업 발표 |
| L1-T8 | 글로벌 경쟁사 비교 | 달러·% | Vertiv 등 냉각·전력 경쟁사 매출·성장 | 경쟁사 실적 |

## 출처 기준
- 우선: DART 공시, 계열사 IR·뉴스룸
- 허용(등급 B): 주요 언론
- 주의: 회사 목표·전망은 사실과 분리, 고객 비공개 계약 표시, '수십억 달러' 같은 미확인 규모는 기록하지 않거나 미확인 표시

## 우선 확인 출처 (출처 레지스트리)
- LG전자 분기 실적 발표(ES사업본부·AIDC 냉각 수주) (LG전자, 등급 A, quarterly): https://www.lge.co.kr/story/newsroom/236225
- LG에너지솔루션 분기 실적 발표(ESS·AIDC BESS) (LG에너지솔루션, 등급 A, quarterly): https://lg.co.kr/media/release/30741
- LG유플러스 분기 실적 발표(AIDC 매출·파주 AIDC) (LG유플러스, 등급 A, quarterly): https://www.lg.co.kr/media/release/30748
- LG CNS 보도자료(데이터센터 DBO·실적) (LG CNS, 등급 A, event): https://www.lg.co.kr/media/release/30737
- LG Electronics global newsroom — Eco Solution(CDU·NVIDIA 인증·공급 계약) (LG Electronics, 등급 A, event): https://www.lg.com/global/newsroom/news/eco-solution/lg-electronics-2-5-megawatt-coolant-distribution-unit-qualifies-as-nvidia-dsx-ready-cdu/

## 고정 검색어 (queries.json)
```json
{
 "question": "L1",
 "ko": [
  "LG전자 AI 데이터센터 냉각 수주 CDU 칠러 공급 계약",
  "LG에너지솔루션 데이터센터 ESS BESS 빅테크 공급 계약",
  "LG CNS 데이터센터 DBO 수주 AI 데이터센터 구축",
  "LG유플러스 파주 AIDC 고객 확보 매출",
  "LG전자 ES사업본부 실적 냉각 수주액"
 ],
 "en": [
  "LG Electronics AI data center cooling order CDU chiller",
  "LG Energy Solution BESS data center hyperscaler supply agreement",
  "LG CNS data center build operate contract AI",
  "LG Uplus Paju AI data center customer",
  "LG Microsoft data center cooling supply deal"
 ],
 "counter": [
  "LG CDU supply contract delayed OR not signed",
  "Vertiv Schneider liquid cooling market share CDU competition",
  "LG data center cooling revenue small share"
 ],
 "watch": [
  "LG전자 뉴스룸·IR (ES사업본부)",
  "LG에너지솔루션 뉴스룸·IR",
  "LG CNS 뉴스룸·IR",
  "LG유플러스 뉴스룸·IR",
  "LG 그룹 보도자료(lg.co.kr/media/release)",
  "DART 공시(LG전자·LG에너지솔루션·LG CNS·LG유플러스)",
  "NVIDIA DSX AI Factory Marketplace",
  "Microsoft",
  "Air Control Concept(AIR)",
  "Vertiv",
  "Schneider Electric"
 ]
}
```

## 미확인 단서
- 없음 (`tools/intake.py leads L1` 결과 0건, 2026-12-26)

## 결과물
- 기간 안 사건·지표를 공식 발표·1차 자료·주요 언론에서 빈 구간 없이 모은다. 원문을 직접 연 것만 확인으로 표시한다.
- 한 줄 답 형식의 각 칸에 대한 현재 답과 근거, 판정 가능한 분석 전망 후보(6~18개월 마감, 조건·방법·반론 포함).
- 이전 아티클·이전 판정은 넣지 않았다(백지 조사).
