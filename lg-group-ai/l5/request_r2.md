# L5 딥리서치 요청서 — 2회차 (질문 버전 v1.0)

- 블로그: LG Group AI
- 질문 번호: L5 · AI for Science / Bio / Materials / Battery
- 회차: R2 (월간 딥리서치 순환) · 실행일 2026-12-26
- 조사 기간: 최근 3개월(2026-09-26 ~ 2026-12-26). 지표는 기간 안 최신 공개값. 기간 이전 자료는 비교 기준선으로만 표시
- 이전 아티클: 넣지 않음 (백지 조사)

## 고정 질문
AI가 소재·배터리·신약의 탐색과 개발을 얼마나 개선하며, 연구 결과는 실험·제품·사업화로 어디까지 이어지는가?

## 주간 스캔 범위
EXAONE Discovery·AI Co-Scientist, 펩타이드·항체 신약 탐색, 배터리 소재 AI(양극재·전해질·첨가제·건식 전극), 화장품 원료 발굴, R&D 데이터 플랫폼(ELN·LIMS), 화학 에이전틱 AI, 특허·IP 인텔리전스

## 한 줄 답 형식
1. **분야별 연구 단계:** 신약 · 배터리 소재 · 화장품 원료 · 기타 소재마다 가상 탐색 → 실험 검증 → 제품·임상 진입 → 사업화
2. **개선 폭:** 탐색 속도·개발 기간의 결과치와 목표치 구분

## 추적 지표 (v1.0)
| ID | 지표 | 단위 | 정의 | 우선 출처 |
|---|---|---|---|---|
| L5-T1 | 탐색 속도 | 기간·건 | AI 탐색 물질 수와 소요 기간 | LG AI연구원 발표 |
| L5-T2 | 실험 검증 결과 | 건 | AI 발굴 물질의 실험 효과 발표 | 학회·회사 발표 |
| L5-T3 | 제품·임상 진입 | 건 | AI 발굴 물질의 제품 출시·임상 진입 | 회사 발표 |
| L5-T4 | 외부 연구 협력 | 건 | 바이오텍·소재 플랫폼 협력 계약 | 회사 발표 |
| L5-T5 | 개발 기간 단축 | % | 계열사 R&D 기간 단축 목표·결과 | 계열사 발표 |
| L5-T6 | 특허·논문 | 건 | LG AI연구원 특허 출원·논문 | LG AI연구원 |
| L5-T7 | 소재 생성 AI 성능 | 순위 | 소재 생성 AI 벤치마크 순위 | 벤치마크 |
| L5-T8 | 외부 플랫폼 사업 | 곳 | 외부 소재 AI 플랫폼 참여·고객 | 회사 발표 |

## 출처 기준
- 우선: LG AI연구원·계열사 보도자료, 학회 발표
- 허용(등급 B): 주요 언론
- 주의: 탐색 속도는 회사 발표 수치로 표시, 목표치와 결과치 구분

## 우선 확인 출처 (출처 레지스트리)
- LG 보도자료 (LG AI연구원·LG화학·LG에너지솔루션·LG생활건강) (LG, 등급 A, event): https://www.lg.co.kr/media/release/30563
- LG에너지솔루션 뉴스룸 (AI R&D·소재) (LG에너지솔루션, 등급 A, event): https://news.lgensol.com/company-news/supplementary-stories/4920/
- The Korea Herald·헤럴드경제 (LG AI 바이오·소재 보도) (헤럴드미디어, 등급 B, event): https://www.koreaherald.com/article/10910098
- 바이오스펙테이터 (LG화학 AI 신약) (바이오스펙테이터, 등급 B, event): https://www.biospectator.com/news/view/30144

## 고정 검색어 (queries.json)
```json
{
 "question": "L5",
 "ko": [
  "LG AI연구원 엑사원 디스커버리 신소재 협력",
  "LG화학 AI 신약 후보물질 전임상 임상",
  "LG에너지솔루션 AI 소재 탐색 자동 실험 배터리 개발",
  "람시딜 LG생활건강 제품 출시",
  "디앤디파마텍 LG AI연구원 펩타이드 후보"
 ],
 "en": [
  "LG AI Research EXAONE Discovery materials",
  "LG Chem AI drug discovery candidate preclinical",
  "LG Energy Solution AI battery materials discovery autonomous lab",
  "LabGenius LG Chem option",
  "CuspAI AI Materials Foundry LG CNS customer"
 ],
 "counter": [
  "AI drug discovery clinical failure hype",
  "AI materials discovery claims not validated experiment",
  "AI designed drug candidates phase 1 success rate"
 ],
 "watch": [
  "LG AI연구원 (lgresearch.ai, lg.co.kr 보도자료)",
  "LG화학 생명과학사업본부",
  "LG에너지솔루션 뉴스룸",
  "LG생활건강",
  "LG CNS",
  "디앤디파마텍",
  "LabGenius Therapeutics",
  "갤럭스(Galux)",
  "CuspAI",
  "한국화학연구원(KRICT)",
  "Flagship Pioneering"
 ]
}
```

## 미확인 단서
- 없음 (`tools/intake.py leads L5` 결과 0건, 2026-12-26)

## 결과물
- 기간 안 사건·지표를 공식 발표·1차 자료·주요 언론에서 빈 구간 없이 모은다. 원문을 직접 연 것만 확인으로 표시한다.
- 한 줄 답 형식의 각 칸에 대한 현재 답과 근거, 판정 가능한 분석 전망 후보(6~18개월 마감, 조건·방법·반론 포함).
- 이전 아티클·이전 판정은 넣지 않았다(백지 조사).
