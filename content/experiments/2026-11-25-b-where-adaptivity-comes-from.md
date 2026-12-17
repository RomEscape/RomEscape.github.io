---
title: "CueUnbind는 긴 풀이를 어떻게 줄일까?"
date: 2026-11-25
project: QFFT
status: 진행 중
idea: 후보
idea_rank: 1
method_name: CueUnbind
method_examples:
  - title: 첫 단어를 고정해도 길이가 달라질까?
    kind: 실제 실험 예시
    problem: 'MATH 500문항에서 표준 SFT의 첫 단어를 To로 고정했습니다.'
    comparison: '시스템 지시문을 빼자 평균 출력이 3,861토큰에서 2,793토큰으로 줄었습니다.'
    assessment: '첫 단어를 고정해도 지시문이 이후 풀이에 영향을 줬습니다.'
summary: 'CueUnbind는 수학 모델을 다시 미세조정하지 않고 두 곳의 가중치를 편집합니다. MATH 3,000문항에서 헤드 9개와 뉴런 64개를 함께 편집하자 평균 출력이 36.7% 줄었습니다.'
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
</style>
<h2 id="cu-how">어디를 어떻게 고칠까?</h2>
<figure><div class="cu-wide"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 526" width="880" height="526" role="img" aria-label="CueUnbind 구조도. 학습을 마친 표준 SFT에서 지시문을 전달하는 헤드와 답 시작에 민감한 뉴런의 출력 가중치를 편집합니다. 편집 후에는 원래 입력으로 답을 생성합니다." font-family="Pretendard, Noto Sans CJK KR, Apple SD Gothic Neo, Malgun Gothic, sans-serif"><rect x="0.5" y="0.5" width="879" height="525" rx="16" fill="#f6f9fc" stroke="#d6e1eb"/><text x="24" y="36" font-size="22" text-anchor="start" fill="#182e4b" font-weight="750">CueUnbind</text><text x="856" y="34" font-size="15" text-anchor="end" fill="#465d73" font-weight="600">가중치 편집 과정</text><rect x="180" y="54" width="520" height="55" rx="9" fill="#182e4b" stroke="none"/><text x="440.0" y="88" font-size="19" text-anchor="middle" fill="#ffffff" font-weight="700">Qwen2.5-7B-Instruct로 학습한 LIMO SFT</text><path d="M440 109 V124 H227 V140 M440 124 H653 V140" fill="none" stroke="#798da4" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/><path d="M222 139h10l-5 7z" fill="#465d73"/><path d="M648 139h10l-5 7z" fill="#465d73"/><rect x="22" y="149" width="410" height="250" rx="11" fill="#ffffff" stroke="#d1dfe7"/><text x="39" y="178" font-size="17" text-anchor="start" fill="#08685f" font-weight="730">지시문을 전달하는 헤드</text><text x="39" y="201" font-size="14" text-anchor="start" fill="#465d73" font-weight="500">어텐션 헤드 20개 또는 9개</text><rect x="35" y="216" width="384" height="87" rx="7" fill="#e0f3ed" stroke="none"/><text x="47" y="241" font-size="15" text-anchor="start" fill="#08685f" font-weight="700" font-family="ui-monospace, Consolas, monospace">Please reason step by step,</text><path d="M49 249 h230" fill="none" stroke="#08685f" stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round"/><path d="M58 249v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="50" y="260" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M99 249v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="91" y="260" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M140 249v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="132" y="260" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M181 249v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="173" y="260" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M222 249v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="214" y="260" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M263 249v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="255" y="260" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><text x="45" y="295" font-size="13" text-anchor="start" fill="#08685f" font-weight="600">앞 절 6토큰이 보내는 정보</text><text x="39" y="329" font-size="16" text-anchor="start" fill="#08685f" font-weight="750" font-family="ui-monospace, Consolas, monospace">o_proj</text><text x="39" y="356" font-size="15" text-anchor="start" fill="#182e4b" font-weight="550">선택한 헤드의 출력에서 앞 절이</text><text x="39" y="379" font-size="15" text-anchor="start" fill="#182e4b" font-weight="550">전하는 방향 성분을 제거합니다.</text><rect x="448" y="149" width="410" height="250" rx="11" fill="#ffffff" stroke="#d1dfe7"/><text x="465" y="178" font-size="17" text-anchor="start" fill="#6347a2" font-weight="730">응답 시작에 민감한 뉴런</text><text x="465" y="201" font-size="14" text-anchor="start" fill="#465d73" font-weight="500">21번 층 MLP의 뉴런 64개</text><rect x="461" y="216" width="384" height="87" rx="7" fill="#f1ecfb" stroke="none"/><text x="653.0" y="240" font-size="14" text-anchor="middle" fill="#6347a2" font-weight="620">첫 토큰을 고르기 직전의 상태</text><path d="M501 263H805" fill="none" stroke="#b7a7d7" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/><path d="M800 263H510m9 -6l-9 6 9 6" fill="none" stroke="#6347a2" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/><circle cx="805" cy="263" r="5" fill="#6347a2"/><circle cx="501" cy="263" r="4" fill="#6347a2"/><text x="501" y="290" font-size="14" text-anchor="middle" fill="#6347a2" font-weight="700">To 쪽</text><text x="799" y="290" font-size="14" text-anchor="middle" fill="#6347a2" font-weight="700">Okay 쪽</text><text x="465" y="329" font-size="16" text-anchor="start" fill="#6347a2" font-weight="750" font-family="ui-monospace, Consolas, monospace">down_proj</text><text x="465" y="356" font-size="15" text-anchor="start" fill="#182e4b" font-weight="550">특정 뉴런이 켜질 때 시작 상태를</text><text x="465" y="379" font-size="15" text-anchor="start" fill="#182e4b" font-weight="550">To 쪽으로 옮기는 성분을 더합니다.</text><path d="M227 399V416H653V399 M440 416v16" fill="none" stroke="#798da4" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/><path d="M435.0 431h10l-5 7z" fill="#465d73"/><rect x="104" y="441" width="672" height="65" rx="9" fill="#182e4b" stroke="none"/><text x="440.0" y="467" font-size="18" text-anchor="middle" fill="#ffffff" font-weight="700">편집한 모델 하나로 추론</text><text x="440.0" y="491" font-size="15" text-anchor="middle" fill="#dee9fa" font-weight="500">기존 시스템 프롬프트와 질문을 넣고 모델이 첫 단어부터 직접 생성합니다.</text></svg></div><div class="cu-narrow"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 364 802" width="364" height="802" role="img" aria-label="CueUnbind 구조도. 학습을 마친 표준 SFT에서 지시문을 전달하는 헤드와 답 시작에 민감한 뉴런의 출력 가중치를 편집합니다. 편집 후에는 원래 입력으로 답을 생성합니다." font-family="Pretendard, Noto Sans CJK KR, Apple SD Gothic Neo, Malgun Gothic, sans-serif"><rect x="0.5" y="0.5" width="363" height="801" rx="16" fill="#f6f9fc" stroke="#d6e1eb"/><text x="18" y="30" font-size="17" text-anchor="start" fill="#182e4b" font-weight="750">CueUnbind</text><text x="18" y="54" font-size="15" text-anchor="start" fill="#465d73" font-weight="550">기존 모델의 가중치 두 곳을 편집</text><rect x="15" y="71" width="334" height="49" rx="8" fill="#182e4b" stroke="none"/><text x="182.0" y="102" font-size="15" text-anchor="middle" fill="#ffffff" font-weight="700">Qwen2.5-7B-Instruct   /   LIMO SFT</text><path d="M182 120v14" fill="none" stroke="#465d73" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/><path d="M177.0 133h10l-5 7z" fill="#465d73"/><rect x="15" y="143" width="334" height="250" rx="11" fill="#ffffff" stroke="#d1dfe7"/><text x="32" y="172" font-size="17" text-anchor="start" fill="#08685f" font-weight="730">지시문을 전달하는 헤드</text><text x="32" y="195" font-size="14" text-anchor="start" fill="#465d73" font-weight="500">어텐션 헤드 20개 또는 9개</text><rect x="28" y="210" width="308" height="87" rx="7" fill="#e0f3ed" stroke="none"/><text x="40" y="235" font-size="15" text-anchor="start" fill="#08685f" font-weight="700" font-family="ui-monospace, Consolas, monospace">Please reason step by step,</text><path d="M42 243 h230" fill="none" stroke="#08685f" stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round"/><path d="M51 243v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="43" y="254" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M92 243v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="84" y="254" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M133 243v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="125" y="254" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M174 243v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="166" y="254" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M215 243v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="207" y="254" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><path d="M256 243v11" fill="none" stroke="#08685f" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><rect x="248" y="254" width="16" height="16" rx="4" fill="#08685f" stroke="none"/><text x="38" y="289" font-size="13" text-anchor="start" fill="#08685f" font-weight="600">앞 절 6토큰이 보내는 정보</text><text x="32" y="323" font-size="16" text-anchor="start" fill="#08685f" font-weight="750" font-family="ui-monospace, Consolas, monospace">o_proj</text><text x="32" y="350" font-size="15" text-anchor="start" fill="#182e4b" font-weight="550">선택한 헤드의 출력에서 앞 절이</text><text x="32" y="373" font-size="15" text-anchor="start" fill="#182e4b" font-weight="550">전하는 방향 성분을 제거합니다.</text><rect x="15" y="407" width="334" height="250" rx="11" fill="#ffffff" stroke="#d1dfe7"/><text x="32" y="436" font-size="17" text-anchor="start" fill="#6347a2" font-weight="730">응답 시작에 민감한 뉴런</text><text x="32" y="459" font-size="14" text-anchor="start" fill="#465d73" font-weight="500">21번 층 MLP의 뉴런 64개</text><rect x="28" y="474" width="308" height="87" rx="7" fill="#f1ecfb" stroke="none"/><text x="182.0" y="498" font-size="14" text-anchor="middle" fill="#6347a2" font-weight="620">첫 토큰을 고르기 직전의 상태</text><path d="M68 521H296" fill="none" stroke="#b7a7d7" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/><path d="M291 521H77m9 -6l-9 6 9 6" fill="none" stroke="#6347a2" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/><circle cx="296" cy="521" r="5" fill="#6347a2"/><circle cx="68" cy="521" r="4" fill="#6347a2"/><text x="68" y="548" font-size="14" text-anchor="middle" fill="#6347a2" font-weight="700">To 쪽</text><text x="290" y="548" font-size="14" text-anchor="middle" fill="#6347a2" font-weight="700">Okay 쪽</text><text x="32" y="587" font-size="16" text-anchor="start" fill="#6347a2" font-weight="750" font-family="ui-monospace, Consolas, monospace">down_proj</text><text x="32" y="614" font-size="15" text-anchor="start" fill="#182e4b" font-weight="550">특정 뉴런이 켜질 때 시작 상태를</text><text x="32" y="637" font-size="15" text-anchor="start" fill="#182e4b" font-weight="550">To 쪽으로 옮기는 성분을 더합니다.</text><path d="M182 657v19" fill="none" stroke="#465d73" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/><path d="M177 675h10l-5 7z" fill="#465d73"/><rect x="15" y="687" width="334" height="98" rx="9" fill="#182e4b" stroke="none"/><text x="182.0" y="714" font-size="17" text-anchor="middle" fill="#ffffff" font-weight="700">편집한 모델 하나로 추론</text><text x="182.0" y="742" font-size="14" text-anchor="middle" fill="#dee9fa" font-weight="500">기존 시스템 프롬프트와 질문을 넣고</text><text x="182.0" y="764" font-size="14" text-anchor="middle" fill="#dee9fa" font-weight="500">모델이 첫 단어부터 직접 생성합니다.</text></svg></div></figure>
<div class="cu-brief" id="cu-pick">
<p><strong>어텐션 헤드</strong>는 지시문의 정보를 풀이에 전달합니다. 선택한 헤드의 출력에서 “Please reason step by step,”에 해당하는 방향 성분을 제거합니다.</p>
<ul>
<li><strong>9개 버전</strong>은 지시문을 뺐을 때의 다음 단어 확률을 기준으로 삼았습니다. 이 기준과의 차이를 가장 많이 줄인 후보와 비교해, 그 효과의 90% 이상을 낸 최소 묶음이 9개였습니다.</li>
<li><strong>20개 버전</strong>은 쉬운 57문항에서 Wait가 나온 비율을 비교해 골랐습니다. 784개 헤드 모두에서 지시문을 가렸을 때 23%였고, 13개는 35%, 20개는 30%였습니다. 허용 차이 10%p를 만족한 최소 후보가 20개였습니다.</li>
</ul>
<p><strong>MLP 뉴런 64개</strong>는 두 버전에 공통으로 사용합니다. 21번 층에서 답을 시작할 때 특히 강하게 켜지는 뉴런을 골랐습니다. Okay를 선호할 때와 To를 선호할 때의 평균 상태 차이를 이용해, 이 뉴런들이 켜지면 시작 상태가 To 쪽으로 이동하도록 바꿨습니다.</p>
</div>
</div>

<div class="cu-jump" id="cu-compare"></div>

## 두 곳을 함께 고치면 무엇이 달라질까?

두 곳을 함께 편집하자 쉬운 문제를 짧게 푼 비율이 13%에서 77%로 올랐습니다. 아래에서 편집 조합을 바꿔 보세요.

<div class="cu-lab" role="group" aria-label="두 편집의 실제 실험 결과 비교">
<input id="cu-m" type="checkbox" checked><label for="cu-m">MLP 뉴런 64개</label><input id="cu-h" type="checkbox" checked><label for="cu-h">어텐션 헤드 9개</label>
<section class="cu-obs cu-both"><h3>두 지점을 함께 편집</h3><div class="cu-nums"><span>평균 토큰<strong>2,529</strong></span><span>정답률<strong>88.8%</strong></span><span>RAK<strong>35.6</strong></span></div><div class="cu-measure">쉬운 문제에서 짧게<span><i style="width:77%"></i></span><b>77%</b></div><div class="cu-measure">어려운 문제에서 짧게<span><i style="width:30%"></i></span><b>30%</b></div></section>
<section class="cu-obs cu-monly"><h3>MLP만 편집</h3><div class="cu-nums"><span>평균 토큰<strong>3,376</strong></span><span>정답률<strong>87.8%</strong></span><span>RAK<strong>17.0</strong></span></div><div class="cu-measure">쉬운 문제에서 짧게<span><i style="width:44%"></i></span><b>44%</b></div><div class="cu-measure">어려운 문제에서 짧게<span><i style="width:8%"></i></span><b>8%</b></div></section>
<section class="cu-obs cu-honly"><h3>헤드만 편집</h3><div class="cu-nums"><span>평균 토큰<strong>4,552</strong></span><span>정답률<strong>87.2%</strong></span><span>RAK<strong>4.4</strong></span></div><div class="cu-measure">쉬운 문제에서 짧게<span><i style="width:14%"></i></span><b>14%</b></div><div class="cu-measure">어려운 문제에서 짧게<span><i style="width:2%"></i></span><b>2%</b></div></section>
<section class="cu-obs cu-base"><h3>편집 전 표준 SFT</h3><div class="cu-nums"><span>평균 토큰<strong>4,510</strong></span><span>정답률<strong>86.8%</strong></span><span>RAK<strong>3.9</strong></span></div><div class="cu-measure">쉬운 문제에서 짧게<span><i style="width:13%"></i></span><b>13%</b></div><div class="cu-measure">어려운 문제에서 짧게<span><i style="width:2%"></i></span><b>2%</b></div></section>
</div>

<p class="cu-note">MATH 500문항을 조건별로 한 번씩 풀었습니다. 쉬운 문제는 학습 전 모델이 맞힌 416문항, 어려운 문제는 틀린 84문항입니다. RAK는 쉬운 문제와 짧게 푼 문제가 우연을 넘어 얼마나 일치하는지 나타냅니다.</p>

<div class="cu-jump" id="cu-proof"></div>

## 별도 3,000문항에서도 효과가 있었을까?

편집 위치를 고를 때 쓰지 않은 MATH 문제를 모델별로 네 번씩 풀었습니다.

| 모델 | 평균 출력 토큰 | 정답률 |
|---|---:|---:|
| 표준 SFT | 6,209 | 80.6% |
| CueUnbind 헤드 9개 | 3,931 | 81.1% |
| CueUnbind 헤드 20개 | 3,523 | 80.8% |
| QFFT | 4,351 | 81.9% |

**두 버전 모두 QFFT보다 짧게 풀었지만 정답률은 각각 0.8%p, 1.2%p 낮았습니다.** 표준 SFT와의 정답률 차이는 두 버전 모두 95% 신뢰구간에 0이 포함돼 향상됐다고 단정하기 어렵습니다.
