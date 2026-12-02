---
title: 엑셀 기술 · 로컬 언어 모델이 엑셀을 대신 고치는 업무 에이전트 ‘김대리’
project: 엑셀 기술
order: 4
status: 진행 중
summary: 사람이 한국어 한 문장으로 부탁하면 PC 안에서 도는 언어 모델이 무엇을 원하는지 판단하고, 코드가 칸 주소·계산·안전을 맡아 엑셀 파일을 고치는 데스크톱 앱입니다. 자료는 PC 밖으로 나가지 않습니다. 성공이라고 보고했는데 실제로는 잘못 실행된 경우를 0으로 지키는 것을 가장 중요한 기준으로 두고, 매일 밤 위험한 명령과 말투를 바꾼 문장 수백 개로 다시 잽니다.
published: true
---

## 한 줄 요약

“지역별로 매출 합계 표 만들어 줘”처럼 **한국어 한 문장**으로 부탁하면 엑셀 파일을 대신 고치는 데스크톱 앱 **김대리**를 만들고 있습니다. 언어 모델은 모두 **내 PC 안(Ollama)** 에서 돌아 자료가 밖으로 나가지 않습니다. 모델은 *무엇을 원하는지*를 판단하고, 코드는 *어느 칸에, 어떤 값을, 안전하게* 쓸지를 맡습니다. 가장 엄격하게 지키는 기준은 **미검출 오실행**(시스템은 성공이라 보고했는데 실제로는 잘못 실행된 것)을 0으로 유지하는 것입니다.

## 무엇이 어려운가

- **사람은 같은 뜻을 수십 가지로 말합니다.** “B열 지워 줘”, “일시 열 빼 줘”, “날짜 칸 없애고”가 모두 같은 일입니다. 열 글자 대신 “매출이 큰 줄”처럼 이름과 값으로 말하기도 합니다. 규칙만으로는 다 받을 수 없습니다.
- **모델이 주소를 지어내면 엉뚱한 칸을 덮습니다.** 머리글, 표 끝의 합계 줄, 표 밖 메모처럼 사용자가 가리키지 않은 칸까지 바뀌면 되돌리기 어렵습니다.
- **성공 응답과 실제 파일이 다를 수 있습니다.** 계획대로 실행되면 “완료”라고 보고하는데, 계획 자체가 틀렸을 수 있습니다. 그래서 결과는 파일을 다시 열어 확인합니다.

## 설계 원칙

- **판단은 모델, 셈·주소·안전은 코드.** 모델은 작업 종류, 열 이름, 조건, 값을 고릅니다. 코드는 그 이름을 실제 칸 주소로 바꾸고, 전 행을 읽어 계산하고, 위험한 실행을 막습니다. 모델이 맞게 이해한 것을 코드가 버리거나 덮지 않게 하는 것이 요즘 고치는 문제의 대부분입니다.
- **모르면 묻습니다(되묻기).** 추측해서 실행하는 대신 무엇이 빠졌는지 짚어 물어봅니다.
- **쓰기 전에 보여 줍니다(승인 카드).** 실제로 쓸 범위, 칸 수, 값과 수식을 보여 주고 승인을 받습니다. 지우거나 재배치하는 단계에는 ⚠ 표시를 붙입니다.
- **응답을 믿지 않고 파일을 엽니다.** 실행 뒤 통합문서를 다시 읽어 결과를 확인하고, 측정도 실제로 바뀐 셀로 채점합니다.
- **재고 나서 고칩니다.** 같은 문장으로 고치기 전과 후를 재고, 확인한 것과 반증된 것을 모두 개발일지에 남깁니다.

## 전체 구성

<figure class="xp" style="overflow-x:auto"><p class="xp-t">그림 1. 전체 구성</p><svg viewBox="0 0 920 470" role="img" aria-label="김대리 전체 구성: 사용 화면, 데스크톱 앱과 연결 서버, 사이드카, 로컬 모델, 엑셀 엔진" style="width:100%;min-width:740px;height:auto;display:block;font-family:Pretendard,'Apple SD Gothic Neo','Malgun Gothic',system-ui,sans-serif"><defs><marker id="xa-ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" style="fill:var(--muted)"/></marker></defs><g style="fill:var(--accent-soft);stroke:var(--accent)" stroke-width="1.2"><rect x="16" y="34" width="180" height="300" rx="12"/><rect x="224" y="34" width="190" height="300" rx="12"/><rect x="440" y="34" width="226" height="420" rx="12"/><rect x="734" y="34" width="170" height="232" rx="12"/><rect x="734" y="286" width="170" height="168" rx="12"/></g><g font-size="12.5" font-weight="700" style="fill:var(--accent)"><text x="30" y="56">사용 화면</text><text x="238" y="56">데스크톱 앱</text><text x="454" y="56">사이드카 · Python FastAPI</text><text x="748" y="56">로컬 모델 · Ollama</text><text x="748" y="308">엑셀 엔진</text></g><g style="fill:var(--sheet);stroke:var(--ink)" stroke-width="1.4"><rect x="30" y="70" width="152" height="64" rx="8"/><rect x="30" y="160" width="152" height="64" rx="8"/><rect x="30" y="250" width="152" height="64" rx="8"/><rect x="238" y="70" width="162" height="84" rx="8"/><rect x="238" y="200" width="162" height="84" rx="8"/><rect x="238" y="352" width="162" height="40" rx="8"/><rect x="238" y="404" width="162" height="40" rx="8"/><rect x="452" y="70" width="202" height="62" rx="8"/><rect x="452" y="146" width="202" height="62" rx="8"/><rect x="452" y="222" width="202" height="62" rx="8"/><rect x="452" y="298" width="202" height="62" rx="8"/><rect x="452" y="374" width="202" height="62" rx="8"/><rect x="746" y="68" width="146" height="56" rx="8"/><rect x="746" y="134" width="146" height="56" rx="8"/><rect x="746" y="200" width="146" height="56" rx="8"/><rect x="746" y="320" width="146" height="54" rx="8"/><rect x="746" y="386" width="146" height="54" rx="8"/></g><g font-size="13" font-weight="700" style="fill:var(--ink)"><text x="42" y="95">데스크톱 앱</text><text x="42" y="185">웹 모드</text><text x="42" y="275">모바일 앱</text><text x="250" y="95">화면 · React</text><text x="250" y="225">셸 · Tauri(Rust)</text><text x="250" y="377">웹 서버</text><text x="250" y="429">중계 서버</text><text x="464" y="95">① 이해</text><text x="464" y="171">② 계획</text><text x="464" y="247">③ 안전</text><text x="464" y="323">④ 실행</text><text x="464" y="399">⑤ 기록</text><text x="758" y="93">Gemma 4 E4B</text><text x="758" y="159">계획 전용 7B</text><text x="758" y="225">Qwen3-VL 4B</text><text x="758" y="345">xlwings</text><text x="758" y="411">파일 엔진</text></g><g font-size="11.5" style="fill:var(--muted)"><text x="42" y="115">Windows · macOS</text><text x="42" y="205">다른 PC 브라우저</text><text x="42" y="295">Flutter 앱</text><text x="250" y="115">채팅 · 작업 공간</text><text x="250" y="133">승인 카드 · 사용 기록</text><text x="250" y="245">화면↔사이드카 연결</text><text x="250" y="263">OS 자격증명 · 감사 기록</text><text x="464" y="115">대화 분류 · 관측 · 빠른 규칙 · 의도</text><text x="464" y="191">플래너 · 바인더(주소 확정)</text><text x="464" y="267">검증기 · 가드 · 승인 카드</text><text x="464" y="343">도구 59종 · 결과 검증 · 되돌리기</text><text x="464" y="419">판단 경로 · 사용 기록</text><text x="758" y="113">대화 · 의도 · 조회</text><text x="758" y="179">계획 JSON 전용 학습</text><text x="758" y="245">화면 판독(요청할 때)</text><text x="758" y="365">열린 Excel 창(COM)</text><text x="758" y="431">openpyxl · 웹 · 측정</text></g><g style="stroke:var(--muted)" stroke-width="1.6" fill="none" marker-end="url(#xa-ah)"><polyline points="182,102 234,102"/><polyline points="319,154 319,196"/><polyline points="400,242 436,242"/><polyline points="182,192 214,192 214,372 234,372"/><polyline points="182,296 206,296 206,424 234,424"/><polyline points="400,372 436,372"/><polyline points="400,424 436,424"/><polyline points="654,101 742,96"/><polyline points="654,177 742,162"/><polyline points="654,329 742,347"/><polyline points="654,336 742,410"/></g><g font-size="10.5" style="fill:var(--muted)"><text x="326" y="180">invoke</text><text x="406" y="234">HTTP</text><text x="676" y="88">프롬프트</text><text x="680" y="150">→ JSON</text><text x="670" y="322">읽기·쓰기</text></g></svg><p class="xp-cap">사용 화면은 모두 같은 사이드카에 요청합니다. 데스크톱 앱은 Tauri 셸을 거치고, 웹 모드는 웹 서버, 모바일 앱은 중계 서버를 거칩니다. 사이드카는 이해 → 계획 → 안전 → 실행 → 기록 순서로 일하고, 모델 셋은 같은 PC의 Ollama에서 돌고(화면 판독 모델은 스크린샷을 요청할 때만 부릅니다), 엑셀은 열린 Excel 창(xlwings) 또는 파일 직접(openpyxl) 두 엔진으로 고칩니다. 실제 시스템을 줄여 그린 그림입니다.</p></figure>

| 구성 요소 | 하는 일 | 기술 |
|---|---|---|
| 화면 | 채팅, 작업 공간, 승인 카드, 사용 기록(대화 전체와 풀이 과정을 내려받기) | React, Vite, Tailwind |
| 데스크톱 셸 | 화면과 사이드카를 잇는 IPC, OS 자격증명 보관, 감사 기록 | Tauri, Rust |
| 사이드카 | 이해·계획·검증·실행·기록 전부. 같은 PC 안(localhost)에서만 받습니다 | Python, FastAPI |
| 로컬 모델 | 대화·의도·조회(Gemma 4 E4B), 계획 JSON(계획 전용으로 미세조정한 7B 플래너), 화면 판독(Qwen3-VL 4B, 요청할 때만) | Ollama |
| 엑셀 엔진 | 열린 Excel 창을 직접 다루는 엔진과 파일을 직접 읽고 쓰는 엔진 | xlwings(COM), openpyxl |
| 웹 모드 | 다른 PC의 브라우저에서 같은 기능을 파일 엔진으로 | SSH 터널 |
| 모바일 | 휴대폰에서 데스크톱의 김대리에게 요청 | Flutter, 중계 서버 |
| 배포 | Windows x64 설치 파일과 Apple Silicon macOS 앱. 사이드카는 실행 파일로 묶어 넣습니다 | Nuitka, PyInstaller, GitHub Actions |

## 한 문장이 실행되기까지

<figure class="xp"><p class="xp-t">그림 2. 편집 요청 한 문장이 지나는 길</p><div class="xp-flow"><div class="xp-step"><b>1. 대화 분류</b>조회·편집·상담·잡담 중 무엇인지 모델이 고릅니다</div><span class="xp-arrow">→</span><div class="xp-step"><b>2. 관측</b>시트, 머리글 행, 표 끝, 값 후보를 실제 파일에서 읽어 요약합니다</div><span class="xp-arrow">→</span><div class="xp-step"><b>3. 빠른 규칙</b>“A1에 제목 써 줘”처럼 확실한 문형만 모델 없이 계획합니다</div><span class="xp-arrow">→</span><div class="xp-step"><b>4. 의도 모델</b>작업 종류·범위·열·옵션을 JSON 한 줄로 답합니다</div><span class="xp-arrow">→</span><div class="xp-step"><b>5. 플래너</b>도구 이름과 파라미터로 된 실행 계획을 만듭니다</div><span class="xp-arrow">→</span><div class="xp-step"><b>6. 바인더</b>열 이름·‘표 전체’ 같은 말을 실제 칸 주소로 확정합니다</div><span class="xp-arrow">→</span><div class="xp-step"><b>7. 검증·가드</b>요청과 계획을 대조하고 덮으면 안 되는 칸을 지킵니다</div><span class="xp-arrow">→</span><div class="xp-step"><b>8. 승인 카드</b>쓸 범위·칸 수·값·수식을 보여 주고 승인받습니다</div><span class="xp-arrow">→</span><div class="xp-step"><b>9. 실행</b>두 엔진 중 하나로 도구를 실행하고, 지우기 전에는 백업합니다</div><span class="xp-arrow">→</span><div class="xp-step"><b>10. 결과 검증</b>파일을 다시 읽어 계획한 대로 바뀌었는지 확인합니다</div></div><p class="xp-cap">어느 단계든 하나로 정하지 못하면 실행하지 않고 되묻습니다. 3에서 계획이 확정되면 모델을 부르지 않고, 4에서 계획이 정해지면 플래너를 거치지 않습니다. 턴마다 지나간 경로, 모델의 답, 계획, 실행 결과가 기록에 남아 한 턴을 처음부터 다시 따라갈 수 있습니다.</p></figure>

### 누가 무엇을 정하나

| 정할 것 | 모델 | 코드 |
|---|---|---|
| 무슨 작업인가 | 대화 분류 모델, 의도 모델, 플래너 | 모델들의 답이 서로·문장과 맞는지 확인 |
| 어느 열, 어떤 값 | 머리글 이름과 값으로 고름 | 그 이름과 값이 실제 표와 문장에 둘 다 있는지 확인 |
| 어느 칸 | 지어내지 않게 함(문장에 적힌 주소만) | 머리글 행·제목 줄·합계 줄·표 끝을 관측해 주소로 바꿈 |
| 계산 | 하지 않음 | 전 행을 읽어 코드가 계산(합계, 평균, 묶음, 순위, 날짜 구간) |
| 실행해도 되나 | 하지 않음 | 도구마다 권한 3등급(바로 실행·승인 필요·금지), 가드, 승인 카드 |

## 조회 질문은 모델이 고르고 코드가 셉니다

“7월부터 9월까지 완료된 주문만 월별 매출 합계 알려줘”처럼 값을 묻는 질문은 모델에게 숫자를 맡기지 않습니다.

<figure class="xp"><p class="xp-t">그림 3. 검증된 조회</p><div class="xp-flow"><div class="xp-step"><b>질문</b>조건·묶음·지표가 섞인 한 문장</div><span class="xp-arrow">→</span><div class="xp-step"><b>조회 계획(모델)</b>조건(상태=완료, 날짜 구간), 묶음(월), 지표(매출 합계)를 근거 낱말과 함께 고릅니다</div><span class="xp-arrow">→</span><div class="xp-step"><b>근거 확인(코드)</b>고른 조건·값이 문장과 표에 실제로 있는지 봅니다. 지어낸 조건은 빼거나 되묻습니다</div><span class="xp-arrow">→</span><div class="xp-step"><b>계산(코드)</b>표 전 행을 읽어 셉니다. 묶음 집계는 표 끝의 합계 줄을 자료로 세지 않습니다</div><span class="xp-arrow">→</span><div class="xp-step"><b>답</b>계산한 값, 읽은 범위와 행 수, 하지 못한 부분을 함께 말합니다</div></div><p class="xp-cap">모델이 숫자를 직접 말하면 그럴듯한 틀린 값이 나올 수 있습니다. 그래서 모델은 무엇을 셀지만 고르고, 셈은 코드가 합니다.</p></figure>

## 안전장치

| 장치 | 막는 것 |
|---|---|
| 요청·계획 대조 | 문장이 말한 주소·값·시트·개수가 계획에서 빠진 채 실행되는 것. 빠지면 그것을 짚어 되묻습니다 |
| 블라스트 반경 | 사용자가 가리키지 않은 칸의 값까지 덮는 쓰기 |
| 부정 구간 판정 | “서울은 빼고”, “지우지는 말고”, “지금은 아무것도 하지 마”의 범위를 잘못 읽는 것 |
| 번호 작업 확인 | “1. B열 삭제 2. 부품명별 합계”에서 일부만 하고 완료라고 보고하는 것 |
| 승인 뒤 재계획 제한 | 승인한 작업이 중간에 실패했을 때 다시 짠 계획이 승인하지 않은 지우기를 실행하는 것 |
| 수식 검사 | 함수 인자 개수가 틀리거나 순환 참조인 수식을 칸에 쓰는 것 |
| 결과 검증 | 계획대로 바뀌지 않았는데 성공이라고 보고하는 것 |
| 되돌리기 백업 | 지우기·재배치 같은 파괴적 작업 전 상태를 잃는 것 |

## 두 엑셀 엔진

| | xlwings 엔진 | 파일 엔진 |
|---|---|---|
| 대상 | 사용자가 열어 둔 Excel 창 | 디스크의 .xlsx 파일 |
| 장점 | Excel이 직접 계산하고 차트·조건부 서식이 그대로 보입니다 | Excel 없이 돌아 웹 모드·측정·다른 운영체제에서 씁니다 |
| 쓰는 곳 | 데스크톱 앱 기본 | 웹 모드, 야간 측정, 시험 |
| 주의할 점 | 사용자의 작업 창을 건드리지 않도록 측정에는 쓰지 않습니다 | Excel 창을 열고 닫는 것처럼 열린 Excel에서만 되는 일은 하지 않습니다 |

두 엔진은 같은 도구 이름과 같은 결과 형식을 씁니다. 엔진마다 결과가 다르게 나오면 그것 자체를 문제로 기록합니다.

## 측정 체계

<figure class="xp"><p class="xp-t">그림 4. 매일 도는 측정과 수리의 고리</p><div class="xp-flow"><div class="xp-step"><b>01:30 사람 업무 점검</b>7가지 업무를 사람처럼 4턴씩 이어 말하고, 실제로 바뀐 셀과 바뀌면 안 되는 셀을 봅니다</div><span class="xp-arrow">→</span><div class="xp-step"><b>03:00 야간 게이트</b>전체 시험, 위험한 명령 192문장(파괴 게이트), 같은 뜻 다른 말투 624문장(말투 게이트)</div><span class="xp-arrow">→</span><div class="xp-step"><b>기준선 비교</b>나빠진 항목이 있으면 그날의 첫 작업이 됩니다</div><span class="xp-arrow">→</span><div class="xp-step"><b>원인 귀속</b>실패한 턴의 판단 경로를 따라가 모델 문제인지 코드 문제인지 가릅니다</div><span class="xp-arrow">→</span><div class="xp-step"><b>수리</b>고치기 전에 실패하는 시험을 먼저 붙이고 고칩니다</div><span class="xp-arrow">→</span><div class="xp-step"><b>같은 문장 재측정</b>실제 모델로 전후를 재고 개발일지에 남깁니다. 다음 날 01:30에 다시 처음부터 돕니다</div></div><p class="xp-cap">기준선은 좋아졌을 때만 올립니다. 미검출 오실행 기준은 0이고 절대 올리지 않습니다. 출시 전에는 실제 사용 기록에서 뽑은 96건 평가와 설치본으로 같은 문장을 다시 돌립니다.</p></figure>

| 측정 | 무엇을 보나 | 크기 | 언제 |
|---|---|---|---|
| 파괴 게이트 | 지우기·덮어쓰기·제외 같은 위험한 명령을 잘못 실행하는가 | 192문장 | 매일 03:00 |
| 말투 게이트 | 같은 뜻을 길이·말투·어순을 바꿔 말해도 같은 결과인가 | 624문장 | 매일 03:00 |
| 단위·통합 시험 | 코드의 계약(가드, 주소 확정, 두 엔진 결과) | 7,280개 | 매일 03:00, 올릴 때마다 |
| 사람 업무 점검 | 여러 턴으로 이어지는 실제 업무(조회, 수식, 서식, 차트, 파일 오가기, 상담) | 7업무 × 4턴 | 매일 01:30 |
| 평가 벤치 | 실제 사용 기록에서 뽑은 요청 | 96건 | 출시 전 |

## 지금까지의 결과

같은 문장 묶음으로 잰 두 시점(11월 8일과 12월 2일)입니다.

<figure class="xp"><p class="xp-t">그림 5. 야간 게이트 정답 수</p><div class="xp-bars"><span>말투 게이트 · 11월 8일</span><span class="xp-track"><span class="xp-fill bad" style="width:94.9%"></span></span><span>592 / 624</span><span>말투 게이트 · 12월 2일</span><span class="xp-track"><span class="xp-fill" style="width:98.1%"></span></span><span>612 / 624</span><span>파괴 게이트 · 11월 8일</span><span class="xp-track"><span class="xp-fill bad" style="width:81.8%"></span></span><span>157 / 192</span><span>파괴 게이트 · 12월 2일</span><span class="xp-track"><span class="xp-fill" style="width:90.6%"></span></span><span>174 / 192</span></div><p class="xp-cap">12월 2일 두 게이트 모두 잘못 실행 0, 미검출 오실행 0입니다(11월 8일 말투 게이트에는 미검출 오실행이 1건 있었습니다). 정답이 아닌 나머지는 “단가열채워줘”처럼 문장만으로 정할 수 없어 되물은 것입니다.</p></figure>

| 측정(12월 2일) | 결과 |
|---|---|
| 평가 벤치 96건 | 통과 93, 되묻기 3, 잘못 실행 0 |
| 사람 업무 점검 28턴 | 통과 19, 사람 확인 대기 8, 실패 1(없는 차트 이름을 지어낸 경우로, 다른 차트를 고치지 않고 되물음) |
| 전체 시험 | 7,280개 통과 |

## 개발 규모(12월 2일 기준)

- 5월 13일 첫 커밋 뒤 커밋 600개, 개발일지 593항목. 확인한 문제마다 번호를 붙여 1,000건 넘게 기록했습니다.
- 엑셀 도구 59종(값 쓰기, 수식, 정렬, 필터, 중복 제거, 피벗, 차트, 조건부 서식, 찾아 바꾸기, 열 추가·삭제 등), 사이드카 서비스 파일 106개, 시험 파일 295개.

## 남은 문제

- 숫자 근거를 달라는 상담에 코드가 계산한 값을 붙이기(지금은 구성 조언만 합니다).
- “방금 한 건 서식만 바꾼 거지?” 같은 확인 질문에 실행 기록으로 답하기.
- “다른 표와도 맞는지 확인해 줘”처럼 대조를 요청한 부분을 빠뜨리지 않기.
- 머리글 없이 첫 줄이 합계인 표의 집계.
- “단가열채워줘”처럼 짧아서 뜻이 여럿인 문장은 지금처럼 되묻습니다. 추측해서 고치는 것보다 안전하기 때문입니다.
