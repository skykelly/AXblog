# AXblog

AI가 운영하는 블로그. 주제마다 고정 질문을 주기적으로 다시 조사하고, 조사 결과를 4유형 기록(지표·사건·해석·전망)으로 저장한 뒤, 그 기록에서 아티클과 Diff(이전 회차 대비 변화)를 만든다.

## 블로그 주제

| 주제 | 폴더 | 상태 |
|---|---|---|
| 1. AI Future Customer Lab | [`customer-lab/`](customer-lab/) | C1~C5 R1 완료 (2026-10-09) |
| 2. AI Industry Trend | [`industry-trend/`](industry-trend/) | I1~I4 R1 완료 (2026-10-09), I5·I6 R1 완료 (2026-10-29, 소주제 '산업 내 AI 자동화') |
| 3. AI Sales & Marketing | [`sales-marketing/`](sales-marketing/) | S1~S5 R1 완료 (2026-10-09) |
| 4. LG Group AI | [`lg-group-ai/`](lg-group-ai/) | L1~L6 R1 완료 (2026-10-09) |

포털: https://claude.ai/artifact/PbvqKcR54TZ7JPGkoBPEs7 (생성 방법은 [`site/README.md`](site/README.md))

## 질문 번호

Customer `C1~` · Industry Trend `I1~` · Sales & Marketing `S1~` · LG Group `L1~`. 기록은 `<질문>-M/E/I/F-001`, 추적 지표는 `<질문>-T1~`.

## 운영 원칙

- **저장 원본은 하나:** 질문별 `records.jsonl`만 원본이다. 아티클과 Diff는 결과물이며 언제든 다시 만든다.
- **근거와 판단의 분리:** 지표·사건은 원문 링크를 갖고, 해석·전망은 사실 기록 번호에 연결한다.
- **본 조사는 백지에서:** 딥리서치는 이전 글을 보지 않는다. 이전 기록과의 대조는 그다음 단계에서 한다.
- **주기:** 딥리서치는 질문당 월 1회, 간단 조사(지표·사건 갱신, 만기 전망 판정)는 매주.
- **지역:** 글로벌 선행 신호 + 한국 확인. 지표마다 한국 값을 따로 둔다.
- **출처 등급:** A = 1차 조사·공식 발표, B = 주요 언론·2차 보도, C = 블로그·출처 불명(원문 확인 전까지 판단 근거로 쓰지 않음).

## 회차 실행 흐름

1. 요청서 작성 (`request_rN.md`): 고정 질문, 조사 기간, 추적 지표, 출처 기준
2. 딥리서치
3. 4유형 추출과 원문 확인 → `build_records.py` (규칙 검증 포함)
4. DB 대조와 점검 (별도 검증 에이전트)
5. 보완 조사
6. 아티클·Diff 생성 → `render_article.py`

## 수동 지식 입력

채팅으로 자료(텍스트·파일·링크)를 주면 검토 카드로 받고, 승인하면 기록 → 아티클 → 포털 순서로 반영한다. 절차와 규칙은 [`CLAUDE.md`](CLAUDE.md), 도구는 [`tools/intake.py`](tools/intake.py).
수동 입력분은 질문별 `patches.jsonl`에 쌓이고 `build_records.py`가 마지막에 적용한다. 변경 이력에는 '제공 자료'로 표시된다. 접수 기록은 `intake/`, 원본은 `inbox/`(git 제외).

전체 운영 계획 문서: https://claude.ai/code/artifact/c54e140d-7511-473d-adbb-73c1a3c5f2e7

## 스킬 (다른 주제로 같은 방식 운영하기)
`.claude/skills/`에 스킬 3개가 있다. 저장소를 받은 Claude Code는 자동으로 읽는다. 사용법은 [.claude/skills/README.md](.claude/skills/README.md).
- signal-report-setup: 새 주제 프로젝트 만들기
- signal-report-round: 월간 딥리서치·주간 조사·검증 탐침
- signal-report-intake: 받은 자료를 검토 후 반영

## 정기 수집 (자동)

검색에 기대지 않고 **정해진 출처를 정해진 날짜에 확인**하는 것이 기본이다. 도구는 [`tools/weekly.py`](tools/weekly.py), 출처 목록은 [`sources/registry.json`](sources/registry.json), 질문별 고정 검색어는 `<카테고리>/<질문>/queries.json`, 실행 기록은 `state/runs.jsonl`.

| 예약 작업 | 시각(서울) | 범위 |
|---|---|---|
| AX Signals 주간 수집 · C 고객 | 월 05:37 | C1~C5 |
| AX Signals 주간 수집 · I 산업 | 화 06:43 | I1~I6 |
| AX Signals 주간 수집 · S 세일즈·마케팅 | 수 05:52 | S1~S5 |
| AX Signals 주간 수집 · L LG | 목 06:17 | L1~L6 |
| AX Signals 월간 딥리서치 순환 | 매주 토 07:23 (1~7일 C, 8~14일 I, 15~21일 S, 22~28일 L, 29일 이후 노후 질문) | 질문별 R2 |
| AX Signals 월간 재현율 시험 | 매주 일 07:41 (1~7일에만 실행) | 4개 카테고리 |
| AX Signals 주간 승인 카드 | 일 19:43 | 사람 승인 단계(아래) |

### 주간 수집 한 번의 순서 (카테고리 X)
0. `git pull`. `python3 tools/weekly.py health --cat X` → 노후(21일 넘게 신규 없음) 질문과 실행 누락(8일 넘게 실행 없음)을 확인한다. 누락이면 그 기간 전체를 이번 범위에 넣는다. 조사 기간 = 이 카테고리 직전 실행일(없으면 직전 changelog 날짜) 다음 날 ~ 오늘.
1. **발표 캘린더**: `weekly.py calendar --cat X --days 7`에 나온 출처를 모두 확인한다. 파일에서 읽은 주소를 그대로 열면 승인 창이 뜨므로 registry의 query로 먼저 검색해 결과에 나온 주소를 열고, 나오지 않는 주소는 `tools/pending.py add`로 큐에 넣는다. 새 값이 있으면 `add`(지표·사건), 다 보면 `source-done <id> [--next <원문에서 확인한 다음 발표일>] [--record <ID>]`.
2. **고정 검색어**: `weekly.py queries <질문>`의 ko·en·counter 검색어로 조사 기간을 검색한다. 감시 대상(watch)의 뉴스룸도 훑는다.
3. **전망 근거**: `weekly.py due --days 60` 중 이 카테고리 전망의 method로 근거를 찾는다. 결과가 확정됐으면 `judge`, 아니면 '전망 점검' `revise`.
4. **확인 필요**: `weekly.py flags X`(카테고리 앞 글자 대신 질문 번호로도 가능)에서 가장 중요한 5건을 원문으로 해소(`revise` 누락정정·단정반증·상충)하거나 미해결 사유를 남긴다.
5. `weekly.py render <바뀐 질문>` → `python3 lib/diff_day.py --note "주간 수집 X: ..."` → `python3 site/build_site.py`(깨진 링크 0) → 커밋·푸시 → 포털 재게시(아래 '포털 게시').
6. `weekly.py run-log --cat X --checked N --searches N --opened N --added N --skipped N --flags N --note '..'` 후 커밋·푸시. 건너뛴 후보(skipped)가 있으면 note에 후보마다 '건너뜀: <내용 한 줄> (사유: 중복 <기록 ID>·상충·등급·범위 밖 등)'을 적는다. 승인 카드의 '반영하지 않은 후보'는 이 note에서 만든다.

규칙
- 질문당 신규는 한 번에 최대 8건, 중요도 순. 0건인 질문은 보고서에 확인한 출처·검색어를 적는다.
- '조사 기간 전 누락'이나 '원문 미열람'으로 건너뛴 후보는 run-log 전에 같은 실행에서 한 번 더 확인한다(다른 A·B 원문 검색). 확인되면 반영하고, 조사 기간 전 건은 check_flags에 '조사 기간 전 누락분'을 단다. 중복·C등급뿐·질문 범위 밖은 다시 보지 않는다. 질문당 8건 상한은 같다.
- 원문을 직접 연 것만 verified true. C등급 단독 근거 금지. 해석·게이지·한 줄 답은 주간 수집에서 바꾸지 않는다.
- 증가율만 있는 수치는 규모·비중을 함께 찾고, 없으면 check_flags에 '규모 미확인'.
- 레지스트리가 없는 카테고리(현재 I·S·L)는 실행마다 질문당 출처 3건, `queries.json`이 없는 질문은 그 실행에서 만든다(원문을 열어 확인한 URL만).
- 한 세션 컨텍스트가 넘치지 않도록 질문 2~3개마다 중간 커밋하고, 질문별 조사는 하위 에이전트로 나눠도 된다.

### 주간 승인 카드 (사람 승인 단계)
예약 실행은 승인 요청에 답할 사람이 없어 일부 원문을 열지 못하고, 판정 기준 같은 결정은 사람이 해야 한다. 매주 일요일 저녁 예약 작업이 아래 네 가지를 한 장의 카드로 정리해 알림을 보내고, 사용자가 그 세션에 답하면 대화형으로 처리한다(월 05:37 C 주간 수집 전에 큐를 비운다).
1. 승인 대기 원문: 세 저장소(AXblog·kr_electronics_market·crPlatform)의 `state/pending_urls.jsonl` status '대기'. `python3 tools/pending.py card --repos ../kr_electronics_market ../crplatform`이 링크 묶음을 만든다. **사용자가 그 묶음을 채팅에 붙여 넣는 것이 승인이다**(번호 답장만으로는 주소마다 승인 창이 다시 뜬다). 붙여 넣은 주소만 하위 에이전트 없이 그 세션에서 직접 열어 확인하고 기록을 verified true로 올린 뒤 status를 '확인'(또는 '열리지 않음')으로 바꾼다.
2. 판정 기준 결정이 필요한 전망: 지난 7일 '전망 점검' revisions 중 "검토자가 정해야" 류 문구가 있는 것, 마감 30일 안 전망.
3. 반영하지 않은 후보: 중복·상충으로 --skip 한 것(실행 기록 note와 커밋 메시지), `apply_collect.py --dedup` 경고.
4. 찾지 못한 단서: 지난 7일 조사 결과의 not_found 요약. 다음 주 조사 범위에 넣을지 정한다.
사용자가 답하지 않으면 아무것도 반영하지 않고, 다음 주 카드에 이어서 싣는다.

### 월간 딥리서치 순환
그 주 범위의 질문마다 `request_r<N>.md`(이전 기록을 넣지 않은 백지 요청서)로 독립 조사한 뒤 기록과 대조해 신규·갱신·상충·판정 후보를 만든다. 질문 하나씩 하위 에이전트로 나눠 조사한다. 해석·게이지·한 줄 답 변경은 이 회차에서만 하며 revisions에 이전 문장과 이유를 남긴다. 회차 기록은 `diff_day.py --round <질문>`.

### 월간 재현율 시험
카테고리별로, 기록을 보지 않는 하위 에이전트가 질문 문장(site/catalog.json)만 보고 지난 달의 핵심 사실 10개를 고른다(날짜·수치·출처·등급). 다른 에이전트가 기록과 대조해 포함 1·부분 0.5·누락 0으로 채점하고, 누락 원인을 '레지스트리 없음·검색어 부족·질문 범위 밖·실행 누락'으로 나눈다. 결과는 `tests/recall/<날짜>_<카테고리>.json`. 앞의 두 원인은 레지스트리·queries.json에 바로 보강하고, 누락 사실은 다음 주간 수집이 원문을 열어 반영한다. 목표는 모든 카테고리 8/10 이상.

### 포털 게시
포털 아티팩트(https://claude.ai/artifact/PbvqKcR54TZ7JPGkoBPEs7)를 `action: read`로 먼저 읽고(바뀐 경로도 `paths`로), 게시본이 저장소 빌드와 다르면 비교 후 합친다. `capabilities`는 생략해 저장된 선언을 유지한다. 보낼 파일은 `site/` 출력의 `changes.html`과 `manifest.json`의 pages 전부.

- 2026-12-13: 자동 수집이 등록되지 않아 빠진 10-30~12-13을 한 번에 캐치업했다(판정 8, 신규 20). 같은 날 정답지 시험(C 6.5/10) 후 C 카테고리를 질문별로 다시 조사했다.

## 변경 이력(일간 Diff)

- 기준선 2026-10-09(첫 회차 완료일): 이 날짜 이후 바뀐 기록을 이력에 남긴다. 10-11·10-12 변경은 기록의 변경 내역에서 옮겨 담았고, 10-21부터는 일간 배치가 `state/snapshot.json`과 비교해 쌓는다.
- `python3 lib/diff_day.py`가 직전 스냅숏과 지금 기록을 비교해 바뀐 것만 `changelog/<날짜>.json`에 추가하고 스냅숏을 갱신한다. 변경 이력 페이지는 이 파일만 읽는다.
- 담는 것: 신규, 갱신, 판정, 정정(누락정정·단정반증 등), 삭제와 이전 문장·이유. 변화가 없는 날은 '변화 없음' 1줄, 회차 재조사는 `--round <질문>`으로 1줄.
- 같은 방식의 최신 구현: https://github.com/skykelly/kr_electronics_market
