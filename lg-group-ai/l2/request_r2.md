# L2 딥리서치 요청서 — 2회차 (질문 버전 v1.0)

- 블로그: LG Group AI
- 질문 번호: L2 · Physical AI / Smart Manufacturing
- 회차: R2 (월간 딥리서치 순환) · 실행일 2026-12-26
- 조사 기간: 최근 3개월(2026-09-26 ~ 2026-12-26). 지표는 기간 안 최신 공개값. 기간 이전 자료는 비교 기준선으로만 표시
- 이전 아티클: 넣지 않음 (백지 조사)

## 고정 질문
LG는 AI를 공장·물류·로봇·가전의 물리적 작동에 어떻게 적용하며, 실제 성능과 사업 성과는 어디까지 확인되는가?

## 주간 스캔 범위
스마트팩토리 솔루션(외부 사업), 제조 인텔리전스, 디지털 트윈, 예지 정비·이상 감지, 산업용 휴머노이드·로봇 통합, 제조 AX 컨설팅·구축, 제조 안전 에이전트, AI Factory 운영 모델, 홈 로봇·AI 가전

## 한 줄 답 형식
1. **적용 영역별 증거 수준:** 공장(외부 스마트팩토리·공장 운영 AI) · 물류 로봇·휴머노이드 · 가전(홈 허브·홈 로봇)마다 내부 실증 → 외부 실증 → 상용 계약 → 사업 성과(수주·매출 공개)
2. **성능 수치 원장:** 수치마다 대상·측정 주체·시점·근거 종류(자사 공장 / 외부 고객 / 회사 추정·기대)를 기록

## 추적 지표 (v1.0)
| ID | 지표 | 단위 | 정의 | 우선 출처 |
|---|---|---|---|---|
| L2-T1 | 스마트팩토리 외부 수주 | 원 | LG전자 스마트팩토리 솔루션 외부 수주 | LG전자 발표, 보도 |
| L2-T2 | 자사 공장 성과 | % | 등대공장 등 자사 공장의 생산성·품질 비용·에너지 | LG전자 발표 |
| L2-T3 | 공장 운영 AI 적용·성과 | 대·% | Factova 적용 설비 수, 고객 공장 수율·생산성 | LG CNS 발표 |
| L2-T4 | 로봇 운영 플랫폼 | 곳·% | PhysicalWorks 실증 고객 수, 구축 기간·생산성·운영비 | LG CNS 발표 |
| L2-T5 | 물류 휴머노이드 실증 | 건 | 물류센터 휴머노이드 실증·협약 | LG CNS 발표 |
| L2-T6 | 로봇 사업 체계 | — | 로봇 자회사·부품·통합 역할 분담 | LG전자 발표 |
| L2-T7 | 가전 피지컬 AI | — | 홈 허브·홈 로봇 출시·현장 투입 | LG전자 발표 |
| L2-T8 | 조직·투자 | 배 | 스마트팩토리·로봇 조직 규모·격상, 투자 | 보도 |

## 출처 기준
- 우선: 계열사 뉴스룸·보도자료
- 허용(등급 B): 주요 언론
- 주의: 자사 공장 수치·회사 추정·'기대 효과'는 외부 고객 성과와 구분해 표시

## 우선 확인 출처 (출처 레지스트리)
- LG Global Newsroom (LG전자 영문 보도자료) (LG전자, 등급 A, event): https://www.lg.com/global/newsroom/
- LG 보도자료(계열사 통합) (LG, 등급 A, event): https://www.lg.co.kr/media/release/
- LG전자 뉴스룸 (LG전자, 등급 A, event): https://www.lge.co.kr/story/newsroom
- Bear Robotics 보도자료(Business Wire·뉴스와이어) (Bear Robotics, 등급 A, event): https://www.newswire.co.kr/newsRead.php?no=1045290

## 고정 검색어 (queries.json)
```json
{
 "question": "L2",
 "ko": [
  "LG전자 클로이드 휴머노이드 실증 공장",
  "LG전자 스마트팩토리 솔루션 외부 수주 고객",
  "LG CNS 피지컬웍스 휴머노이드 물류센터 실증",
  "LG CNS 팩토바 스마트팩토리 수주",
  "베어로보틱스 LG전자 로봇 출시"
 ],
 "en": [
  "LG CLOiD humanoid pilot factory",
  "LG Electronics smart factory solution customer contract",
  "LG CNS PhysicalWorks robot logistics",
  "Bear Robotics launch deployment",
  "LG physical AI robotics NVIDIA"
 ],
 "counter": [
  "LG 로봇 사업 적자 실적 부진",
  "LG CNS 스마트엔지니어링 매출 감소",
  "humanoid robot pilot results disappointing warehouse"
 ],
 "watch": [
  "LG전자 뉴스룸",
  "LG 보도자료(lg.co.kr)",
  "LG Global Newsroom",
  "LG CNS",
  "LX판토스",
  "컬리",
  "베어로보틱스(Bear Robotics)",
  "로보스타",
  "Dexmate",
  "NVIDIA",
  "한국로봇산업진흥원"
 ]
}
```

## 미확인 단서
- 없음 (`tools/intake.py leads L2` 결과 0건, 2026-12-26)

## 결과물
- 기간 안 사건·지표를 공식 발표·1차 자료·주요 언론에서 빈 구간 없이 모은다. 원문을 직접 연 것만 확인으로 표시한다.
- 한 줄 답 형식의 각 칸에 대한 현재 답과 근거, 판정 가능한 분석 전망 후보(6~18개월 마감, 조건·방법·반론 포함).
- 이전 아티클·이전 판정은 넣지 않았다(백지 조사).
