# L4 딥리서치 요청서 — 2회차 (질문 버전 v1.0)

- 블로그: LG Group AI
- 질문 번호: L4 · Enterprise AX / Agentic Operating Model
- 회차: R2 (월간 딥리서치 순환) · 실행일 2026-12-26
- 조사 기간: 최근 3개월(2026-09-26 ~ 2026-12-26). 지표는 기간 안 최신 공개값. 기간 이전 자료는 비교 기준선으로만 표시
- 이전 아티클: 넣지 않음 (백지 조사)

## 고정 질문
LG는 내부 업무와 외부 고객 사업에서 AI를 어떻게 실행 체계로 전환하며, 사용·품질·생산성·매출 성과는 무엇인가?

## 주간 스캔 범위
그룹 온톨로지, 경영 콕핏·의사결정 지능, 에이전틱 워크플로 자동화, 원가·수익성 시뮬레이션, 수요·공급망·재고 최적화, R&D·제품개발 에이전트, AI 거버넌스·LLMOps, 1인 1에이전트

## 한 줄 답 형식
1. **계열사별 AX 단계:** 교육·도구 배포 → 업무 적용 → 성과 공개(사용·품질·생산성 결과치) → 외부 사업화(매출)
2. **목표치와 결과치 구분:** 계열사가 밝힌 목표와 실제 공개된 결과를 따로 기록

## 추적 지표 (v1.0)
| ID | 지표 | 단위 | 정의 | 우선 출처 |
|---|---|---|---|---|
| L4-T1 | 사내 AI 플랫폼 사용 | 명 | 사내 AI 플랫폼 월간 사용자 | 계열사 발표 |
| L4-T2 | 에이전트 생존율 | 개·% | 만든 에이전트 중 계속 쓰이는 비율 | 계열사 발표 |
| L4-T3 | 생산성 목표 | % | 계열사별 AX 생산성 목표치 | 계열사 발표 |
| L4-T4 | 생산성 결과 | 시간·원 | 업무 시간 단축, 비용 절감 결과치 | 계열사 발표 |
| L4-T5 | 품질·의사결정 결과 | % | 예측 정확도 등 품질 결과 | 계열사 발표 |
| L4-T6 | 교육·확산 | 명 | AX 교육 이수 인원 | 계열사 발표 |
| L4-T7 | 외부 AX 매출 | 원·% | LG CNS AI·클라우드 매출과 비중 | LG CNS 실적 |
| L4-T8 | 외부 플랫폼 계약 | 건 | Palantir·Anthropic·OpenAI 등 플랫폼 계약과 고객 | 계열사 발표 |

## 출처 기준
- 우선: 계열사 보도자료·실적
- 허용(등급 B): 주요 언론
- 주의: 목표치는 결과치와 구분, 행사 발표 수치 표시

## 우선 확인 출처 (출처 레지스트리)
- LG 그룹 보도자료(계열사 통합) (LG, 등급 A, weekly): https://www.lg.co.kr/media/release/30733
- LG CNS 분기 실적 발표(AI·클라우드 매출) (LG CNS, 등급 A, quarterly): https://www.lg.co.kr/media/release/30733
- LG CNS 실적 컨퍼런스콜 보도 (지디넷코리아, 등급 B, quarterly): https://zdnet.co.kr/view?no=20261030142748
- LG유플러스 분기 실적(솔루션·AICC) (디지털데일리, 등급 B, quarterly): https://www.ddaily.co.kr/page/view/2026110410444369486

## 고정 검색어 (queries.json)
```json
{
 "question": "L4",
 "ko": [
  "LG CNS 실적 AI·클라우드 매출 비중",
  "LG CNS 에이전틱 AI 수주 고객 구축",
  "LG 계열사 클로드 ChatGPT 엔터프라이즈 전사 도입",
  "LG전자 LG화학 사내 AX 생산성 에이전트 성과",
  "LG유플러스 익시오 AICC 가입자 매출"
 ],
 "en": [
  "LG CNS AI cloud revenue quarter",
  "LG CNS agentic AI contract customer",
  "LG affiliate Claude Enterprise ChatGPT Enterprise rollout",
  "LG Electronics LG Chem internal AI productivity agents",
  "LG Uplus ixi-O agentic AICC users revenue"
 ],
 "counter": [
  "LG CNS AI 매출 정의 순수 AI 매출 불투명",
  "LG AI 에이전트 폐기 사용률 저조",
  "LG CNS AI 클라우드 성장 둔화"
 ],
 "watch": [
  "LG 보도자료(lg.co.kr/media/release)",
  "LG CNS",
  "LG유플러스",
  "LG전자 뉴스룸",
  "LG화학",
  "LG에너지솔루션 뉴스룸",
  "LG디스플레이",
  "DART LG CNS 분기·사업보고서"
 ]
}
```

## 미확인 단서
- 없음 (`tools/intake.py leads L4` 결과 0건, 2026-12-26)

## 결과물
- 기간 안 사건·지표를 공식 발표·1차 자료·주요 언론에서 빈 구간 없이 모은다. 원문을 직접 연 것만 확인으로 표시한다.
- 한 줄 답 형식의 각 칸에 대한 현재 답과 근거, 판정 가능한 분석 전망 후보(6~18개월 마감, 조건·방법·반론 포함).
- 이전 아티클·이전 판정은 넣지 않았다(백지 조사).
