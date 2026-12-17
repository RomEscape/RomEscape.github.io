---
title: "CueUnbind는 긴 풀이를 어떻게 줄일까?"
date: 2026-11-25
project: QFFT
status: 진행 중
idea: 후보
idea_rank: 1
method_name: CueUnbind
method_examples:
  - title: 같은 문제를 왜 두 배나 길게 풀었을까?
    kind: 실제 생성 예시
    problem: '작은 복숭아 통조림 한 캔의 열량 40 kcal가 하루 필요 열량의 2%라면, 하루에 필요한 열량은 얼마일까요?'
    comparison: '같은 모델이 Okay로 시작한 풀이는 626토큰, To로 시작한 풀이는 300토큰이었습니다. 둘 다 2,000 kcal를 맞혔습니다.'
    assessment: '짧은 풀이도 2,000 × 0.02 = 40으로 검산했습니다. 첫 단어가 길이를 결정했는지는 별도 실험으로 확인했습니다.'
summary: '쉬운 문제까지 길게 푸는 습관은 어디서 생길까요? CueUnbind는 수학 모델을 다시 미세조정하지 않고 두 곳의 가중치를 고쳐, 답을 시작하는 방식과 풀이 중 지시문이 미치는 영향을 함께 바꿉니다. 헤드 9개와 뉴런 64개를 고치자 MATH 3,000문항에서 평균 출력이 36.7% 줄었고 정답률은 80.6%에서 81.1%로 바뀌었습니다.'
published: true
---

<div class="cu-intro">
<style>
#method-examples:has(+ .prose .cu-intro),.prose:has(>.cu-intro){max-width:100%}
main.inner:has(.cu-intro){gap:18px}
main:has(.cu-intro) .lead{max-width:76ch}
main:has(.cu-intro) .meta{margin:0}
#method-examples:has(+ .prose .cu-intro) h2{font-size:18px}
#method-examples:has(+ .prose .cu-intro) dt{color:var(--muted);font-size:14px}
@media(min-width:765px){#method-examples:has(+ .prose .cu-intro) dl{display:grid;grid-template-columns:1fr 1.15fr 1fr;gap:3px 22px;grid-auto-flow:column;grid-template-rows:auto 1fr;font-size:15px;line-height:1.6;margin:12px 0 2px}#method-examples:has(+ .prose .cu-intro) dd{margin:0}}
.cu-intro,.cu-lab{--cu-a:#08685f;--cu-b:#6347a2;--cu-weak:#e6f4ef;--cu-tint:#f2eefb}
@media(prefers-color-scheme:dark){.cu-intro,.cu-lab{--cu-a:#78dfc5;--cu-b:#cbb6ff;--cu-weak:#14342f;--cu-tint:#34294a}}
.cu-intro figure{margin:18px 0 25px}
.cu-intro svg{width:100%;height:auto;display:block}
.cu-intro .cu-narrow{display:none}
.cu-jump{scroll-margin-top:14px}
.cu-lab{margin:18px 0;background:var(--sheet);padding:18px 21px;border-radius:14px;border:1px solid var(--rule);font-variant-numeric:tabular-nums}
.cu-lab>input{width:1.18em;height:1.18em;margin:0 6px 0 0;vertical-align:-2px;accent-color:var(--cu-a);cursor:pointer}
.cu-lab>input:focus-visible+label{outline:2px solid var(--accent);outline-offset:3px}
.cu-lab>label{margin-right:18px;cursor:pointer;font-weight:680}
.cu-obs{display:none;margin-top:15px;border-top:1px solid var(--rule);padding-top:13px}
.cu-obs h3{margin:0 0 9px;font-size:16px}
.cu-nums{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.cu-nums span{color:var(--muted);font-size:14px}
.cu-nums strong{display:block;color:var(--ink);font-size:24px;line-height:1.4}
.cu-measure{display:grid;grid-template-columns:9.6em 1fr 3em;align-items:center;font-size:14px;gap:10px;margin-top:8px}
.cu-measure>span{background:var(--cu-weak);height:12px;overflow:hidden;border-radius:4px}
.cu-measure i{background:var(--cu-a);display:block;height:100%}
.cu-measure+.cu-measure>span{background:var(--cu-tint)}
.cu-measure+.cu-measure i{background:var(--cu-b)}
#cu-m:checked~#cu-h:checked~.cu-both,#cu-m:checked~#cu-h:not(:checked)~.cu-monly,#cu-m:not(:checked)~#cu-h:checked~.cu-honly,#cu-m:not(:checked)~#cu-h:not(:checked)~.cu-base{display:block}
@media(max-width:690px){.cu-intro .cu-narrow{display:block;max-width:410px;margin:auto}.cu-intro .cu-wide{display:none}.cu-lab{padding:14px 12px}.cu-nums strong{font-size:21px}.cu-lab>label{margin-right:6px;font-size:14px}.cu-nums span{font-size:13px}}
@media print{.cu-lab>input,.cu-lab>label{display:none}.cu-lab .cu-obs{display:block;break-inside:avoid}}
.cu-brief{max-width:77ch}.cu-brief li{margin-bottom:.35em}.cu-note{font-size:14px;color:var(--muted)}.cu-lab{margin:12px 0}.cu-intro figure{margin:12px 0 16px}.cu-brief a,.cu-note a{text-underline-offset:3px}
.cu-intro nav{display:flex;flex-wrap:wrap;gap:5px 18px;border-block:1px solid var(--rule);padding:10px 0;font-size:14px}
.cu-intro nav a{font-weight:650;text-underline-offset:4px}
.cu-intro figcaption{margin:10px 0 0;color:var(--muted);font-size:14px;line-height:1.65}
.cu-fold{margin:15px 0;border:1px solid var(--rule);border-radius:9px;background:var(--sheet);padding:12px 17px;font-size:.94em}
.cu-fold summary{color:var(--accent);font-weight:680;cursor:pointer}
.cu-fold p:last-child{margin-bottom:3px}
.cu-intro :is(h2,h3),.cu-jump{scroll-margin-top:18px}
.cu-intro p,.cu-fold p{max-width:79ch}
.cu-intro p,.cu-intro li,.cu-fold,.cu-intro figcaption{word-break:keep-all;overflow-wrap:anywhere}
.cu-trial{padding:18px 20px 15px;background:var(--sheet);border:1px solid var(--rule);border-radius:10px;font-variant-numeric:tabular-nums}
.cu-trial .cu-step{display:grid;grid-template-columns:12em minmax(0,1fr) 5em;gap:12px;align-items:center;margin:10px 0;font-size:15px}
.cu-step i{background:var(--rule);height:12px;border-radius:3px;overflow:hidden}
.cu-step i:before{content:"";display:block;background:var(--bar);width:var(--pct);height:100%}
.cu-step b{text-align:right}
.cu-trial .cu-pair{border-top:1px solid var(--rule);margin-top:18px;padding-top:12px;line-height:1.55;font-size:15px}
.cu-pair>div{display:flex;align-items:baseline;justify-content:space-between;flex-wrap:wrap;gap:0 12px;padding:3px 0}
.cu-pair b{color:var(--cu-a)}
.cu-pair div+div b{color:var(--cu-b)}
.cu-pair span{color:var(--muted);font-size:14px}
@media(max-width:620px){.cu-trial{padding:10px 13px}.cu-trial .cu-step{grid-template-columns:minmax(0,1fr) auto;gap:4px 6px;margin:12px 0;font-size:14px}.cu-step i{grid-area:2/1/3/3;height:9px}.cu-pair>div{display:grid;gap:0}.cu-pair>div+div{margin-top:7px}}
</style>
<nav aria-label="CueUnbind 본문 순서"><a href="#cu-origin">아이디어의 출발점</a><a href="#cu-test">첫 단어 실험</a><a href="#cu-how">구조도</a><a href="#cu-pick">편집 위치 선정</a><a href="#cu-compare">직접 비교</a><a href="#cu-proof">최종 검증</a></nav>
<h2 id="cu-origin">QFFT에서 얻은 힌트</h2>
<p><strong>쉬운 문제에 쓰는 계산을 줄이면서도, 틀린 답을 고칠 기회는 남길 수 있을까요?</strong> 위 문제에서 626토큰짜리 답은 문제를 다시 말하고 어떤 비율을 구해야 할지 되물었습니다. 300토큰짜리 답은 곧바로 40 = 0.02 × x라는 식을 세우고 마지막에 검산까지 했습니다. <strong>추가 계산이 정답에 도움이 될 때 더 오래 풀게 하는 것</strong>이 이 연구에서 말하는 적응형 추론의 목표입니다.</p>
<p>출발점은 <strong>같은 모범 풀이를 배워도 학습할 때 무엇을 함께 읽느냐에 따라 풀이 습관이 달라진다</strong>는 관찰이었습니다. Qwen2.5-7B-Instruct에 LIMO의 긴 풀이 817개를 가르칠 때, <strong>표준 지도 미세조정(SFT)</strong>은 지시문과 질문 뒤에 모범 답변을 쓰도록 합니다. <strong>QFFT</strong>(Question-Free Fine-Tuning)는 학습할 때 풀이만 보여 줍니다. 그러면 풀이를 이어 가는 법은 배워도 특정 질문에서 긴 답을 시작하는 연습은 하지 않습니다. 실제 시험에서는 두 모델 모두 질문을 받습니다.</p>
<p>어느 차이가 컸을까요? 학습 때 질문을 보여 줄지, 답의 첫 단어까지 맞히도록 할지를 하나씩 바꿨습니다. 풀이를 다시 검토할 때 자주 쓰는 <strong>Wait</strong>가 한 번이라도 나온 답은 표준 SFT에서 98%였습니다. 질문만 빼면 94%, 첫 토큰을 맞히는 훈련만 빼면 93%였지만 <strong>둘을 함께 뺀 A2에서는 34%</strong>로 내려갔습니다. QFFT는 37%였습니다.</p>
<details class="cu-fold"><summary>학습에서 첫 토큰을 뺀다는 뜻은 무엇일까?</summary>
<p>예를 들어 모범 답이 “Okay, let me …”라면 A2도 Okay를 읽고 그 뒤를 이어 쓰는 법은 배웁니다. 첫 자리에서 Okay를 선택했는지만 학습 점수에 반영하지 않습니다. 질문 내용만 비우고 첫 자리까지 채점한 모델은 A1입니다.</p>
<p>위 비율은 같은 MATH 500문항을 모델별로 한 번씩 푼 결과입니다. Wait 뒤에는 오류를 바로잡는 검산도 있습니다. 그래서 실제 출력 토큰 수와 정답률도 따로 확인했습니다.</p>
</details>
<p>여기서 CueUnbind의 아이디어가 나왔습니다. <strong>이미 긴 풀이를 배운 모델에서도, 특정 단서를 만나면 긴 풀이를 쓰는 습관만 약하게 만들 수 있을까?</strong> 이를 확인하려고 답을 시작하는 순간과 그 뒤의 풀이를 나눠 봤습니다.</p>
<h2 id="cu-test">첫 단어를 똑같이 줘도 차이가 남을까?</h2>
<p>위 열량 문제의 두 답은 지시문을 뺀 표준 SFT가 같은 문제를 네 번 푼 결과 중 두 개입니다. 첫 단어의 영향을 분리하려고 이번에는 <strong>To</strong>를 미리 써 주고, MATH 500문항에서 추론 지시문을 둘 때와 뺄 때를 비교했습니다.</p>
<figure class="cu-trial">
<strong>표준 SFT의 평균 출력 토큰 수</strong>
<div class="cu-step" style="--pct:100%;--bar:var(--muted)"><span>지시문 유지, 자유롭게 시작</span><i aria-hidden="true"></i><b>4,510</b></div>
<div class="cu-step" style="--pct:85.61%;--bar:var(--cu-a)"><span>지시문 유지, To로 시작</span><i aria-hidden="true"></i><b>3,861</b></div>
<div class="cu-step" style="--pct:61.93%;--bar:var(--cu-b)"><span>지시문 제거, To로 시작</span><i aria-hidden="true"></i><b>2,793</b></div>
<div class="cu-pair">
<div><span>지시문 유지, 첫 인칭대명사가 I인 답 89%</span><div lang="en">To solve this problem, <b>I</b> need to …</div></div>
<div><span>지시문 제거, 첫 인칭대명사가 I인 답 13%</span><div lang="en">To solve this problem, <b>we</b> need to …</div></div>
</div>
<figcaption>문장 두 개는 표현 차이를 보여 주는 예입니다. 89%와 13%는 To로 시작한 답 전체에서 처음 나온 인칭대명사를 기준으로 셌습니다.</figcaption>
</figure>
<p><strong>첫 단어가 같아도 평균 1,068토큰 차이가 남았습니다.</strong> 지시문에 따라 I와 we의 쓰임도 달라졌습니다. 그래서 두 단어를 단서로 삼으면 답을 끝까지 생성하지 않고도 지시문이 어느 경로로 전달됐는지 추적할 수 있습니다. I가 긴 풀이를 일으킨다는 근거는 없었습니다.</p>
<h2 id="cu-how">CueUnbind는 한 모델의 두 곳을 고칩니다</h2>
<p><strong>어텐션 헤드</strong>는 앞에서 읽은 정보를 현재 자리로 가져옵니다. <strong>다층 퍼셉트론(MLP)</strong>은 그 자리의 정보를 변환합니다. 헤드에서는 지시문이 전달되는 경로를, MLP에서는 첫 단어를 고르기 직전의 상태를 바꿨습니다.</p>
<figure class="cu-structure"><div class="cu-wide"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 526" width="880" height="526" role="img" aria-label="CueUnbind 구조도. 학습을 마친 표준 SFT에서 지시문을 전달하는 헤드와 답 시작에 민감한 뉴런의 출력 가중치를 편집합니다. 편집 후에는 원래 입력으로 답을 생성합니다." font-family="Pretendard, Noto Sans CJK KR, Apple SD Gothic Neo, Malgun Gothic, sans-serif"><rect x="0.5" y="0.5" width="879" height="525" rx="16" fill="#f6f9fc" stroke="#d6e1eb"/><text x="24" y="36" font-size="22" text-anchor="start" fill="#182e4b" font-weight="750">CueUnbind</text><text x="856" y="34" font-size="15" text-anchor="end" fill="#465d73" font-weight="600">가중치 편집 과정</text><rect x="180" y="54" width="520" height="55" rx="9" fill="#182e4b" stroke="none"/><text x="440.0" y="88" font-size="19" text-anchor="middle" fill="#ffffff" font-weight="700">Qwen2.5-7B-Instruct로 학습한 LIMO SFT</text><path d="M440 109 V124 H227 V140 M440 124 H653 V140" fill="none" stroke="#798da4" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/><path d="M222 139h10l-5 7z" fill="#465d73"/><path d="M648 139h10l-5 7z" fill="#465d73"/><rect x="22" y="149" width="410" height="250" rx="11" fill="#ffffff" stroke="#d1dfe7"/><text x="39" y="178" font-size="17" text-anchor="start" fill="#08685f" font-weight="730">지시문을 전달하는 헤드</text><text x="39" y="201" font-size="14" text-anchor="start" fill="#465d73" font-weight="500">어텐션 헤드 20개 또는 9개</text><rect x="35" y="216" width="384" height="87" rx="7" fill="#e0f3ed" stroke="none"/><text x="47" y="241" font-size="15" text-anchor="start" fill="#08685f" font-weight="700" font-family="ui-monospace, Consolas, monospace">Please reason step by step,</text><path d="M49 249 h230" fill="none" stroke="#08685f" stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round"/><path d="M58 249v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="50" y="260" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M99 249v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="91" y="260" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M140 249v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="132" y="260" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M181 249v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="173" y="260" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M222 249v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="214" y="260" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M263 249v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="255" y="260" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><text x="45" y="295" font-size="13" text-anchor="start" fill="#08685f" font-weight="600">앞 절 6토큰이 보내는 정보</text><text x="39" y="329" font-size="16" text-anchor="start" fill="#08685f" font-weight="750" font-family="ui-monospace, Consolas, monospace">o_proj</text><text x="39" y="356" font-size="15" text-anchor="start" fill="#182e4b" font-weight="550">선택한 헤드의 출력에서 앞 절이</text><text x="39" y="379" font-size="15" text-anchor="start" fill="#182e4b" font-weight="550">전하는 방향 성분을 제거합니다.</text><rect x="448" y="149" width="410" height="250" rx="11" fill="#ffffff" stroke="#d1dfe7"/><text x="465" y="178" font-size="17" text-anchor="start" fill="#6347a2" font-weight="730">응답 시작에 민감한 뉴런</text><text x="465" y="201" font-size="14" text-anchor="start" fill="#465d73" font-weight="500">21번 층 MLP의 뉴런 64개</text><rect x="461" y="216" width="384" height="87" rx="7" fill="#f1ecfb" stroke="none"/><text x="653.0" y="240" font-size="14" text-anchor="middle" fill="#6347a2" font-weight="620">첫 토큰을 고르기 직전의 상태</text><path d="M501 263H805" fill="none" stroke="#b7a7d7" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/><path d="M800 263H510m9 -6l-9 6 9 6" fill="none" stroke="#6347a2" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/><circle cx="805" cy="263" r="5" fill="#6347a2"/><circle cx="501" cy="263" r="4" fill="#6347a2"/><text x="501" y="290" font-size="14" text-anchor="middle" fill="#6347a2" font-weight="700">To 쪽</text><text x="799" y="290" font-size="14" text-anchor="middle" fill="#6347a2" font-weight="700">Okay 쪽</text><text x="465" y="329" font-size="16" text-anchor="start" fill="#6347a2" font-weight="750" font-family="ui-monospace, Consolas, monospace">down_proj</text><text x="465" y="356" font-size="15" text-anchor="start" fill="#182e4b" font-weight="550">특정 뉴런이 켜질 때 시작 상태를</text><text x="465" y="379" font-size="15" text-anchor="start" fill="#182e4b" font-weight="550">To 쪽으로 옮기는 성분을 더합니다.</text><path d="M227 399V416H653V399 M440 416v16" fill="none" stroke="#798da4" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/><path d="M435.0 431h10l-5 7z" fill="#465d73"/><rect x="104" y="441" width="672" height="65" rx="9" fill="#182e4b" stroke="none"/><text x="440.0" y="467" font-size="18" text-anchor="middle" fill="#ffffff" font-weight="700">편집한 모델 하나로 추론</text><text x="440.0" y="491" font-size="15" text-anchor="middle" fill="#dee9fa" font-weight="500">기존 시스템 프롬프트와 질문을 넣고 모델이 첫 단어부터 직접 생성합니다.</text></svg></div><div class="cu-narrow"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 364 802" width="364" height="802" role="img" aria-label="CueUnbind 구조도. 학습을 마친 표준 SFT에서 지시문을 전달하는 헤드와 답 시작에 민감한 뉴런의 출력 가중치를 편집합니다. 편집 후에는 원래 입력으로 답을 생성합니다." font-family="Pretendard, Noto Sans CJK KR, Apple SD Gothic Neo, Malgun Gothic, sans-serif"><rect x="0.5" y="0.5" width="363" height="801" rx="16" fill="#f6f9fc" stroke="#d6e1eb"/><text x="18" y="30" font-size="17" text-anchor="start" fill="#182e4b" font-weight="750">CueUnbind</text><text x="18" y="54" font-size="15" text-anchor="start" fill="#465d73" font-weight="550">기존 모델의 가중치 두 곳을 편집</text><rect x="15" y="71" width="334" height="49" rx="8" fill="#182e4b" stroke="none"/><text x="182.0" y="102" font-size="15" text-anchor="middle" fill="#ffffff" font-weight="700">Qwen2.5-7B-Instruct   /   LIMO SFT</text><path d="M182 120v14" fill="none" stroke="#465d73" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/><path d="M177.0 133h10l-5 7z" fill="#465d73"/><rect x="15" y="143" width="334" height="250" rx="11" fill="#ffffff" stroke="#d1dfe7"/><text x="32" y="172" font-size="17" text-anchor="start" fill="#08685f" font-weight="730">지시문을 전달하는 헤드</text><text x="32" y="195" font-size="14" text-anchor="start" fill="#465d73" font-weight="500">어텐션 헤드 20개 또는 9개</text><rect x="28" y="210" width="308" height="87" rx="7" fill="#e0f3ed" stroke="none"/><text x="40" y="235" font-size="15" text-anchor="start" fill="#08685f" font-weight="700" font-family="ui-monospace, Consolas, monospace">Please reason step by step,</text><path d="M42 243 h230" fill="none" stroke="#08685f" stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round"/><path d="M51 243v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="43" y="254" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M92 243v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="84" y="254" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M133 243v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="125" y="254" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M174 243v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="166" y="254" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M215 243v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="207" y="254" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M256 243v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="248" y="254" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><text x="38" y="289" font-size="13" text-anchor="start" fill="#08685f" font-weight="600">앞 절 6토큰이 보내는 정보</text><text x="32" y="323" font-size="16" text-anchor="start" fill="#08685f" font-weight="750" font-family="ui-monospace, Consolas, monospace">o_proj</text><text x="32" y="350" font-size="15" text-anchor="start" fill="#182e4b" font-weight="550">선택한 헤드의 출력에서 앞 절이</text><text x="32" y="373" font-size="15" text-anchor="start" fill="#182e4b" font-weight="550">전하는 방향 성분을 제거합니다.</text><rect x="15" y="407" width="334" height="250" rx="11" fill="#ffffff" stroke="#d1dfe7"/><text x="32" y="436" font-size="17" text-anchor="start" fill="#6347a2" font-weight="730">응답 시작에 민감한 뉴런</text><text x="32" y="459" font-size="14" text-anchor="start" fill="#465d73" font-weight="500">21번 층 MLP의 뉴런 64개</text><rect x="28" y="474" width="308" height="87" rx="7" fill="#f1ecfb" stroke="none"/><text x="182.0" y="498" font-size="14" text-anchor="middle" fill="#6347a2" font-weight="620">첫 토큰을 고르기 직전의 상태</text><path d="M68 521H296" fill="none" stroke="#b7a7d7" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/><path d="M291 521H77m9 -6l-9 6 9 6" fill="none" stroke="#6347a2" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/><circle cx="296" cy="521" r="5" fill="#6347a2"/><circle cx="68" cy="521" r="4" fill="#6347a2"/><text x="68" y="548" font-size="14" text-anchor="middle" fill="#6347a2" font-weight="700">To 쪽</text><text x="290" y="548" font-size="14" text-anchor="middle" fill="#6347a2" font-weight="700">Okay 쪽</text><text x="32" y="587" font-size="16" text-anchor="start" fill="#6347a2" font-weight="750" font-family="ui-monospace, Consolas, monospace">down_proj</text><text x="32" y="614" font-size="15" text-anchor="start" fill="#182e4b" font-weight="550">특정 뉴런이 켜질 때 시작 상태를</text><text x="32" y="637" font-size="15" text-anchor="start" fill="#182e4b" font-weight="550">To 쪽으로 옮기는 성분을 더합니다.</text><path d="M182 657v19" fill="none" stroke="#465d73" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/><path d="M177 675h10l-5 7z" fill="#465d73"/><rect x="15" y="687" width="334" height="98" rx="9" fill="#182e4b" stroke="none"/><text x="182.0" y="714" font-size="17" text-anchor="middle" fill="#ffffff" font-weight="700">편집한 모델 하나로 추론</text><text x="182.0" y="742" font-size="14" text-anchor="middle" fill="#dee9fa" font-weight="500">기존 시스템 프롬프트와 질문을 넣고</text><text x="182.0" y="764" font-size="14" text-anchor="middle" fill="#dee9fa" font-weight="500">모델이 첫 단어부터 직접 생성합니다.</text></svg></div><figcaption>두 편집을 같은 모델에 미리 적용합니다. 실제로 문제를 풀 때는 원래 지시문과 질문을 그대로 넣습니다. 모델이 첫 단어를 직접 고르고, 필요하면 Wait를 쓰며 검산할 수도 있습니다.</figcaption></figure>
</div>

<div class="cu-jump" id="cu-pick"></div>

## 784개 헤드와 수많은 뉴런 중 어디를 고를까?

### 어텐션 헤드에서 지시문이 전달되는 길 찾기

모델에 `To solve this problem,`까지 써 주고 다음 단어로 **I와 we 중 어느 쪽에 더 높은 점수를 주는지** 봤습니다. 28개 층에 28개씩 있는 헤드 784개가 모두 지시문을 읽으면 I를 선호했습니다. 질문과 풀이 내용은 계속 읽을 수 있게 두고 추론 지시문만 가리자 we를 선호했습니다.

이제 한 헤드씩 지시문을 다시 읽게 합니다. **다시 읽었을 때 I 쪽으로 크게 움직이면 그 헤드가 지시문의 영향을 전달하는 후보**입니다. 영향이 작은 후보부터 빼고 남은 묶음에서 다시 측정했습니다. 마지막으로 실제 풀이를 생성해 **20개**를 골랐습니다.

한편 I와 we 두 단어만 보면 다른 표현을 놓칠 수 있습니다. 그래서 **다음에 올 모든 토큰의 확률**을 비교하는 방법도 시험했습니다. 지시문을 뺀 같은 모델의 출력을 기준으로 새로 고른 결과가 **9개**입니다.

<details class="cu-fold"><summary>왜 20개와 9개일까? 두 선정 실험의 기준</summary>
<p><strong>20개를 고른 실험.</strong> 모델이 단어에 매긴 점수인 로짓으로 I와 we의 차이를 쟀습니다. 지시문을 모두 읽으면 +4.28, 모두 가리면 −3.22로 전체 변화는 7.50입니다. 한 헤드만 복원했을 때 관찰한 최대 이동은 0.73이었습니다. 전체 비교는 20문항, 단일 헤드 비교는 8문항에서 측정했습니다.</p>
<p>답의 시작 상태를 조정한 뒤 쉬운 57문항에서 최대 4,096토큰까지 생성했습니다. 모든 헤드가 지시문을 읽지 못하게 하자 답의 23%에 Wait가 나왔습니다. 차이가 10%p 이내인 가장 작은 후보를 찾았습니다. 8개, 13개, 20개만 가렸을 때 각각 46%, 35%, 30%여서 20개가 통과했습니다. 이때 전체 로짓 변화의 81%를 재현했다는 수치는 선정 후 계산한 결과입니다.</p>
<p><strong>9개를 고른 실험.</strong> MLP를 편집한 모델에서 같은 풀이를 읽히며 시스템 프롬프트 유무에 따른 다음 토큰 확률 분포를 비교했습니다. 모델 가중치는 고정하고 76문항으로 헤드별 영향력을 조절하는 임시 계수 784개만 맞췄습니다. 나머지 24문항에서 두 분포의 차이를 가장 많이 줄인 후보와 비교해, 그 효과의 90% 이상을 낸 가장 작은 묶음이 9개였습니다. 최종 모델에는 임시 계수가 남지 않습니다.</p>
</details>

**실제로 고친 값**은 선택한 헤드의 출력을 전달하는 가중치(`o_proj`)입니다. “Please reason step by step,” 여섯 토큰에서 가져온 정보가 만드는 방향 성분을 출력에서 제거합니다. 예를 들어 ‘단계별로 풀라’는 문구의 영향은 줄이면서 ‘최종 답을 상자 안에 적으라’는 형식 지시와 질문은 계속 읽게 합니다.

### MLP에서 첫 단어를 고르기 직전의 상태 바꾸기

모델이 질문을 다 읽으면, 첫 단어를 고르기 직전의 정보가 숫자 묶음으로 나타납니다. 이를 **내부 상태**라고 부릅니다. Okay를 선호할 때와 To를 선호할 때의 상태를 모아 두 평균 사이의 방향을 구했습니다.

21번 층에서 답을 시작할 때 유독 강하게 반응한 **뉴런 64개**를 골랐습니다. 이 뉴런들이 시작할 때와 비슷하게 반응할수록 상태를 **To 쪽으로** 옮기도록 출력 가중치(`down_proj`)를 고쳤습니다. 두 편집 모두 모든 위치에 적용되므로 뒤에 비슷한 상태가 나타나면 그때도 영향을 줄 수 있습니다.

<details class="cu-fold"><summary>평균으로 방향을 구하는 예시와 21번 층을 고른 근거</summary>
<p>400문항을 시스템 프롬프트가 있는 경우와 없는 경우로 각각 읽혀 상태 800개를 모았습니다. 첫 토큰의 Okay와 To 로짓 차이로 정렬한 뒤 양 끝 266개씩을 골라 각 자리의 숫자를 평균 냈습니다. 실제 상태 하나에는 숫자 3,584개가 있습니다.</p>
<p>숫자 세 개로 줄여 보면 Okay 쪽 평균이 (5, 2, 1), To 쪽 평균이 (2, 2, 1)일 때 To 쪽으로 가는 방향은 (−3, 0, 0)입니다. 이 방향으로 길이 2만큼 옮기면 (4, 3, 2)는 (2, 3, 2)가 됩니다. 실제 평균 차이에는 문제 내용의 차이도 섞일 수 있습니다.</p>
<p>25문항에서 한 번에 한 층의 상태만 옮겨 봤습니다. Okay, Alright, Ok로 시작할 확률의 합은 원래 99.98%였고, 14번 층에서 옮기면 98.61%, 18번 2.65%, 21번 0.0010%, 24번 0.0024%였습니다. 시험한 층 중 21번에서 이미 거의 0에 도달했습니다.</p>
<p>그래서 21번 층의 뉴런 18,944개 중 응답 시작 때의 활성이 다른 위치에 비해 큰 64개를 사용했습니다. 24번 층보다 정확도가 높다거나 64개가 최적이라는 결론까지 낼 수는 없습니다.</p>
</details>

<div class="cu-jump" id="cu-compare"></div>

## 두 곳을 함께 고쳐야 했을까?

**시작 상태를 바꾸자 헤드 편집의 효과가 커졌습니다.** 쉬운 문제를 짧게 푼 비율은 헤드만 고치면 13%에서 14%로 거의 그대로였습니다. MLP를 고친 상태에서 같은 헤드 편집을 더하면 44%에서 77%로 올랐습니다.

여기서 ‘쉬운 문제’는 학습 전 모델이 맞힌 문제입니다. ‘짧은 풀이’는 Wait처럼 검토를 나타내는 표현의 사용 패턴으로 분류했습니다. 아래에서 두 편집을 켜고 끄며 같은 MATH 500문항을 조건별로 한 번씩 푼 결과를 비교해 보세요.

<div class="cu-lab" role="group" aria-label="두 편집의 실제 실험 결과 비교">
<input id="cu-m" type="checkbox" checked><label for="cu-m">MLP 뉴런 64개</label><input id="cu-h" type="checkbox" checked><label for="cu-h">어텐션 헤드 9개</label>
<section class="cu-obs cu-both"><h3>두 지점을 함께 편집</h3><div class="cu-nums"><span>평균 토큰<strong>2,529</strong></span><span>정답률<strong>88.8%</strong></span><span>RAK<strong>35.6</strong></span></div><div class="cu-measure">쉬운 문제에서 짧게<span><i style="width:77%"></i></span><b>77%</b></div><div class="cu-measure">어려운 문제에서 짧게<span><i style="width:30%"></i></span><b>30%</b></div></section>
<section class="cu-obs cu-monly"><h3>MLP만 편집</h3><div class="cu-nums"><span>평균 토큰<strong>3,376</strong></span><span>정답률<strong>87.8%</strong></span><span>RAK<strong>17.0</strong></span></div><div class="cu-measure">쉬운 문제에서 짧게<span><i style="width:44%"></i></span><b>44%</b></div><div class="cu-measure">어려운 문제에서 짧게<span><i style="width:8%"></i></span><b>8%</b></div></section>
<section class="cu-obs cu-honly"><h3>헤드만 편집</h3><div class="cu-nums"><span>평균 토큰<strong>4,552</strong></span><span>정답률<strong>87.2%</strong></span><span>RAK<strong>4.4</strong></span></div><div class="cu-measure">쉬운 문제에서 짧게<span><i style="width:14%"></i></span><b>14%</b></div><div class="cu-measure">어려운 문제에서 짧게<span><i style="width:2%"></i></span><b>2%</b></div></section>
<section class="cu-obs cu-base"><h3>편집 전 표준 SFT</h3><div class="cu-nums"><span>평균 토큰<strong>4,510</strong></span><span>정답률<strong>86.8%</strong></span><span>RAK<strong>3.9</strong></span></div><div class="cu-measure">쉬운 문제에서 짧게<span><i style="width:13%"></i></span><b>13%</b></div><div class="cu-measure">어려운 문제에서 짧게<span><i style="width:2%"></i></span><b>2%</b></div></section>
</div>

<details class="cu-fold"><summary>쉬운 문제와 짧은 풀이는 어떻게 구분했을까? RAK 읽는 법</summary>
<p>학습 전 모델이 맞힌 416문항을 쉬운 문제로, 틀린 84문항을 어려운 문제로 분류했습니다. Wait가 네 번 이상 나오거나 Wait와 Alternatively가 함께 나오면 긴 풀이로 분류했습니다. 앞에서 Wait가 한 번이라도 나오는지 살핀 실험과는 기준이 다릅니다.</p>
<p>RAK는 쉬운 문제와 짧게 푼 문제가 얼마나 일치하는지, 우연히 일치할 몫을 빼고 계산한 값입니다. 두 곳을 고치자 쉬운 416문항 중 321개, 어려운 84문항 중 25개를 짧게 풀었습니다. 이때 RAK는 35.6입니다. 모든 문제를 짧게 풀면 0입니다.</p>
<p>MLP 편집에 다른 헤드 9개를 더한 경우는 16.7, 같은 헤드에서 무작위 방향을 지운 경우는 14.2였습니다. MLP만 고친 17.0과 비슷했습니다. 어떤 헤드에서 어떤 정보를 줄이는지가 중요하다는 단서입니다.</p>
</details>

<div class="cu-jump" id="cu-proof"></div>

## 3,000문항에서도 정확도를 지켰을까?

편집 위치를 고를 때 쓰지 않은 MATH 3,000문항을 모델별로 네 번씩 풀었습니다. 아래 두 CueUnbind 모델은 같은 MLP 뉴런 64개를 고쳤고 헤드를 고른 방법이 다릅니다.

| 모델 | 평균 출력 토큰 | 정답률 |
|---|---:|---:|
| 표준 SFT | 6,209 | 80.6% |
| CueUnbind 헤드 9개 | 3,931 | 81.1% |
| CueUnbind 헤드 20개 | 3,523 | 80.8% |
| QFFT | 4,351 | 81.9% |

**표준 SFT보다 평균 출력은 36.7%와 43.3% 줄었습니다.** 정답률 차이의 95% 신뢰구간은 각각 [−0.3, +1.3]%p와 [−0.6, +1.0]%p로, 정확도도 올랐다고 단정하기 어렵습니다. 두 편집 모델 모두 QFFT보다 짧게 풀었지만 정답률은 각각 0.8%p, 1.2%p 낮았습니다.

**어떤 검산을 남겨야 할까요?** 입력 지시문과 첫 단어만 바꿔도 짧아지는 경우가 있었습니다. 가중치 편집의 장점은 기존 입력을 유지할 수 있다는 점입니다. 각 문제에 꼭 필요한 길이까지 찾았는지는 아직 모릅니다. 다음에는 같은 풀이에서 검산 직전에 멈춘 답과 끝까지 이어 쓴 답을 비교해, 추가 계산이 오답을 바로잡은 경우와 같은 답을 반복한 경우를 구분하려 합니다.

<p class="cu-note"><a href="../research/qfft-adaptive-reasoning.html">QFFT 연구 배경</a>　<a href="2026-12-07-a-method-walkthrough.html">그림으로 보는 방법론</a>　<a href="https://github.com/RomEscape/RomEscape.github.io/blob/46af9e336891750d4f99cee384e2fcc3782bc853/content/experiments/2026-11-25-b-where-adaptivity-comes-from.md">전체 실험 기록 64건</a></p>
