# S1 딥리서치 요청서 — 2회차 (질문 버전 v1.0)

- 블로그: AI Sales & Marketing
- 질문 번호: S1 · AI Search & GEO
- 회차: R2 (월간 딥리서치 순환) · 실행일 2026-12-19
- 조사 기간: 최근 3개월(2026-09-19 ~ 2026-12-19). 지표는 기간 안 최신 공개값. 기간 이전 자료는 비교 기준선으로만 표시
- 이전 아티클: 넣지 않음 (백지 조사)

## 월간 판정 질문
AI 답변에서 브랜드는 얼마나 노출·인용되고, AI 유입은 검색 유입을 얼마나 대신하고 있으며, 노출을 가르는 신호는 무엇인가?

## 주간 스캔 범위
AI 검색·답변 플랫폼, 브랜드 노출·인용, 콘텐츠·상품 데이터, AI 유입과 전환

## 한 줄 답 형식
1. **유입 저울:** 검색에서 잃는 클릭(제로클릭·AI 요약의 클릭 감소) vs AI에서 얻는 유입(비중·성장·전환율)
2. **인용 신호 순위:** AI 답변에 브랜드가 노출·인용되는 데 영향이 큰 신호의 순위와 근거 강도

## 추적 지표 (v1.0)
| ID | 지표 | 단위 | 정의 | 우선 출처 |
|---|---|---|---|---|
| S1-T1 | AI 유입 비중 | % | 웹사이트 전체 세션 중 AI 답변 플랫폼 유입 | Conductor, GA4 패널 |
| S1-T2 | AI 유입 성장·플랫폼 점유 | 배·% | AI 유입 증가 배수, ChatGPT·Gemini 등 점유 | GA4 패널 연구 |
| S1-T3 | AI 유입 전환율 | % | AI 유입의 전환율, 비AI 대비 | Adobe Digital Insights |
| S1-T4 | 검색 클릭 감소 | % | 제로클릭 비율, AI 요약 노출 시 클릭률, 퍼블리셔 검색 유입 | SparkToro·Similarweb, Pew, Chartbeat |
| S1-T5 | AI 답변 노출 면적 | %·명 | AI Overviews 노출 비율, AI Mode 이용자·쿼리 비중 | Google 발표, Conductor, SparkToro |
| S1-T6 | 인용 원천·형식·신호 | %·상관계수 | 인용되는 도메인·콘텐츠 형식, 노출과 신호의 상관 | Ahrefs, Seer, Wix, Peec |
| S1-T7 | AI 검색 광고 | — | AI 답변 안 광고의 형식·시장·출시 | Google, OpenAI 발표 |
| S1-T8 | 한국 AI 검색 | % | 네이버 AI 브리핑 적용 비율, 검색 점유율, AI탭 | 네이버 실적 발표, 인터넷트렌드 |

## 출처 기준
- 우선: 플랫폼 실적 발표, 1차 패널 데이터(Adobe·Similarweb·Chartbeat), 공개 방법론 연구
- 허용(등급 B): GEO·SEO 업체 연구(방법론 공개 시), 주요 언론
- 주의: GEO 업체 연구는 이해관계자 자료로 표시, 조사 기간 이전 연구는 기준선 표시


## 우선 확인 출처 (출처 레지스트리)
- Google Ads & Commerce 블로그 (Google, 등급 A, event): https://blog.google/products/ads-commerce/ads-in-ai-mode-global/
- OpenAI 뉴스(ChatGPT 광고 발표) (OpenAI, 등급 A, event): https://openai.com/index/chatgpt-ads-expands-26-new-countries/
- Google Ads 도움말: AI 검색 경험 속 광고 (Google, 등급 A, event): https://support.google.com/google-ads/answer/18826097?hl=en
- Alphabet 실적 CEO 발언 (Google, 등급 A, quarterly): https://blog.google/company-news/inside-google/message-ceo/alphabet-earnings-q3-2026/
- Alphabet 실적 콜 녹취록 (Alphabet IR, 등급 A, quarterly): https://s206.q4cdn.com/479360582/files/doc_events/2026/Oct/28/2026_Q3_Earnings_Transcript.pdf
- Adobe 뉴스룸(Adobe Digital Insights) (Adobe, 등급 A, event): https://news.adobe.com/news/2026/12/us-cyber-monday-hits-record
- Ahrefs 블로그 데이터 연구 (Ahrefs, 등급 B, monthly): https://ahrefs.com/blog/ai-overviews-on-branded-searches/
- Chartbeat 분기 퍼블리셔 유입(SEJ 보도) (Search Engine Journal / Chartbeat, 등급 B, quarterly): https://searchenginejournal.com/chartbeat-search-share-north-american-publishers-q3-2026/593673
- Similarweb AI Search 블로그 (Similarweb, 등급 B, monthly): https://aisearch.similarweb.com/blog/gen-ai-stats/
- SE Ranking AI 트래픽 연구 (SE Ranking, 등급 B, event): https://seranking.com/blog/ai-traffic-research-study/
- 네이버 리포트(서비스브리프) (NAVER, 등급 A, event): https://www.navercorp.com/media/naverReportsDetail?seq=10034853
- 네이버 분기 실적 컨퍼런스콜(국내 보도) (데일리안 등, 등급 B, quarterly): https://www.dailian.co.kr/news/view/1714112
- 인터넷트렌드 검색 점유율(국내 보도) (CEO스코어데일리 등, 등급 B, monthly): https://www.ceoscoredaily.com/page/view/2026012012203407918

## 고정 검색어 (queries.json)
```json
{
 "question": "S1",
 "ko": [
  "네이버 AI 브리핑 적용 비율",
  "네이버 AI탭 광고 이용자",
  "GEO 대행 AI 검색 최적화 브랜드",
  "인터넷트렌드 검색 점유율 네이버 구글",
  "생성형 AI 검색 유입 전환율 국내"
 ],
 "en": [
  "ChatGPT ads advertisers countries",
  "Google AI Mode ads expansion",
  "AI Overviews study Ahrefs citations",
  "AI referral traffic share study",
  "Chartbeat search referrals publishers"
 ],
 "counter": [
  "Perplexity ads pause advertisers",
  "AI referral traffic small share decline",
  "AI Mode usage flat leveled off"
 ],
 "watch": [
  "OpenAI",
  "Google/Alphabet",
  "Microsoft Bing/Copilot",
  "Perplexity",
  "NAVER",
  "Kakao",
  "Adobe Digital Insights",
  "Similarweb",
  "Chartbeat",
  "SparkToro/Datos",
  "Ahrefs",
  "Conductor",
  "Profound",
  "Peec AI",
  "이노션·제일기획·대홍기획"
 ]
}
```

## 미확인 단서
- 없음 (`tools/intake.py leads S1` 결과 0건, 2026-12-19)

## 결과물
- 기간 안 사건·지표를 공식 발표·1차 자료·주요 언론에서 빈 구간 없이 모은다. 원문을 직접 연 것만 확인으로 표시한다.
- 한 줄 답 형식의 각 칸에 대한 현재 답과 근거, 판정 가능한 분석 전망 후보(6~18개월 마감, 조건·방법·반론 포함).
- 이전 아티클·이전 판정은 넣지 않았다(백지 조사).
