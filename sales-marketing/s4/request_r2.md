# S4 딥리서치 요청서 — 2회차 (질문 버전 v1.0)

- 블로그: AI Sales & Marketing
- 질문 번호: S4 · AI Sales & Customer Service
- 회차: R2 (월간 딥리서치 순환) · 실행일 2026-12-19
- 조사 기간: 최근 3개월(2026-09-19 ~ 2026-12-19). 지표는 기간 안 최신 공개값. 기간 이전 자료는 비교 기준선으로만 표시
- 이전 아티클: 넣지 않음 (백지 조사)

## 월간 판정 질문
AI는 리드 발굴·상담·제안·협상·고객 서비스 중 무엇을 수행하며, 사람과의 역할 분담은 어떻게 달라지는가?

## 주간 스캔 범위
B2B·B2C 적용, 자율 실행과 승인, 전환율, 영업 주기, 해결률, 서비스 품질

## 한 줄 답 형식
업무 단계 다섯 개(리드 발굴·구매 상담·제안·협상·고객 서비스)마다 B2B·B2C를 나눠 역할 분담을 판정한다.
- **분담 단계:** 사람 단독 → 사람 주도·AI 보조 → AI 주도·사람 승인 → AI 단독 (고객 서비스에서 '사람 승인'은 사람에게 넘기는 길이 열려 있는 상태)
- **사람의 새 역할**과 **성과 지표**(전환율·해결률·만족도·인력)를 함께 기록

## 추적 지표 (v1.0)
| ID | 지표 | 단위 | 정의 | 우선 출처 |
|---|---|---|---|---|
| S4-T1 | 영업 AI 에이전트 사용 | % | AI 에이전트를 써 본 영업 인력 비율 | Salesforce State of Sales |
| S4-T2 | AI SDR 도입·아웃바운드 반응 | % | AI SDR 도입 팀 비율, 콜드 메일 회신율 | G2, 업계 분석 |
| S4-T3 | 영업 시간 구조 | % | 영업 인력이 실제 판매에 쓰는 시간 | Salesforce State of Sales |
| S4-T4 | B2B 구매자의 선택 | % | 영업 없는 구매 선호, AI 정보의 사람 검증 | Gartner 구매자 조사 |
| S4-T5 | AI 응대 해결률 | % | AI가 사람 없이 끝낸 문의 비율 | 기업 발표 |
| S4-T6 | 서비스 품질·사람 접근 | % | AI 응대 만족도, 사람 연결 요구 | Gartner 고객 조사, 기업 조사 |
| S4-T7 | 협상 AI | % | AI 협상의 타결률·절감 | 기업 발표 |
| S4-T8 | 한국 AI 컨택센터 | %·명 | 국내 은행 AI 처리율, 상담 인력 변화 | 국회 자료, 언론 |

## 출처 기준
- 우선: 대규모 구매자·셀러 설문(방법론 공개), 기업 공식 발표, 국회 제출 자료
- 허용(등급 B): 주요 언론, 업계 분석
- 주의: 업체 자체 해결률은 '업체 발표', 2차 인용 수치는 표시


## 우선 확인 출처 (출처 레지스트리)
- Gartner Newsroom (Gartner, 등급 A, event): https://www.gartner.com/en/newsroom
- Salesforce Customer Zero (Help Agent) (Salesforce, 등급 A, weekly): https://www.salesforce.com/agentforce/use-cases/customer-zero/
- Fin customer story: Salesforce (Fin (옛 Intercom), 등급 A, event): https://fin.ai/customers/salesforce
- Fin benchmarks (Fin, 등급 A, monthly): https://fin.ai/benchmarks
- Salesforce 분기 실적 보도자료 (Salesforce, 등급 A, quarterly): https://www.salesforce.com/news/press-releases/2026/12/02/fy27-q3-earnings/
- Salesforce State of Sales (Salesforce, 등급 A, annual): https://www.salesforce.com/research/state-of-sales/
- Zendesk Newsroom (Zendesk, 등급 A, event): https://www.zendesk.com/newsroom/
- Forrester 고객 서비스 블로그(Predictions) (Forrester, 등급 B, annual): https://www.forrester.com/blogs/predictions-2027-human-connection-will-be-the-next-battleground-for-customer-success-and-service/
- Gong blog / Gong Labs (Gong, 등급 A, annual): https://www.gong.io/blog/gong-playback-2026
- CX Today (CX Today, 등급 B, weekly): https://cxtoday.com/in-brief/zendesk-ceo-says-ai-resolves-up-to-90-of-support-at-top-customers
- CalMatters Digital Democracy: AB 1609 (CalMatters, 등급 B, event): https://calmatters.digitaldemocracy.org/bills/ca_202520260ab1609
- Korea Times 금융 (The Korea Times, 등급 B, event): https://koreatimes.co.kr/business/banking-finance/20261211/banks-grapple-with-calls-from-ai-agents-acting-on-behalf-of-customers
- 아주경제 금융 (아주경제, 등급 B, event): https://www.ajunews.com/view/20261208140600626
- 비즈니스워치 금융 (비즈니스워치, 등급 B, event): https://news.bizwatch.co.kr/article/finance/2026/10/28/0017/

## 고정 검색어 (queries.json)
```json
{
 "question": "S4",
 "ko": [
  "은행 콜센터 AI 처리율 상담 인력",
  "AICC 상담 업무 비중 AI 에이전트 금융",
  "AI 비서 대리 전화 콜센터 응대 지침",
  "통신사 고객센터 AI 상담 비중 상담사",
  "카드사 보험사 AI 상담 콜봇 처리 비중"
 ],
 "en": [
  "AI agent resolution rate customer service announced",
  "Gartner survey customer service AI human agent",
  "AI SDR outbound reply rate benchmark",
  "sellers using AI agents survey sales",
  "Sierra OR Decagon OR Fin customers resolution"
 ],
 "counter": [
  "rehire customer service staff after AI chatbot",
  "AI customer service complaints human agent law",
  "AI 상담 불만 상담원 연결 안돼"
 ],
 "watch": [
  "Salesforce",
  "Fin(옛 Intercom)",
  "Zendesk",
  "Sierra",
  "Decagon",
  "ServiceNow",
  "Gartner",
  "Forrester",
  "Gong",
  "Klarna",
  "KB국민은행",
  "신한은행",
  "우리은행",
  "하나은행",
  "NH농협은행",
  "KT",
  "SK텔레콤",
  "LG유플러스",
  "금융감독원",
  "한국소비자원",
  "캘리포니아 AB 1609"
 ]
}
```

## 미확인 단서
- 없음 (`tools/intake.py leads S4` 결과 0건, 2026-12-19)

## 결과물
- 기간 안 사건·지표를 공식 발표·1차 자료·주요 언론에서 빈 구간 없이 모은다. 원문을 직접 연 것만 확인으로 표시한다.
- 한 줄 답 형식의 각 칸에 대한 현재 답과 근거, 판정 가능한 분석 전망 후보(6~18개월 마감, 조건·방법·반론 포함).
- 이전 아티클·이전 판정은 넣지 않았다(백지 조사).
