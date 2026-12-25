# L3 딥리서치 요청서 — 2회차 (질문 버전 v1.0)

- 블로그: LG Group AI
- 질문 번호: L3 · AI Mobility / SDV·AIDV
- 회차: R2 (월간 딥리서치 순환) · 실행일 2026-12-26
- 조사 기간: 최근 3개월(2026-09-26 ~ 2026-12-26). 지표는 기간 안 최신 공개값. 기간 이전 자료는 비교 기준선으로만 표시
- 이전 아티클: 넣지 않음 (백지 조사)

## 고정 질문
LG의 차량용 AI·소프트웨어·부품은 어떤 고객과 차종에 적용되며, 공급 범위와 수익 기회는 어떻게 확대되는가?

## 주간 스캔 범위
AI Cabin·IVI·통합 콕핏, SDV/AIDV 센싱(카메라·LiDAR·Radar), 차량용 디스플레이·HMI, 배터리 SW·BMTS, V2X·자율주행 인프라, 차량 데이터 서비스, One LG 모빌리티 패키지

## 한 줄 답 형식
1. **제품군별 공급 단계:** 콘셉트 → 수주(고객 비공개) → 수주(고객·차종 공개) → 양산 적용
2. **수익:** VS사업본부 매출·이익률, 수주잔고, 글로벌 Tier 1 대비 수익성

## 추적 지표 (v1.0)
| ID | 지표 | 단위 | 정의 | 우선 출처 |
|---|---|---|---|---|
| L3-T1 | VS 매출·이익 | 원·% | LG전자 VS사업본부 분기 매출·영업이익률 | LG전자 IR |
| L3-T2 | 글로벌 Tier 1 대비 수익성 | % | VS 이익률 vs Bosch·Continental | 언론·경쟁사 실적 |
| L3-T3 | 텔레매틱스·인포테인먼트 점유율 | % | 글로벌 점유율 | 시장조사 기관 |
| L3-T4 | 통합 콕핏·SDV 수주 | 건 | 고객·차종이 공개된 통합 수주 | LG전자 발표 |
| L3-T5 | 센싱 사업 | 원 | LG이노텍 자율주행 센싱 매출·목표, 라이다 양산 | LG이노텍 발표 |
| L3-T6 | 차량용 디스플레이 | % | LG디스플레이 차량용 OLED 점유율·고객 수 | 시장조사 기관, 보도 |
| L3-T7 | 배터리 SW | 종 | LG에너지솔루션 차량 SW 상품·고객 | LG에너지솔루션 발표 |
| L3-T8 | AI 기능 양산 | 건 | AI 캐빈·ADAS 기능의 양산 적용 | 기업 발표 |

## 출처 기준
- 우선: LG전자 IR, 계열사 보도자료
- 허용(등급 B): 주요 언론
- 주의: 2030 목표는 실적과 구분, 고객 비공개 수주 표시

## 우선 확인 출처 (출처 레지스트리)
- LG전자 분기 실적 발표(ES사업본부·AIDC 냉각 수주) (LG전자, 등급 A, quarterly): https://www.lge.co.kr/story/newsroom/236225
- LG Electronics Global Newsroom - Vehicle Solutions (LG Electronics, 등급 A, event): https://www.lg.com/global/newsroom/news/vehicle-solutions/lg-electronics-to-supply-integrated-cockpit-solution-for-renault-groups-first-commercial-sdv/
- LG 미디어 보도자료(계열사 통합) (LG, 등급 A, weekly): https://www.lg.co.kr/media/release/30612
- LG VS CES 2027 페이지 (LG Electronics, 등급 A, event): https://www.lg.com/global/business/mobility/event-and-campaign/ces2027/

## 고정 검색어 (queries.json)
```json
{
 "question": "L3",
 "ko": [
  "LG전자 VS사업본부 수주 통합 콕핏 SDV 공급",
  "LG전자 전장 분기 실적 매출 영업이익 수주잔고",
  "LG이노텍 라이다 자율주행 센싱 수주 고객",
  "LG디스플레이 차량용 OLED 공급 점유율",
  "LG에너지솔루션 BMS 배터리 소프트웨어 SDVerse 고객"
 ],
 "en": [
  "LG Electronics Vehicle Solution order SDV cockpit automaker",
  "LG Electronics NVIDIA DRIVE Hyperion ADAS customer",
  "LG Innotek lidar sensing order OEM",
  "LG Display automotive OLED market share",
  "LG Magna e-Powertrain new customer Hungary"
 ],
 "counter": [
  "LG전자 전장 성장 둔화 전기차 수요 정체",
  "automaker in-house software OS supplier role shrinks",
  "LG Magna loss EV slowdown"
 ],
 "watch": [
  "LG전자 뉴스룸(VS)",
  "LG Electronics Global Newsroom Vehicle Solutions",
  "LG 미디어 보도자료(lg.co.kr/media/release)",
  "LG이노텍",
  "LG디스플레이",
  "LG에너지솔루션",
  "LG마그나 이파워트레인",
  "NVIDIA",
  "Renault Group",
  "Omdia·UBI리서치·TechInsights"
 ]
}
```

## 미확인 단서
- 없음 (`tools/intake.py leads L3` 결과 0건, 2026-12-26)

## 결과물
- 기간 안 사건·지표를 공식 발표·1차 자료·주요 언론에서 빈 구간 없이 모은다. 원문을 직접 연 것만 확인으로 표시한다.
- 한 줄 답 형식의 각 칸에 대한 현재 답과 근거, 판정 가능한 분석 전망 후보(6~18개월 마감, 조건·방법·반론 포함).
- 이전 아티클·이전 판정은 넣지 않았다(백지 조사).
