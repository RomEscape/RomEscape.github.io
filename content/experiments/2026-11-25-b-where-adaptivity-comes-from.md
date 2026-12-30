---
title: "CueUnbind는 긴 풀이를 어떻게 줄일까?"
date: 2026-11-25
project: QFFT
status: 진행 중
idea: 후보
idea_rank: 1
method_name: CueUnbind
rank_reason: MATH 3,000문항에서 헤드 9개와 뉴런 64개를 편집해 표준 SFT보다 평균 출력을 36.7% 줄였다. 문항별로 필요한 계산을 보존했는지가 남은 질문이다.
method_examples:
  - title: 같은 문제를 왜 두 배나 길게 풀었을까?
    kind: 실제 생성 예시
    problem: '작은 복숭아 통조림 한 캔의 열량 40 kcal가 하루 필요 열량의 2%라면, 하루에 필요한 열량은 얼마일까요?'
    comparison: '같은 모델이 Okay로 시작한 풀이는 626토큰, To로 시작한 풀이는 300토큰이었습니다. 둘 다 2,000 kcal를 맞혔습니다.'
    assessment: '짧은 풀이도 2,000 × 0.02 = 40으로 검산했습니다. 첫 단어가 길이를 결정했는지는 별도 실험으로 확인했습니다.'
summary: '쉬운 문제까지 길게 푸는 습관은 어디서 생길까요? CueUnbind는 수학 모델을 다시 미세조정하지 않고 두 곳의 가중치를 고쳐, 답을 시작하는 방식과 풀이 중 지시문이 미치는 영향을 함께 바꿉니다. 헤드 9개와 뉴런 64개를 고치자 MATH 3,000문항에서 평균 출력이 36.7% 줄었고 정답률은 80.6%에서 81.1%로 바뀌었습니다.'
published: true
---

[QFFT 연구 가능성 순위](../research/qfft-adaptive-reasoning.html#priorities) · [헤드 위치와 뉴런 활성 그림](../research/qfft-adaptive-reasoning.html#cue-figure)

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
.cu-select{--cs-a:#08685f;--cs-b:#6347a2;--cs-tint:#e5f3ef;--cs-tintb:#f1edfb;--cs-shared:#b8431d;word-break:keep-all;overflow-wrap:anywhere;line-height:1.75}
@media(prefers-color-scheme:dark){.cu-select{--cs-a:#78dfc5;--cs-b:#cbb6ff;--cs-tint:#14342f;--cs-tintb:#34294a;--cs-shared:#ffab78}}
.cu-select :is(h2,h3,section,figure){scroll-margin-top:15px}
.cu-select>p,.cu-select section>p,.cu-select li{max-width:79ch}
.cu-select .cs-steps{list-style:none;counter-reset:cue;padding:0;margin:16px 0}
.cu-select .cs-steps li{counter-increment:cue;position:relative;min-height:1.7em;padding:0 0 0 37px;margin:0 0 12px}
.cu-select .cs-steps li:before{content:counter(cue);position:absolute;left:0;top:2px;font-size:14px;font-weight:740;color:var(--cs-a);background:var(--cs-tint);border-radius:50%;width:26px;text-align:center;line-height:26px}
.cs-links{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:16px 0 20px}
.cu-select .cs-links a{border:1px solid var(--rule);border-top:3px solid var(--cs-a);background:var(--sheet);border-radius:8px;display:block;text-decoration:none;color:var(--ink);font-size:14px;line-height:1.55;padding:12px 14px}
.cs-links b{display:block;color:var(--cs-a);font-size:16px;margin:0 0 3px}
.cs-links a:hover b{text-decoration:underline;text-underline-offset:3px}
.cs-links a:last-child,#cu-neuron{--cs-a:var(--cs-b);--cs-tint:var(--cs-tintb)}
.cu-select h3{font-size:1.19em;line-height:1.48;color:var(--cs-a);margin:28px 0 10px}
.cu-select table{display:table;width:100%;font-size:.92em;line-height:1.5;font-variant-numeric:tabular-nums;white-space:normal;margin:14px 0 10px}
.cu-select table caption{color:var(--muted);text-align:left;font-size:14px;margin-bottom:8px;font-weight:600}
.cu-select table :is(td,th){text-align:right;padding:7px 10px;white-space:normal;border:0;border-bottom:1px solid var(--rule);background:transparent}
.cu-select thead th{color:var(--muted)}
.cu-select tr>:first-child{text-align:left}
.cu-select tr.cs-chosen :is(td,th){color:var(--cs-a);background:var(--cs-tint);font-weight:740}
.cs-tip{color:var(--muted);font-size:14px}
.cu-select .cs-eq{padding:12px 14px;background:var(--cs-tint);border-radius:6px;line-height:1.65}
.cu-select .cs-map{margin:22px 0;padding:18px 18px 12px;border:1px solid var(--rule);border-radius:10px;background:var(--sheet)}
.cs-map figcaption{font-size:1.05em;color:var(--ink);margin:0 0 10px;font-weight:720}
.cs-row{display:grid;align-items:center;grid-template-columns: minmax(0, .95fr) minmax(0,1.05fr);gap:15px;margin:10px 0 0}
.cs-row p{font-size:.93em;margin:10px 0}
.cs-grid{width:100%;display:block;max-width:394px;height:auto;margin:auto}
.cs-map .cs-choice{display:none}
.cs-map input{position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden}
.cs-map label{display:inline-block;cursor:pointer;font-size:14px;padding:5px 12px;border:1px solid var(--rule);border-radius:7px;margin:0 3px 3px 0;font-weight:640}
.cs-map input:focus-visible+label{outline:2px solid var(--accent);outline-offset:3px}
.cs-map input:checked+label{color:var(--cs-a);border-color:currentColor;background:var(--cs-tint)}
.cs-map #cs-c:checked+label{color:var(--cs-shared);background:var(--sheet)}
.cs-grid :is(.cs-only9,.cs-only20){fill:var(--rule)}
.cs-common{fill:var(--cs-shared)}
#cs-t:checked~.cs-row .cs-only20,#cs-n:checked~.cs-row .cs-only9{fill:var(--cs-a)}
#cs-c:checked~.cs-row .cs-listc,#cs-t:checked~.cs-row .cs-listt,#cs-n:checked~.cs-row .cs-listn{display:block}
.cs-coords{color:var(--muted);font-variant-numeric:tabular-nums;line-height:1.6;font-size:14px}
.cs-map .cs-same{color:var(--cs-shared)}
@media(max-width:690px){.cs-links,.cs-row{grid-template-columns:1fr;gap:6px}.cu-select .cs-links a{padding:9px 12px;border-top:1px solid var(--rule);border-left:3px solid var(--cs-a)}.cs-links b{display:inline;font-size:15px;margin-right:9px}.cu-select .cs-map{padding:12px}.cs-map label{padding:5px 7px;font-size:13px;margin-right:1px}.cu-select .cs-steps li{padding-left:32px}.cu-select table :is(td,th){padding:6px 3px}.cu-select table{font-size:13px;word-break:normal}.cu-select .cu-fold{padding:10px 12px}.cu-select .cu-fold table{font-size:12px}.cu-select h3{font-size:18px}}
@media print{.cu-select .cs-map .cs-choice{display:block}.cs-map label{display:none}}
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

<div class="cu-select" id="cu-pick">
<h2>그림 속 헤드와 뉴런은 어떻게 골랐을까?</h2>
<p><strong>헤드는 두 가지 방법으로 따로 골랐고, 뉴런은 두 버전에서 같은 64개를 썼습니다.</strong> 첫 방법은 지시문을 읽을 때 달라지는 단어를 추적합니다. 두 번째 방법은 같은 풀이에서 다음에 나올 수 있는 모든 토큰의 확률을 비교합니다. 각 숫자를 누르면 선정 근거로 이동합니다.</p>
<div class="cs-links"><a href="#cu-head20"><b>헤드 20개</b>I와 we로 후보를 찾고 실제 풀이로 결정</a><a href="#cu-head9"><b>헤드 9개</b>다음 토큰의 확률 분포로 결정</a><a href="#cu-neuron"><b>뉴런 64개</b>응답 시작에 특히 강한 뉴런을 찾고 개수 비교</a></div>
<section id="cu-head20">
<h3>헤드 20개를 고른 방법</h3>
<ol class="cs-steps">
<li><strong>같은 자리에서 지시문의 영향을 잽니다.</strong> 모든 답에 <code>To solve this problem,</code>까지 써 줍니다. 모델이 다음 단어에 매긴 점수(로짓)로 <strong>I의 점수 − we의 점수</strong>를 계산합니다. 두 표현은 지시문에 따라 자주 바뀌므로, 같은 문장 안에서 그 영향이 남았는지 확인하기 좋습니다.</li>
<li><strong>한 헤드씩 지시문을 다시 읽게 합니다.</strong> 28개 층에 헤드가 28개씩 있습니다. 먼저 784개 헤드 모두에서 시스템 지시문을 읽는 경로만 가립니다. 질문과 이미 쓴 풀이는 계속 읽을 수 있습니다. 이 상태에서 한 헤드만 지시문을 읽게 했을 때 <strong>I 쪽으로 얼마나 돌아오는지</strong>가 그 헤드의 점수입니다.</li>
<li><strong>영향이 작은 후보부터 빼고 다시 잽니다.</strong> 남은 후보를 함께 가렸을 때 효과가 너무 약해지면 이번에 뺄 개수를 절반으로 줄입니다. 다음 단계에서는 남은 헤드의 점수를 다시 계산합니다. 이렇게 32개, 27개, 20개, 13개, 8개 묶음을 만들었습니다.</li>
</ol>
<details class="cu-fold"><summary>실제 예시로 보는 복원 점수 0.73과 전체 변화 7.50</summary>
<p>20문항에서 I와 we의 점수 차이는 전체가 읽으면 +4.28, 전체가 지시문을 못 읽으면 −3.22였습니다. 두 조건 사이의 거리는 7.50입니다. 양수이면 I, 음수이면 we 쪽에 더 높은 점수를 줬다는 뜻입니다.</p>
<p>그중 8문항에서 한 헤드씩 다시 읽게 하자 13번 층 19번 헤드가 평균 +0.73으로 가장 컸습니다. 0.73은 두 단어의 상대적인 점수가 움직인 폭입니다. 확률로 바꾸려면 다른 후보 단어들의 점수도 필요합니다.</p>
<p>헤드 점수가 낮은 순서로 한 번에 절반(후보가 100개 이하면 약 4분의 1)을 빼 보고 20문항에서 남은 묶음의 효과를 확인합니다. 처음에 0.17을 받은 헤드 중에도 최종 후보에서 빠진 경우가 있었고, 0.05를 받은 헤드도 남았습니다. 함께 작동하는 헤드를 바꿔 가며 다시 측정했기 때문입니다. 선택된 20개를 함께 가렸을 때의 값은 −1.77이었습니다. 전체 변화 중 약 81%를 재현한 셈입니다. 개수는 아래 생성 실험에서 결정했습니다.</p>
</details>
<p><strong>마지막에는 실제로 문제를 풀게 했습니다.</strong> 쉬운 문제에서는 검토가 줄어도 어려운 문제에서는 검토가 더 자주 남기를 기대했습니다. 여기서는 검토의 단서로 Wait를 썼습니다. 실제 오류 수정 여부는 이 단어만으로 알 수 없습니다.</p>
<p class="cs-eq"><strong>두 조건을 모두 통과한 가장 작은 후보를 선택합니다.</strong><br>① 쉬운 문제에서 Wait가 나온 비율이 약 33% 이하여야 합니다.<br>② 어려운 문제에서는 그 비율이 쉬운 문제보다 약 26%p 이상 높아야 합니다.</p>
<table><caption>헤드 후보별 Wait가 한 번 이상 나온 답의 비율</caption><thead><tr><th scope="col">가린 수</th><th scope="col">쉬운 문제</th><th scope="col">어려운 문제</th><th scope="col">차이</th><th scope="col">판정</th></tr></thead><tbody><tr><th scope="row">784개</th><td>22.8%</td><td>58.8%</td><td>35.9%p</td><td>기준</td></tr><tr><th scope="row">32개</th><td>24.6%</td><td>66.2%</td><td>41.7%p</td><td>통과</td></tr><tr><th scope="row">27개</th><td>29.8%</td><td>60.0%</td><td>30.2%p</td><td>통과</td></tr><tr class="cs-chosen"><th scope="row">20개</th><td>29.8%</td><td>62.5%</td><td>32.7%p</td><td>선정</td></tr><tr><th scope="row">13개</th><td>35.1%</td><td>72.5%</td><td>37.4%p</td><td>탈락</td></tr><tr><th scope="row">8개</th><td>45.6%</td><td>—</td><td>—</td><td>탈락</td></tr></tbody></table>
<p><strong>13개는 쉬운 문제에서 35.1%로 첫 기준을 넘었습니다. 20개는 29.8%였고 두 난도의 차이도 32.7%p여서 통과했습니다.</strong> 27개와 32개도 통과했으나 바꿀 곳이 더 많습니다.</p>
<details class="cu-fold"><summary>왜 33%와 26%p일까? 표를 읽을 때 유의할 점</summary>
<p>모든 헤드에서 지시문 읽기를 가린 기준 조건은 쉬운 문제 22.8%, 어려운 문제 58.8%였습니다. 쉬운 문제 비율은 여기서 10%p까지 높아져도 되고, 두 난도 간 차이는 10%p까지 작아져도 된다는 허용 폭을 미리 정했습니다. 소수점 한 자리로 표시하면 기준은 각각 약 32.8% 이하와 25.9%p 이상입니다.</p>
<p>답의 시작 상태를 같은 방식으로 조정하고 MATH 난도 1–2의 57문항, 난도 4–5의 80문항에서 최대 4,096토큰씩 한 번 생성했습니다. 8개 묶음은 쉬운 문제에서 탈락해 어려운 문제의 수치가 없습니다. 표의 차이는 원자료에서 계산한 뒤 반올림했습니다. 13개와 20개 사이의 개수는 시험하지 않았고 57문항만으로 두 후보의 우열을 확정하기는 어렵습니다.</p>
</details>
</section>
<section id="cu-head9">
<h3>헤드 9개를 고른 방법</h3>
<p><strong>I와 we가 나오지 않는 문장에서는 무엇을 비교할까요?</strong> 이번엔 784개에서 다시 시작해, 지시문을 뺐을 때의 예측과 가장 비슷해지는 헤드 조합을 찾았습니다. A2 없이 같은 모델 하나로 진행했습니다.</p>
<ol class="cs-steps">
<li><strong>한 풀이를 두 방식으로 읽힙니다.</strong> 아래의 뉴런 64개를 고친 모델이 시스템 프롬프트 없이 쓴 풀이를 사용합니다. 같은 풀이를 지시문이 있는 경우와 없는 경우에 똑같이 읽히며, 매 위치에서 다음 토큰의 확률을 비교합니다.</li>
<li><strong>지시문의 영향을 조금씩 조절합니다.</strong> 각 헤드에 임시 조절값을 둡니다. 1이면 원래대로 전달하고 0이면 지시문 앞 여섯 토큰이 만드는 방향 성분을 지웁니다. 76문항에서 모델 가중치를 고정한 채 조절값만 맞춥니다. 많이 지울수록 벌점을 주고, 벌점의 크기를 바꿔 후보 다섯 개를 만듭니다.</li>
<li><strong>따로 둔 24문항에서 확인합니다.</strong> 가장 많이 개선한 17개 묶음의 효과를 100%로 두면, 5개는 74.5%, 9개는 90.2%를 냈습니다. 개선폭의 90%를 보존하는 가장 작은 후보가 <strong>9개</strong>였습니다.</li>
</ol>
<details class="cu-fold"><summary>90.2%는 어떻게 계산했을까? 다섯 후보의 실제 수치</summary>
<p>두 확률 분포의 차이는 쿨백–라이블러 발산(KL)으로 쟀습니다. 지시문이 없을 때의 예측을 기준으로 하며, 0에 가까울수록 두 예측이 비슷합니다. 헤드를 그대로 둔 조건은 0.09676입니다.</p>
<table><caption>검증 24문항에서 다음 토큰 분포를 비교한 결과</caption><thead><tr><th scope="col">헤드 수</th><th scope="col">분포 차이(KL)</th><th scope="col">개선폭 비율</th><th scope="col">판정</th></tr></thead><tbody><tr><th scope="row">3개</th><td>0.04951</td><td>59.7%</td><td>탈락</td></tr><tr><th scope="row">5개</th><td>0.03775</td><td>74.5%</td><td>탈락</td></tr><tr class="cs-chosen"><th scope="row">9개</th><td>0.02530</td><td>90.2%</td><td>선정</td></tr><tr><th scope="row">12개</th><td>0.02078</td><td>95.9%</td><td>통과</td></tr><tr><th scope="row">17개</th><td>0.01756</td><td>100.0%</td><td>통과</td></tr></tbody></table>
<p class="cs-eq">9개가 줄인 차이 ÷ 17개가 줄인 차이<br>= (0.09676 − 0.02530) ÷ (0.09676 − 0.01756) ≈ <strong>90.2%</strong></p>
<p>기준 풀이를 최대 400토큰까지 생성했습니다. 각 벌점 설정에서 조절값을 240단계 최적화하고, 값이 0.5 미만인 헤드만 해당 방향 성분을 완전히 지운 상태로 검증했습니다. 90.2%는 예측 차이를 줄인 정도끼리 비교한 수치입니다. 정답률과 출력 길이는 별도로 측정했습니다.</p>
</details>
</section>
<figure class="cs-map" id="cu-headmap">
<figcaption>두 방법은 같은 헤드를 골랐을까?</figcaption>
<input type="radio" name="cs-head" id="cs-t" checked><label for="cs-t">20개 방식</label><input type="radio" name="cs-head" id="cs-n"><label for="cs-n">9개 방식</label><input type="radio" name="cs-head" id="cs-c"><label for="cs-c">공통 6개</label>
<div class="cs-row"><svg class="cs-grid" viewBox="0 0 360 360" role="img" aria-label="28개 층과 층별 헤드 28개의 선택 지도. 가로는 헤드 번호, 세로는 층 번호. 선택한 실제 좌표는 옆 목록에서 확인할 수 있습니다."><defs><pattern id="cs-cell" x="39" y="6" width="11" height="11" patternUnits="userSpaceOnUse"><rect width="10" height="10" rx="1.2" fill="var(--rule)"/></pattern></defs><rect x="39" y="6" width="308" height="308" fill="url(#cs-cell)"/><rect x="270" y="182" width="10" height="10" rx="1.4" class="cs-only20"><title>11층 21번 헤드</title></rect><rect x="61" y="171" width="10" height="10" rx="1.4" class="cs-only9"><title>12층 2번 헤드</title></rect><rect x="116" y="171" width="10" height="10" rx="1.4" class="cs-only20"><title>12층 7번 헤드</title></rect><rect x="193" y="171" width="10" height="10" rx="1.4" class="cs-only20"><title>12층 14번 헤드</title></rect><rect x="204" y="171" width="10" height="10" rx="1.4" class="cs-common"><title>12층 15번 헤드</title></rect><rect x="39" y="160" width="10" height="10" rx="1.4" class="cs-only20"><title>13층 0번 헤드</title></rect><rect x="50" y="160" width="10" height="10" rx="1.4" class="cs-only9"><title>13층 1번 헤드</title></rect><rect x="83" y="160" width="10" height="10" rx="1.4" class="cs-only20"><title>13층 4번 헤드</title></rect><rect x="105" y="160" width="10" height="10" rx="1.4" class="cs-only20"><title>13층 6번 헤드</title></rect><rect x="248" y="160" width="10" height="10" rx="1.4" class="cs-common"><title>13층 19번 헤드</title></rect><rect x="259" y="160" width="10" height="10" rx="1.4" class="cs-only20"><title>13층 20번 헤드</title></rect><rect x="226" y="149" width="10" height="10" rx="1.4" class="cs-only9"><title>14층 17번 헤드</title></rect><rect x="248" y="149" width="10" height="10" rx="1.4" class="cs-only20"><title>14층 19번 헤드</title></rect><rect x="270" y="149" width="10" height="10" rx="1.4" class="cs-common"><title>14층 21번 헤드</title></rect><rect x="325" y="149" width="10" height="10" rx="1.4" class="cs-only20"><title>14층 26번 헤드</title></rect><rect x="336" y="149" width="10" height="10" rx="1.4" class="cs-common"><title>14층 27번 헤드</title></rect><rect x="39" y="127" width="10" height="10" rx="1.4" class="cs-only20"><title>16층 0번 헤드</title></rect><rect x="193" y="127" width="10" height="10" rx="1.4" class="cs-only20"><title>16층 14번 헤드</title></rect><rect x="204" y="127" width="10" height="10" rx="1.4" class="cs-common"><title>16층 15번 헤드</title></rect><rect x="281" y="116" width="10" height="10" rx="1.4" class="cs-only20"><title>17층 22번 헤드</title></rect><rect x="83" y="94" width="10" height="10" rx="1.4" class="cs-only20"><title>19층 4번 헤드</title></rect><rect x="336" y="94" width="10" height="10" rx="1.4" class="cs-common"><title>19층 27번 헤드</title></rect><rect x="325" y="83" width="10" height="10" rx="1.4" class="cs-only20"><title>20층 26번 헤드</title></rect><g font-size="12" fill="var(--muted)" text-anchor="middle"><text x="44" y="329">0</text><text x="24" y="312">0</text><text x="88" y="329">4</text><text x="24" y="268">4</text><text x="132" y="329">8</text><text x="24" y="224">8</text><text x="176" y="329">12</text><text x="24" y="180">12</text><text x="220" y="329">16</text><text x="24" y="136">16</text><text x="264" y="329">20</text><text x="24" y="92">20</text><text x="308" y="329">24</text><text x="24" y="48">24</text><text x="341" y="329">27</text><text x="24" y="15">27</text><text x="193" y="351" font-size="14">헤드 번호</text><text x="8" y="165" font-size="14">층</text></g></svg><div>
<p><strong class="cs-same">두 방법에 공통인 6개</strong>는 주황색, 선택한 방식에서만 고른 헤드는 청록색입니다. 한 칸은 헤드 하나이고 번호는 0부터 셉니다.</p>
<p>28개 층을 모두 살폈습니다. 20개 방식에서 선택된 헤드는 11–20번 층에 모였고, 9개 방식에는 기존 20개 밖의 헤드가 3개 있었습니다.</p>
<div class="cs-choice cs-listt"><b>20개 방식의 위치</b><div class="cs-coords">11층 21번 / 12층 7, 14, 15번 / 13층 0, 4, 6, 19, 20번 / 14층 19, 21, 26, 27번 / 16층 0, 14, 15번 / 17층 22번 / 19층 4, 27번 / 20층 26번</div></div>
<div class="cs-choice cs-listn"><b>9개 방식의 위치</b><div class="cs-coords">12층 2, 15번 / 13층 1, 19번 / 14층 17, 21, 27번 / 16층 15번 / 19층 27번</div></div>
<div class="cs-choice cs-listc"><b>두 방법에 공통인 위치</b><div class="cs-coords">12층 15번 / 13층 19번 / 14층 21, 27번 / 16층 15번 / 19층 27번</div></div>
</div></div>
</figure>
<p><strong>찾은 뒤에는 무엇을 바꿀까요?</strong> 20개를 찾는 실험에서는 시스템 지시문 전체를 가려 봤습니다. 최종 모델에서는 두 방식 모두 선택한 헤드의 출력 가중치(<code>o_proj</code>)에서 “Please reason step by step,” 여섯 토큰이 전달하는 방향 성분만 제거합니다. 뒤의 정답 형식 지시까지 함께 지우면 답을 상자에 담는 형식이 깨졌기 때문입니다. 추론할 때는 임시 조절값도 필요 없습니다.</p>
<section id="cu-neuron">
<h3>21번 층에서 뉴런 64개를 고른 방법</h3>
<p><strong>풀이 내내 활발한 뉴런을 바꾸면 뒤의 계산에도 영향을 줄 수 있습니다.</strong> 그래서 첫 단어를 고르기 직전에 특히 강하게 반응하는 뉴런을 찾았습니다. 헤드 두 방식 모두 이 뉴런을 함께 편집합니다.</p>
<ol class="cs-steps">
<li><strong>먼저 21번 층을 정했습니다.</strong> 처음에 저장해 둔 7, 14, 21번 층 가운데 가장 깊은 층이었습니다. 이후 18번과 24번에서도 첫 단어가 바뀌는 효과를 확인했습니다. 뉴런 선정은 21번 층에서만 진행했습니다.</li>
<li><strong>뉴런 18,944개를 같은 기준으로 측정합니다.</strong> MATH 각 난도에서 4문항씩 총 20문항을 골랐습니다. 첫 단어 직전의 반응을 질문과 답 첫머리를 읽는 구간의 평균적인 반응과 비교했습니다.</li>
<li><strong>응답 시작에 반응이 집중된 순서로 정렬합니다.</strong> 예를 들어 시작할 때 똑같이 강한 뉴런 두 개 중 하나가 질문을 읽을 때도 계속 강하다면, 평소 조용했던 다른 뉴런에 더 높은 점수를 줍니다. 이 순위로 상위 16개, 64개, 256개를 비교했습니다.</li>
</ol>
<details class="cu-fold"><summary>실제 뉴런 점수 계산식과 예시</summary>
<p>각 뉴런이 MLP 출력 행렬로 보내는 수를 활성값이라고 합니다. <strong>k</strong>는 마지막 입력 위치, 즉 첫 응답 토큰 직전의 활성값을 부호까지 살려 평균 낸 값입니다. <strong>o</strong>는 시스템 문장 뒤부터 미리 쓴 “To solve this problem,”까지 각 위치의 활성값에 절댓값을 취해 평균 낸 값입니다. 이 비교 구간에는 질문과 응답 시작 자리도 포함됩니다.</p>
<p class="cs-eq"><strong>뉴런 점수 = k² ÷ (o + 0.05 × 전체 뉴런의 o 평균)</strong></p>
<p>계산 예로 두 뉴런의 k가 모두 4이고 분모에 더하는 작은 값이 0.1이라고 해 봅시다. 첫 뉴런의 o가 0.4면 16 ÷ 0.5 = 32점, 두 번째의 o가 1.9면 16 ÷ 2 = 8점입니다. 첫 뉴런이 더 높은 순위에 놓입니다.</p>
</details>
<p><strong>왜 64개였을까요?</strong> 별도 80문항에서 세 후보 모두 모든 문제에서 To를 첫 토큰 후보 1위로 꼽았습니다. 첫 토큰만 보면 우열을 가릴 수 없었습니다. 다른 위치에 미칠 영향이 작게 추정된 16개와 64개를 뽑아 실제로 답을 생성했습니다.</p>
<table><caption>뉴런 수를 바꿨을 때의 다른 위치 영향 추정치와 첫 생성 결과</caption><thead><tr><th scope="col">뉴런 수</th><th scope="col">다른 위치 영향</th><th scope="col">쉬운 문제 Wait</th><th scope="col">판정</th></tr></thead><tbody><tr><th scope="row">16개</th><td>3.9%</td><td>20/57 (35.1%)</td><td>초과</td></tr><tr class="cs-chosen"><th scope="row">64개</th><td>5.6%</td><td>13/57 (22.8%)</td><td>선정</td></tr><tr><th scope="row">256개</th><td>10.8%</td><td>미실시</td><td>보류</td></tr></tbody></table>
<p>헤드 20개를 똑같이 편집한 초기 실험에서 쉬운 문제에서 Wait가 나온 비율은 <strong>16개가 35.1%, 64개가 22.8%</strong>였습니다. 첫 시험에서 33% 기준을 통과한 64개를 채택했습니다. 한 번 더 생성해 합치면 16개는 29%, 64개는 25%로 둘 다 기준을 통과했습니다. 64개가 최적이라고 단정하기는 어렵습니다.</p>
<details class="cu-fold"><summary>표의 영향 추정치와 64개 뉴런의 실제 번호</summary>
<p>다른 위치 영향은 선택한 뉴런들의 평소 활성 크기로 계산한 추정치입니다. 각 뉴런의 o와 |k|를 곱해 더한 후 k²의 합으로 나눴습니다. 이 수치로 정확도 하락폭을 알 수는 없습니다.</p>
<p>초기 생성 비교에서는 헤드 20개에 시스템 문장 전체의 방향을 지우는 동일한 편집을 적용했습니다. 앞 여섯 토큰만 편집한 최종 모델과는 조건이 다릅니다. 256개는 이 생성 비교에 포함하지 않았습니다.</p>
<p><strong>21번 층에서 선택한 64개</strong>를 뉴런 번호순으로 표시했습니다.</p>
<div class="cs-coords">971, 1430, 1694, 1733, 1936, 2099, 2186, 2533, 2552, 2566, 2659, 2819, 4324, 4445, 4508, 4609, 5122, 5211, 5356, 5397, 5532, 6079, 6104, 6311, 6624, 6858, 7464, 7799, 7817, 8240, 8322, 8351, 8510, 8652, 9415, 9691, 9760, 10470, 10521, 11208, 12296, 12663, 12741, 13094, 13428, 13533, 13695, 14094, 14497, 14816, 15252, 15253, 15381, 15819, 16174, 16396, 16618, 16649, 17009, 17389, 17595, 17646, 18296, 18933</div>
</details>
<p><strong>선택한 뉴런을 어느 쪽으로 바꿀까요?</strong> 첫 토큰을 고르기 직전 모델 안의 숫자 묶음을 내부 상태라고 부릅니다. Okay를 선호하는 상태와 To를 선호하는 상태를 평균 내어 두 평균을 잇는 방향을 구합니다. 선택한 뉴런들이 응답 시작 때와 비슷하게 반응할수록 To 쪽으로 상태를 옮기도록 MLP 출력 가중치(<code>down_proj</code>)의 64개 열을 수정합니다.</p>
<details class="cu-fold"><summary>방향과 이동 거리는 어떻게 계산했을까?</summary>
<p>400문항을 시스템 프롬프트가 있는 경우와 없는 경우로 읽혀 800개 상태를 얻었습니다. 첫 토큰의 Okay와 To 로짓 차이로 정렬한 뒤 양 끝 266개씩을 골라 21번 층이 출력한 숫자 3,584개를 같은 자리끼리 평균 냈습니다. 이 평균에는 문제 내용의 차이도 일부 남을 수 있습니다.</p>
<p>숫자 세 개로 줄인 예에서 Okay 쪽 평균이 (5, 2, 1), To 쪽 평균이 (2, 2, 1)이면 To 쪽으로 가는 방향은 (−3, 0, 0)입니다. 이 방향으로 길이 2만큼 옮기면 (4, 3, 2)는 (2, 3, 2)가 됩니다.</p>
<p>실험에서는 Okay 쪽을 양수로 잡은 축에서 두 집단의 평균이 +82.4와 −12.4였습니다. To 쪽 평균으로 옮겨도 Okay 계열 단어가 자주 남아, 두 평균 사이의 거리만큼 한 번 더 이동한 −107.2를 목표로 정했습니다. 뉴런을 고른 20문항의 원래 평균은 +81.5여서 목표 이동량은 약 −188.7이었습니다.</p>
<p>25문항에서 한 번에 한 층의 상태만 직접 옮기자 Okay, Alright, Ok로 시작할 확률의 합은 원래 99.98%에서 14번 층 98.61%, 18번 2.65%, 21번 0.0010%, 24번 0.0024%로 달라졌습니다. 이 실험은 각 층에서 시작 표현이 바뀔 수 있는지를 확인했습니다.</p>
</details>
<p class="cs-tip">두 편집은 모든 위치에서 같은 가중치를 사용합니다. 뒤의 풀이에 비슷한 정보가 다시 등장하면 그때도 영향을 받을 수 있습니다.</p>
</section>
</div>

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

편집 위치를 고를 때 쓰지 않은 MATH 3,000문항을 모델별로 네 번씩 풀었습니다. 12월 22일에 LIMO 학습 질문과 다시 대조하니 공백 제거 등 정규화 기준에서 고유 질문 13개가 일치했습니다. 아래 수치는 중복 제거 전의 평가입니다. [과거 평가의 중복 범위](../research/qfft-adaptive-reasoning.html#math-overlap) 아래 두 CueUnbind 모델은 같은 MLP 뉴런 64개를 고쳤고 헤드를 고른 방법이 다릅니다.

| 모델 | 평균 출력 토큰 | 정답률 |
|---|---:|---:|
| 표준 SFT | 6,209 | 80.6% |
| CueUnbind 헤드 9개 | 3,931 | 81.1% |
| CueUnbind 헤드 20개 | 3,523 | 80.8% |
| QFFT | 4,351 | 81.9% |

**표준 SFT보다 평균 출력은 36.7%와 43.3% 줄었습니다.** 정답률 차이의 95% 신뢰구간은 각각 [−0.3, +1.3]%p와 [−0.6, +1.0]%p로, 정확도도 올랐다고 단정하기 어렵습니다. 두 편집 모델 모두 QFFT보다 짧게 풀었지만 정답률은 각각 0.8%p, 1.2%p 낮았습니다.

**어떤 검산을 남겨야 할까요?** 입력 지시문과 첫 단어만 바꿔도 짧아지는 경우가 있었습니다. 가중치 편집의 장점은 기존 입력을 유지할 수 있다는 점입니다. 각 문제에 꼭 필요한 길이까지 찾았는지는 아직 모릅니다. 다음에는 같은 풀이에서 검산 직전에 멈춘 답과 끝까지 이어 쓴 답을 비교해, 추가 계산이 오답을 바로잡은 경우와 같은 답을 반복한 경우를 구분하려 합니다.

<p class="cu-note"><a href="../research/qfft-adaptive-reasoning.html">QFFT 연구 배경</a>　<a href="2026-12-07-a-method-walkthrough.html">그림으로 보는 방법론</a>　<a href="https://github.com/RomEscape/RomEscape.github.io/blob/46af9e336891750d4f99cee384e2fcc3782bc853/content/experiments/2026-11-25-b-where-adaptivity-comes-from.md">전체 실험 기록 64건</a></p>
