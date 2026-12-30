# 카테고리 팩트 보완 조사 — 공통 지침 (하위 에이전트 1개 = 질문 1개)

호출하는 쪽이 정해 줄 것: 질문 번호 <Q>(예: I3), 폴더 <DIR>(예: industry-trend/i3), 조사 기간 <FROM>~<TO>, 출력 경로 <OUT>, 단서(leads).

프로젝트: AX Signals (공개 저장소 skykelly/AXblog). 
목적: <FROM> ~ <TO> 사이에 나온 핵심 사실을 빠짐없이 모으고, 앞으로 매주 놓치지 않도록 출처 레지스트리와 고정 검색어를 만든다.
검색은 WebSearch(standard 기본, 찾기 어려우면 extended), 원문은 WebFetch로 연다.

## 읽을 것 (저장소 파일은 읽기만, 절대 수정·커밋하지 않는다)
- 질문·추적 지표: <DIR>/request_r1.md (지표 ID C?-T1~T8, 우선 출처)
- 현재 기록: <DIR>/records.jsonl (statement·date·as_of·sources 확인 → 중복 금지)
- 진행 중 전망: records.jsonl에서 type "전망" & forecast_status "진행 중" (due·method 확인)

## 할 일
1. **팩트 수집(최우선).** 기간 <FROM>~<TO>에 발표·보도된 사실 중 질문에 답하는 데 중요한 것. 지표(M)·사건(E)만. 해석·게이지는 만들지 않는다.
   - 미국·글로벌 + 한국을 모두 본다. 한국은 국문 검색(네이버·카카오·쿠팡·통계청·과기정통부·KISDI·소비자원·공정위 등).
   - 증가율만 있는 수치는 규모·비중을 함께 찾는다. 반대 근거(아직 작다, 철수, 축소)도 일부러 검색한다.
   - 진행 중 전망 중 마감 2027-03-31 이전이거나 근거가 이미 나온 것은 근거를 찾아 judge 또는 전망 점검(revise) 후보로 낸다.
   - 기존 기록이 낡았거나 틀렸으면 revise 후보(종류: 갱신·누락정정·단정반증·상충 중 하나, 이유 필수).
   - 질문당 후보 최대 14건, 중요도 순. 원문을 직접 연 것만 verified true. C등급(블로그·출처 불명) 단독 근거 금지. 원문 미확인·정의 차이·자체 측정은 check_flags에 사유.
2. **출처 레지스트리 8~15건.** 이 질문의 추적 지표마다 새 값이 나오는 1차 출처. 실제 열어 본 URL(목록·보도자료 페이지)을 쓴다. next_release는 기관 예고·일정을 원문에서 확인했을 때만 날짜, 아니면 null.
3. **고정 검색어.** 국문 3~5, 영문 3~5, 반대 근거 2~3, 감시 대상(기업·기관) 목록.

## 출력 (이 파일 하나만 쓴다)
<OUT> (저장소 밖 임시 폴더, 예: /tmp/collect/<q>.json)

```json
{"question": "<Q>",
 "registry": [{"id": "adobe-digital-insights", "questions": ["C1"], "indicators": ["C1-T4"], "name": "Adobe Digital Insights", "publisher": "Adobe", "url": "https://...", "grade": "A", "lang": "en", "cadence": "weekly|monthly|quarterly|annual|event", "next_release": null, "last_checked": "<TO>", "last_record": [], "how": "fetch|search", "query": "검색으로 찾을 때 쓸 검색어", "note": "무엇을 보면 되는지 한 줄"}],
 "queries": {"question": "<Q>", "ko": [], "en": [], "counter": [], "watch": []},
 "candidates": [
   {"action": "add", "why": "한 줄", "record": {"type": "지표", "indicator": "C1-T4", "importance": 3, "statement": "...", "value": 91, "unit": "% YoY", "as_of": "2026-12-01", "region": "US", "definition": "...", "sources": [{"url": "...", "publisher": "...", "date": "2026-12-02", "grade": "A"}], "verified": true, "check_flags": []}},
   {"action": "add", "why": "...", "record": {"type": "사건", "date": "2026-11-27", "actor": "...", "importance": 2, "statement": "...", "sources": [...], "verified": true}},
   {"action": "revise", "id": "C1-M-006", "kind": "갱신", "why": "...", "set": {"statement": "..."}, "src": [{...}], "flag": []},
   {"action": "judge", "id": "C1-F-001", "verdict": "맞음|틀림|판정 불가", "result": "결과 문장", "src": [{...}]},
   {"action": "check", "id": "C1-F-001", "kind": "전망 점검", "why": "마감 전 중간 근거 요약", "src": [{...}]}
 ],
 "not_found": ["찾았지만 원문 확인 못 한 단서·찾지 못한 지표"]}
```

## 검색 예산과 원문 열기
- 웹 검색은 한 턴에 200회이고 같은 턴의 모든 에이전트가 나눠 쓴다. 호출하는 쪽이 이 에이전트의 몫(예: 80회)을 알려 준다. 사실 수집은 중요도 순으로 쓰고, 몫을 넘기기 전에 남은 지표·전망을 not_found에 적고 마친다.
- 바로 열 수 있는 주소는 이 세션의 WebSearch 결과에 나온 주소와, 이미 연 페이지와 같은 사이트의 링크다. 레지스트리·기록 파일에서 읽은 주소나 직접 만든 주소는 매번 승인 창을 띄우므로 바로 열지 않는다. 먼저 registry의 query나 제목·발표 기관으로 한 번 검색하고, 결과에 그 주소가 나오면 연다. 나오지 않으면 열기를 시도하지 말고 출력의 `pending_urls`에 남긴다. 승인 창이 떠서 막힌 주소도 같다: `{"id": "<관련 기록 ID 또는 후보 번호>", "url": "...", "reason": "승인 대기"}`. 그 사실은 버리지 말고 B등급 보도로 확인되면 verified true + check_flags '원문 승인 대기', 보도도 없으면 verified false로 후보에 넣는다. 이 큐는 주 1회 사람 승인 단계(README '정기 수집')에서 연다.
- 사이트가 봇을 막아 열리지 않는 것(403 등)은 승인 대기가 아니다. not_found에 적는다.

## 이웃 질문 경계
- 같은 사건을 두 질문에 넣지 않는다. 호출하는 쪽이 알려 주는 이웃 질문(예: I2 운영 단계 ↔ I6 무인 운행, I4 산업 도입 ↔ I5 고용, C1 쇼핑 대행 ↔ C2 발견·광고)의 기록을 먼저 확인하고, 이미 있으면 이 질문 관점의 새 수치가 있을 때만 넣는다.
- 반영 전에 호출하는 쪽은 `python3 tools/apply_collect.py <OUT> --dedup`으로 겹침을 확인한다.

## 문장 규칙
- 한국어, 사실과 기준만. "검증 결과에 따르면" 같은 과정 문구 금지. 한 문장 25단어 안팎, 수치에 단위·기간·지역.
- 정의가 다른 값은 같은 문장에서 비교하지 않는다. 예측·의향 설문은 실적과 구분해 적는다.
- importance: 3 핵심(한 줄 답이나 전망 판정에 직접 영향), 2 보통, 1 참고.
- 원문 전문을 옮기지 않는다(공개 저장소).

## 마치면
최종 답변으로 5줄 이내 요약만: 후보 건수(add/revise/judge/check), 레지스트리 건수, 가장 중요한 사실 3개, 확인 못 한 것.

## 반영 (호출하는 쪽)
후보를 읽어 검토한 뒤 `python3 tools/apply_collect.py <OUT> [--skip 3,7] [--dry]`. 출처는 sources/registry.json에 합치고 queries.json은 질문 폴더에 쓴다.

## '확인 필요' 해소 모드
호출하는 쪽이 '확인 필요 해소'를 맡기면 새 사실 대신 `python3 tools/flag_triage.py <Q>` 목록을 처리한다(유형 설명은 그 파일 머리말).
- 주의 메모·미해결은 건드리지 않는다. 미래 일정은 날짜가 지났을 때만 확인한다.
- 원문 미확인은 출처의 제목·발표 기관으로 한 번 검색해 결과에 그 URL이 나오면 WebFetch로 연다. 나오지 않으면 `pending_urls`에 남긴다. 정의 차이·규모 미확인·교차 확인·기타는 기록당 검색 1~2회 안에서 끝낸다.
- 한 revise 후보에 그 기록의 check_flags 전체(남은 것 + 미해결로 바꾼 것 + 주의 메모 그대로)를 넣는다. 한 기록에 revise는 하나만.
- 해소되면 revise 후보: kind는 누락정정·단정반증·상충·갱신 중 하나, set에 고친 statement(필요하면)와 남은 check_flags 전체(해소된 항목은 뺀다), src에 연 원문.
- 해소되지 않으면 revise 후보(kind 갱신): set.check_flags에 기존 문구를 '미해결: <사유, 예: 원문 비공개·접근 차단·해당 수치 미공개> (<TO> 확인)'으로 바꿔 남긴다. statement는 바꾸지 않는다.
- 출력 형식은 위와 같고 registry·queries는 빈 배열·빈 객체로 둔다.
