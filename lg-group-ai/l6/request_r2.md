# L6 딥리서치 요청서 — 2회차 (질문 버전 v1.0)

- 블로그: LG Group AI
- 질문 번호: L6 · Global AI Alliance / Open Innovation
- 회차: R2 (월간 딥리서치 순환) · 실행일 2026-12-26
- 조사 기간: 최근 3개월(2026-09-26 ~ 2026-12-26). 지표는 기간 안 최신 공개값. 기간 이전 자료는 비교 기준선으로만 표시
- 이전 아티클: 넣지 않음 (백지 조사)

## 고정 질문
LG는 자체 AI 역량과 외부 파트너를 어떻게 결합하며, 협력이 기술·고객·공급망·시장 접근에 어떤 변화를 만드는가?

## 주간 스캔 범위
빅테크·AI 스타트업 협력(NVIDIA, Microsoft, Palantir, Anthropic, OpenAI, Skild AI 등), CVC 투자(LG테크놀로지벤처스·계열사), 소재·바이오 연구 협력, 모빌리티 SW 채널, 오너·사장단 회동, 협력 성과의 내재화

## 한 줄 답 형식
1. **파트너별 협력 단계:** 발표·MOU → 공동개발·투자 → 실증 → 상용 계약·고객 → 매출·시장 접근
2. **종속 위험:** 협력 대상이 LG 사업의 핵심층(의사결정·로봇 두뇌·컴퓨팅)을 쥐는지 표시
3. 개별 제품·계약 성과는 L1~L5에 기록하고, L6은 파트너 단위 진행 단계만 판정

## 추적 지표 (v1.0)
| ID | 지표 | 단위 | 정의 | 우선 출처 |
|---|---|---|---|---|
| L6-T1 | NVIDIA 협력 범위 | 곳·명 | 참여 계열사·워킹그룹 규모 | LG 발표 |
| L6-T2 | 파트너 공급망 진입 | 개 | 파트너 인증·프로그램에 포함된 LG 제품 | LG 발표 |
| L6-T3 | 그룹이 고객인 플랫폼 계약 | 건 | Palantir·Anthropic 등 그룹 도입 계약 | LG CNS 발표 |
| L6-T4 | Microsoft 협력 범위 | 분야 | 합의 분야 수와 참석 경영진 | LG 발표 |
| L6-T5 | CVC·전략 투자 | 건 | AI·로봇 기업 지분 투자 | 계열사 발표 |
| L6-T6 | 연구 협력체 | 곳 | 소재·바이오 협력체 규모 | 계열사 발표 |
| L6-T7 | 모빌리티 SW 채널 | 종 | 외부 마켓에 올린 LG SW | 계열사 발표 |
| L6-T8 | 파트너 기술 재판매 | 곳 | 파트너 플랫폼의 외부 고객 수 | LG CNS 발표 |

## 출처 기준
- 우선: LG·계열사 보도자료, 파트너 공식 발표
- 허용(등급 B): 주요 언론
- 주의: 회동·MOU는 계약과 구분, 금액 미공개 표시

## 우선 확인 출처 (출처 레지스트리)
- LG 그룹 보도자료 (LG, 등급 A, event): https://www.lg.co.kr/media/release/30452
- LG전자 글로벌 뉴스룸(Corporate) (LG전자, 등급 A, event): https://www.lg.com/global/newsroom/news/corporate/lg-electronics-to-showcase-lifes-good-where-physical-ai-moves-life-forward-at-ces-2027/
- NVIDIA 블로그 LG 협력 (NVIDIA, 등급 A, event): https://blogs.nvidia.com/blog/2026/06/07/nvidia-and-lg-group-ai-factory/
- LG전자 국내 뉴스룸 (LG전자, 등급 A, event): https://www.lge.co.kr/story/newsroom/234937

## 고정 검색어 (queries.json)
```json
{
 "question": "L6",
 "ko": [
  "LG 엔비디아 협력 휴머노이드 AI 팩토리",
  "LG 마이크로소프트 파트너십 코파일럿 도입",
  "LG CNS 전략적 협력 MOU AI",
  "LG테크놀로지벤처스 AI 로봇 투자",
  "엑사원 파트너 공개 API 협력"
 ],
 "en": [
  "LG Group NVIDIA partnership humanoid GR00T",
  "LG Microsoft partnership Copilot data center",
  "LG CNS partnership Anthropic OpenAI Palantir",
  "LG Technology Ventures invests robotics AI startup",
  "EXAONE partnership enterprise customers"
 ],
 "counter": [
  "LG AI partnership no contract value undisclosed",
  "LG reliance on foreign AI models sovereign AI",
  "LG humanoid robot delay"
 ],
 "watch": [
  "LG 보도자료(lg.co.kr)",
  "LG전자 뉴스룸",
  "LG CNS",
  "LG AI연구원",
  "LG유플러스",
  "LG테크놀로지벤처스",
  "NVIDIA",
  "Microsoft",
  "Anthropic",
  "OpenAI",
  "Palantir",
  "Skild AI",
  "Google",
  "Amazon",
  "Meta"
 ]
}
```

## 미확인 단서
- 없음 (`tools/intake.py leads L6` 결과 0건, 2026-12-26)

## 결과물
- 기간 안 사건·지표를 공식 발표·1차 자료·주요 언론에서 빈 구간 없이 모은다. 원문을 직접 연 것만 확인으로 표시한다.
- 한 줄 답 형식의 각 칸에 대한 현재 답과 근거, 판정 가능한 분석 전망 후보(6~18개월 마감, 조건·방법·반론 포함).
- 이전 아티클·이전 판정은 넣지 않았다(백지 조사).
