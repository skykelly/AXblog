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
호출하는 쪽이 '확인 필요 해소'를 맡기면 새 사실 대신 `python3 tools/weekly.py flags <Q> --min 0` 의 기록마다 원문(A/B)을 찾아 연다.
- 해소되면 revise 후보: kind는 누락정정·단정반증·상충·갱신 중 하나, set에 고친 statement(필요하면)와 남은 check_flags 전체(해소된 항목은 뺀다), src에 연 원문.
- 해소되지 않으면 revise 후보(kind 갱신): set.check_flags에 기존 문구를 '미해결: <사유, 예: 원문 비공개·접근 차단·해당 수치 미공개> (<TO> 확인)'으로 바꿔 남긴다. statement는 바꾸지 않는다.
- 출력 형식은 위와 같고 registry·queries는 빈 배열·빈 객체로 둔다.
