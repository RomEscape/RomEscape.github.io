---
title: 교차항을 빼면 왜 학습 조건에 따라 효과가 달라질까?
method_name: MLP 교차항 분리
date: 2026-12-22
project: QFFT
status: 진행 중
idea: 후보
idea_rank: 2
published: true
rank_reason: 개발과 첫 후속 평가 모두에서 교차항을 빼자 QF-free는 정답이 늘고 SF-free는 줄었다. 새 내부 연산 가설 중 가장 먼저 검증할 차이다.
summary: 풀이 도중 모델은 숫자 두 묶음을 만들고 같은 칸끼리 곱한다. 그 두 묶음이 함께 바뀌어서 생긴 부분만 빼면, 더 짧게 풀면서도 필요한 계산을 마칠 수 있을까? 같은 모델이 같은 문제에 답한 과정을 비교했다.
method_examples:
  - title: 안내소 P는 지도를 몇 장 받았을까?
    kind: 실제 실험 예시
    problem: 자체 생성한 영어 문항의 번역이다. T는 19장씩 든 상자 26개를 받았다. Y는 T보다 35장 더, P는 Y보다 28장 덜 받았다. W는 P보다 50장 덜 받았다. 구할 값은 P의 지도 수다.
    comparison: 정답은 26 × 19 + 35 − 28 = 501장이다. 같은 모델에 QF-free 가중치를 적용하고, 두 변화량의 곱을 포함할 때와 뺄 때를 비교했다.
    assessment: 포함하면 7,236토큰을 써서 491장으로 틀렸다. 빼면 2,137토큰으로 501장을 맞혔다. 첫 후속 24문항에서 선택한 사례이며 질문은 한국어로 옮겼다.
---

<div class="qp-note"><strong>QFFT · 모델 내부 실험</strong><a href="../research/qfft-adaptive-reasoning.html#priorities">연구 가능성 순위로 돌아가기</a></div>

<nav class="qp-nav" aria-label="실험 설명 목차"><a href="#dataset">문항 출처와 중복</a><a href="#branches">Gate와 Up</a><a href="#weights">추출 위치</a><a href="#try">직접 계산</a><a href="#map-case">지도 문제</a><a href="#reverse">반대 사례</a><a href="#evidence">전체 결과</a></nav>

<h2 id="dataset">어떤 문항으로 실험하나?</h2>

**연구팀이 규칙으로 만든 영어 문제**를 사용한다. 같은 상황에서 목표만 바꾸면 문장이 길어져서 풀이도 길어진 것인지, 실제로 더 계산할 정보가 생긴 것인지 구별하기 쉽다. 벤치마크 질문은 이 실험에서 중복을 검사하는 데만 썼다.

| 용도 | 상황 × 질문 | 사용한 유형 |
|---|---:|---|
| 위치 탐색과 보정 | 96 × 3 = 288 | 셔틀 환승, 회전 다이얼, 스튜디오 요금 각 96문항 |
| 개발 점검 | 8 × 3 = 24 | 직사각형 밭의 넓이와 변 길이 |
| 후속 평가 계획 | 56 × 3 = 168 | 안내소 지도, 병 채우기, 수조 물 혼합, 창고 운송 각 42문항 |

세 묶음 사이에는 같은 상황과 같은 문제 유형이 없다. 288문항은 위치 탐색과 문항 차이 보호에 쓰는 보정 자료다. 교차항은 매번 현재 풀이의 내부 값에서 계산한다. 첫 후속 24문항은 평가 계획 168문항에 포함되며 네 유형에서 6개씩 뽑았다.

<figure class="qd-fig" id="item-design">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-22-pathways/dataset.svg" target="_blank" rel="noopener" aria-label="같은 지문에서 T, Y, P만 바꾼 지도 문제 세 개와 후속 168문항의 사용 이력. 고정 문맥 검사 중복 72개, 다른 생성 기록 중복 24개, 두 기록에 없던 72개. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-22-pathways/dataset.svg" width="760" height="483" alt="같은 지문에서 T, Y, P만 바꾼 지도 문제 세 개와 후속 168문항의 사용 이력. 고정 문맥 검사 중복 72개, 다른 생성 기록 중복 24개, 두 기록에 없던 72개."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-22-pathways/dataset.svg" width="760" height="483" alt=""></span></a>
<figcaption><strong>문항 구성과 재사용 범위.</strong> 왼쪽은 첫 후속 평가의 영어 문항을 한국어로 줄여 쓴 예다. 오른쪽은 외부 벤치마크와의 중복 검사와 별도로, 우리 연구의 이전 응답 파일에서 같은 질문을 찾은 결과다. <a href="../uploads/qfft/figures/2026-12-22-pathways/dataset.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

**벤치마크·학습 자료와의 대조.** GSM8K, MATH, AIME, AMC, Minerva, GPQA, Omni-MATH, ProcessBench, LIMO, 공개 s1K-1.1 등을 모은 고유 질문 27,811개와 비교했다. 이번 480문항에서 정규화한 질문 전체, 숫자를 가린 질문 전체, 연속 8개 단어·숫자 일치는 각각 0건이었다. 표현이 다른 동형 문제나 사전학습 자료 중복까지 배제할 수는 없다.

**이전 실험과의 대조.** 첫 후속 24문항에는 고정 문맥 검사에서 이미 사용한 문제만 들어 있다. 후속 168문항 중 이전 두 실험의 저장 응답에 없던 **72문항**은 따로 집계한다. 이들도 기존 네 유형의 생성 규칙을 공유한다.

[생성 시드와 문항 선택 기준](../research/qfft-reasoning-pathways.html#dataset) · [대조 자료별 건수와 유사도 검사](../research/qfft-reasoning-pathways.html#dedup) · [기존 MATH 평가의 중복 이력](../research/qfft-adaptive-reasoning.html#math-overlap)

<h2 id="branches">1. Gate와 Up은 무엇을 할까?</h2>

모델이 지도 문제를 풀면서 다음 토큰을 쓰려 한다고 하자. 토큰은 모델이 한 번에 고르는 글자나 단어 조각이다. 먼저 **어텐션**이 질문과 지금까지 쓴 풀이에서 정보를 읽어 온다. 이어서 **MLP**가 그때의 정보를 숫자로 받아 새 값을 계산한다. 그림의 6번 층은 0부터 세었을 때 일곱 번째 층이다.

<figure class="qd-fig" id="token-map">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-22-pathways/channels.svg" target="_blank" rel="noopener" aria-label="표준 SFT가 현재 토큰을 읽은 상태를 두 갈래에 넣는다. Gate의 계수 2, 0, 0.5를 Up의 값 3, 4, −8에 차례로 곱해 6, 0, −4를 얻는다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-22-pathways/channels.svg" width="760" height="460" alt="표준 SFT가 현재 토큰을 읽은 상태를 두 갈래에 넣는다. Gate의 계수 2, 0, 0.5를 Up의 값 3, 4, −8에 차례로 곱해 6, 0, −4를 얻는다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-22-pathways/channels.svg" width="760" height="460" alt=""></span></a>
<figcaption><strong>그림 1. 한 토큰에서 일어나는 일.</strong> 왼쪽은 모델 내부 위치, 오른쪽은 설명용 숫자다. 실제 모델에서는 같은 위치의 값 18,944쌍을 곱한다. <a href="../uploads/qfft/figures/2026-12-22-pathways/channels.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

- **Up은 곱해질 값을 만든다.** 입력 하나에 여러 가중치를 곱하고 더해서 3,584개 숫자를 18,944개로 펼친다. 예시의 첫 칸은 3이다. Up이라는 이름은 숫자의 **개수**가 늘어난다는 뜻이다.
- **Gate는 각 값에 곱할 계수를 만든다.** 같은 입력을 별도 가중치로 계산한 뒤 SiLU라는 함수를 통과시킨다. 첫 칸은 2이므로 3이 6이 된다. 둘째 칸은 0이어서 4가 사라진다. 계수는 음수이거나 1보다 클 수도 있다.
- **Down은 곱한 결과를 다시 섞는다.** 18,944개 곱을 가중치로 합쳐 3,584개 숫자로 되돌린다. 모델은 이 출력을 앞서 계산한 상태에 더하고 다음 층으로 보낸다.

여기서 Gate는 각 칸의 크기와 부호를 조절한다. 어떤 칸이 검산을 담당하는지, 또는 몇 토큰을 쓸지 직접 정하는지는 이 연산만으로 알 수 없다.

<h2 id="weights">2. 어디서 무엇을 가져와 어디에 넣을까?</h2>

**답을 쓰는 모델은 항상 같은 표준 미세조정 모델(LIMO-SFT)이다.** 비교에 쓰는 두 모델은 학습할 때 본 입력이 다르다. QF-free는 질문을, SF-free는 시스템 지시를 뺐다. 둘 다 첫 응답 토큰은 뒤의 풀이를 위한 문맥으로 남기고 그 토큰 자체를 맞히는 손실만 제외했다. 이 실험의 추론 입력에는 시스템 지시와 질문이 모두 들어간다.

<figure class="qd-fig" id="edit-map">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-22-pathways/exchange.svg" target="_blank" rel="noopener" aria-label="SFT의 입력 하나에 두 모델의 Gate, Up 행렬을 각각 적용한다. 변화량의 곱만 포함하거나 제외한 값을 SFT의 Down으로 변환해 6번 층 MLP 출력에 더한다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-22-pathways/exchange.svg" width="760" height="466" alt="SFT의 입력 하나에 두 모델의 Gate, Up 행렬을 각각 적용한다. 변화량의 곱만 포함하거나 제외한 값을 SFT의 Down으로 변환해 6번 층 MLP 출력에 더한다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-22-pathways/exchange.svg" width="760" height="466" alt=""></span></a>
<figcaption><strong>그림 2. 가져오는 값과 바꾸는 자리.</strong> 아래첨자 0은 표준 SFT, 1은 가중치를 제공한 모델을 가리킨다. Δ는 두 값의 차이이고 ×는 같은 칸끼리 곱한다는 뜻이다. <a href="../uploads/qfft/figures/2026-12-22-pathways/exchange.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

1. **실행 전에 가져올 것**은 QF-free 또는 SF-free 한 모델의 6번 층 Gate와 Up 가중치 행렬 두 개다. 한 번에 한 모델씩 시험한다.
2. **매 토큰에서 읽을 것**은 표준 SFT가 지금까지 쓴 풀이를 반영한 6번 층 MLP 입력 x다. 그 x에 SFT의 두 행렬과 제공 모델의 두 행렬을 각각 적용해 Gate와 Up이 얼마나 달라졌는지 구한다.
3. **바꿀 것**은 그 순간 SFT의 6번 층 MLP가 내보내는 값이다. 변화량을 SFT의 원래 Down 행렬로 변환해 출력에 더한다. 그 뒤에는 SFT가 다시 다음 토큰을 고른다.

기존 CueUnbind는 21번 층의 뉴런 64개와 어텐션 헤드의 가중치를 편집했다. 이번에는 6번 층의 18,944개 좌표 전부에서 두 분기의 결합 효과를 계산한다. 개입은 생성 중에만 적용하며 모델 파일은 그대로 둔다.

<details class="qp-details"><summary>6번 층을 고른 근거와 코드에서 확인할 위치</summary><p>28개 층 사이의 경계 27곳에서 다음 층의 Query·Key·Value를 비교했다. 81개 조합 중 6번 층 MLP와 7번 층 Value의 연결이 후보 선별과 재검사를 통과했다. 인접 층에서도 비슷한 신호가 있어 비교용으로 4번 층을 따로 시험하도록 설계했다. <a href="../research/qfft-reasoning-pathways.html#paths">후보 선별 방법</a></p><p>가중치 이름은 <code>gate_proj.weight</code>와 <code>up_proj.weight</code>다. 각 행렬은 18,944행 × 3,584열이다. <code>down_proj.weight</code>는 SFT의 3,584행 × 18,944열 행렬을 고정한다. 이 글에서는 MLP 전체에 개입한다. <a href="2026-12-22-b-value-transmission.html">7번 층 Value만 바꾸는 실험</a>은 별도 조건이다.</p></details>

<h2 id="try">3. 교차항만 뺀다는 뜻을 계산해 보자</h2>

**설명용 예시**로 한 칸만 살펴보자. Gate가 2에서 3으로, Up이 3에서 5로 변했다. 처음 값은 2 × 3 = 6이다. 아래에서 ‘Gate만’과 ‘Up만’을 눌러 본 뒤 ‘교차항 제외’와 ‘교차항 포함’을 비교할 수 있다.

<fieldset class="qp-calc"><legend>계산 예제 · 성분 하나만 남긴 가상 입력</legend><p>Gate는 2에서 3으로, Up은 3에서 5로 바꾼다. 아래 다섯 조건을 선택해 보자.</p>
<input type="radio" id="qp-base" name="qp-op"><label for="qp-base">기준</label>
<input type="radio" id="qp-gate" name="qp-op"><label for="qp-gate">Gate만</label>
<input type="radio" id="qp-up" name="qp-op"><label for="qp-up">Up만</label>
<input type="radio" id="qp-add" name="qp-op"><label for="qp-add">교차항 제외</label>
<input type="radio" id="qp-both" name="qp-op" checked><label for="qp-both">교차항 포함</label>
<div class="qd-area" aria-hidden="true"><span></span><span>Up 3</span><span>변화 +2</span><span>Gate<br>2</span><div class="qd-fixed">기준<b>6</b></div><div class="qd-up">Up 효과<b>4</b></div><span>변화<br>+1</span><div class="qd-gate">Gate 효과<b>3</b></div><div class="qd-cross">교차항<b>2</b></div></div>
<small class="qd-legend">가로는 Up, 세로는 Gate다. 선택한 조건에 포함된 영역의 넓이를 더한다.</small>
<div class="qp-output" aria-live="polite"><div class="qp-base"><b>2 × 3 = 6</b><span>원래 연산의 출력은 6이다.</span></div><div class="qp-gate"><b>3 × 3 = 9</b><span>Gate만 바꾸면 기준보다 3 커진다.</span></div><div class="qp-up"><b>2 × 5 = 10</b><span>Up만 바꾸면 기준보다 4 커진다.</span></div><div class="qp-add"><b>6 + 3 + 4 = 13</b><span>기준에 각 분기가 따로 만든 변화량만 더했다.</span></div><div class="qp-both"><b>3 × 5 = 15</b><span>따로 바꾼 효과의 합 13보다 2 크다. 이 2가 교차항이다.</span></div></div></fieldset>

Gate만 바꿔서 늘어난 값은 9 − 6 = **3**, Up만 바꿔서 늘어난 값은 10 − 6 = **4**다. 둘을 더하면 6 + 3 + 4 = **13**이다. 그런데 동시에 바꿔서 곱하면 3 × 5 = **15**다. 나머지 **2**가 두 변화량을 곱한 **교차항**이다.

<div class="qp-eq"><strong>교차항 = (3 − 2) × (5 − 3) = 2</strong><small>교차항을 빼도 Gate가 바뀐 부분과 Up이 바뀐 부분은 각각 남아 있다.</small></div>

교차항을 빼면 항상 숫자가 작아질까? Gate가 2에서 3으로 오르지만 Up이 3에서 1로 내리면 교차항은 1 × (−2) = −2다. 이때는 3에서 −2를 빼서 **5로 커진다**. 실제 모델에서는 양수와 음수가 섞이고 Down에서 다시 합쳐진다. 그래서 풀이 길이가 어느 쪽으로 변할지는 실제로 생성해 봐야 한다.

<details class="qp-details"><summary>벡터 식과 실제 코드의 다섯 조건</summary><p>g = SiLU(W<sub>Gate</sub>x), u = W<sub>Up</sub>x로 두고, SFT의 출력을 g₀, u₀, 제공 가중치로 계산한 출력을 g₁, u₁이라 한다. 각 좌표에서 Δg = g₁ − g₀, Δu = u₁ − u₀이다. ⊙는 같은 좌표끼리 곱하는 연산이다.</p><p>기준 곱은 g₀ ⊙ u₀이고 Gate만 바꾼 효과 G = Δg ⊙ u₀, Up만 바꾼 효과 U = g₀ ⊙ Δu, 교차항 I = Δg ⊙ Δu다. SFT의 원래 MLP 출력에 아래 보정량을 더한다. D는 SFT의 Down 행렬이다.</p><ul><li><code>base</code>는 그대로 둔다.</li><li><code>gate</code>는 D(G), <code>up</code>은 D(U)를 더한다.</li><li><code>both</code>는 D(G + U + I)를 더한다.</li><li><code>main</code>은 D(G + U)를 더한다.</li></ul><p>코드는 전체 변화량에서 D(I)를 빼서 마지막 조건을 얻는다. 같은 x에서 한 번 계산한 값에 대한 분해다. 조건별로 상태와 생성 토큰이 달라진 뒤의 정답률이나 토큰 수가 이 식대로 합쳐지지는 않는다.</p></details>

<h2 id="map-case">4. 실제 문제에서 어디부터 달라졌을까?</h2>

첫 예시의 지도 문제로 돌아가자. 영어로 출제한 질문을 한국어로 옮겼다. T는 19장씩 26상자를 받았고 Y는 T보다 35장 많다. P는 Y보다 28장 적고 W는 P보다 50장 적다. **구하는 값은 P의 지도 수**다.

<div class="qp-example"><small>정답 검산 · W의 정보는 필요하지 않다</small><div class="qp-chain"><b>T = 494장</b><span>35장 더함 →</span><b>Y = 529장</b><span>28장 뺌 →</span><b>P = 501장</b></div></div>

각 조건의 첫 97개 응답 토큰과 난수열을 맞췄다. 97번째 토큰을 모델에 다시 넣을 때 보정을 시작하므로 98번째 출력부터 달라질 수 있다. 같은 확률분포를 만들지 않더라도 같은 토큰을 선택할 수 있어, 개입 직후 바로 문장이 달라지지는 않을 수 있다.

<figure class="qd-fig" id="time-map">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-22-pathways/fork.svg" target="_blank" rel="noopener" aria-label="응답 97번째 토큰을 입력할 때부터 개입했다. 지도 문제의 QF-free 조건에서 164번째 토큰이 처음 달라졌다. 교차항을 넣었을 때 7,236토큰을 써서 491장으로 틀렸고 뺐을 때 2,137토큰을 써서 501장으로 맞혔다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-22-pathways/fork.svg" width="760" height="502" alt="응답 97번째 토큰을 입력할 때부터 개입했다. 지도 문제의 QF-free 조건에서 164번째 토큰이 처음 달라졌다. 교차항을 넣었을 때 7,236토큰을 써서 491장으로 틀렸고 뺐을 때 2,137토큰을 써서 501장으로 맞혔다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-22-pathways/fork.svg" width="760" height="502" alt=""></span></a>
<figcaption><strong>그림 3. 실제 지도 문항의 생성 기록.</strong> 왼쪽은 QF-free 가중치를 쓴 두 실행의 시간 순서다. 오른쪽은 같은 문항을 다섯 조건으로 풀었을 때의 최종 답과 길이다. 각 막대의 길이는 실제로 쓴 토큰 수에 비례한다. <a href="../uploads/qfft/figures/2026-12-22-pathways/fork.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

QF-free의 두 출력은 163번째 토큰까지 같았다. 164번째에 다른 토큰을 고른 뒤부터는 각자 쓴 풀이가 다음 입력이 된다. SF-free에서는 250번째에 처음 다른 토큰을 골랐다. 609번째 출력을 만든 뒤에는 더 이상 보정하지 않지만 이미 쓴 풀이와 저장된 내부 정보는 남는다. 이 기록만으로 164번째에 계산 오류가 고쳐졌다고 판단할 수는 없다.

<h3 id="replay">같은 문항을 다시 읽혔을 때의 Gate와 Up</h3>

저장된 질문과 첫 97개 응답 토큰을 로컬 모델에 다시 넣었다. 6번 층 MLP의 **첫 번째 좌표**를 고정해 살펴보면, 설명용 숫자보다 훨씬 작은 차이가 보인다.

| 가중치 출처 | Gate 계수 | Up 값 | 교차항 |
|---|---:|---:|---:|
| 표준 SFT | 0.853225 | −1.568494 | 기준 |
| QF-free | 0.854335 | −1.579447 | −0.00001216 |
| SF-free | 0.861123 | −1.587012 | −0.00014625 |

QF-free에서 Gate의 차이는 약 +0.001110, Up의 차이는 약 −0.010953이다. 둘을 곱한 음수 항을 빼면 이 칸의 곱은 **−1.349377에서 −1.349365로 조금 커진다.** 이 좌표 하나가 답을 바꿨다는 뜻은 아니다. 실제 실험은 18,944개 좌표를 함께 바꾼다.

<details class="qp-details"><summary>내부 값의 출처와 재계산의 한계</summary><p>첫 후속 묶음의 지도 문항에서 두 제공 모델 각각 11개 조건의 첫 97토큰이 같음을 확인했다. 채팅 형식을 포함한 101개 입력 토큰과 97개 응답 토큰을 한꺼번에 읽히고 마지막 위치의 MLP 입력을 사용했다. 첫 좌표는 배열 인덱스 0이다. 표는 반올림 전 값으로 계산했다.</p><p>위 표는 CPU에서 32비트 부동소수점으로 다시 계산했다. GPU에서 응답을 만들 때는 bfloat16과 캐시를 사용했으므로 당시 내부 값과 마지막 자릿수까지 일치한다고 가정하지 않는다. 그림 3의 정답과 길이는 실제 GPU 출력 기록에서 얻었다.</p></details>

<h2 id="reverse">5. 반대로 정답을 놓친 경우는?</h2>

**병 채우기 문제 · 첫 후속 평가.** 네 기계 중 D는 30초 동안 87병을 채운다. 다른 기계와의 속도 비교도 주어졌지만 D가 1분에 채우는 수는 87 × 2 = **174병**이다. 문제의 핵심 조건만 옮겼다.

| 가중치 출처 | 교차항 포함 | 교차항 제외 |
|---|---|---|
| QF-free | 174병 · 6,045토큰 | 174병 · 6,190토큰 |
| SF-free | 174병 · 2,648토큰 | 미완결 · 8,192토큰 |

SF-free 조건은 교차항을 빼자 허용된 토큰 수 안에 답을 끝내지 못했다. 이런 응답은 오답으로 집계한다. 첫 후속 24문항에서 SF-free가 새로 놓친 두 문제는 모두 이처럼 **끝까지 답을 쓰지 못한 경우**였다.

**같은 문제에서 두 조건이 반대로 움직인 예 · 개발 평가.** 한 직사각형의 넓이는 3,465㎡이고 세로는 77m다. 다른 세 밭의 정보도 있지만 질문은 이 밭의 가로 길이다. 정답은 3,465 ÷ 77 = **45m**다.

| 가중치 출처 | 교차항 포함 | 교차항 제외 |
|---|---|---|
| QF-free | 미완결 · 8,192토큰 | 45m · 5,572토큰 |
| SF-free | 45m · 5,118토큰 | 미완결 · 8,192토큰 |

표준 SFT는 6,172토큰을 써서 45m를 맞혔다. 한쪽은 정답을 회복하고 다른 쪽은 잃은 문항은 개발 24문항에서 이 한 건이었다. 첫 후속 24문항에서는 두 조건이 **서로 다른 문항**에서 정답을 얻거나 잃었다. 세 예시는 결과가 갈리는 경우를 설명하려고 골랐다.

<h2 id="evidence">6. 전체 문항에서도 필요한 계산을 잘 배분했나?</h2>

각 행은 24문항이다. 화살표는 교차항을 포함한 조건에서 제외한 조건으로 바꾼 결과다. 평균 출력은 토큰 단위로 반올림했다.

| 문항 | 가중치 | 정답 | 평균 출력 | 완결 |
|---|---|---:|---:|---:|
| 개발 | QF-free | 17 → 20 | 4,429 → 4,122 | 18 → 21 |
| 개발 | SF-free | 19 → 15 | 4,230 → 5,098 | 20 → 15 |
| 후속 첫 묶음 | QF-free | 11 → 13 | 5,186 → 4,895 | 16 → 15 |
| 후속 첫 묶음 | SF-free | 13 → 11 | 5,390 → 5,558 | 15 → 12 |

후속 문항에서 QF-free로 교차항을 빼면 새로 맞힌 답이 2개이고 새로 놓친 답은 없었다. SF-free에서는 새로 맞힌 답이 없고 2개를 놓쳤다. 표준 SFT의 후속 결과는 정답 9개, 평균 5,043토큰, 완결 17개다. **11 → 13개는 두 편집 간 차이**이고 표준 SFT와의 비교는 9 → 13개다.

첫 후속 평가의 QF-free 조건에서는 교차항을 뺀 뒤 평균 출력이 291토큰 줄었다. 하지만 실제로 짧아진 문항은 **24개 중 8개**였다. 전체 순감소 6,987토큰 가운데 지도 문제 한 건이 5,099토큰을 차지했다. SF-free에서는 4개만 짧아졌다. 평균 길이가 줄었다는 사실만으로 문항별로 필요한 계산을 더 잘 판단한다고 결론 내리기 어렵다.

<h2 id="next-check">7. 왜 이런 차이가 생겼는지 어떻게 검증할까?</h2>

현재 가설은 **학습 입력에 따라 Gate와 Up이 함께 바뀌는 방식이 달라지고, 이 차이가 풀이를 이어 가거나 끝내는 데 영향을 준다**는 것이다. 이 설명과 우연한 생성 차이를 구분할 검사가 남아 있다.

1. **문항을 바꾼다.** 첫 후속 24문항은 이전 고정 문맥 검사에서도 사용했다. 후속 168문항 중 그 검사와 겹치지 않는 96문항에도 이전 생성 실험에서 사용한 24문항이 있다. 두 실험의 저장 응답에 없던 72문항을 별도로 평가한다.
2. **원인을 좁힌다.** 질문만 뺀 모델, 시스템 지시만 뺀 모델, 첫 토큰 손실만 제외한 모델을 대조한다. 학습 시드와 데이터, 층을 바꿔도 차이가 이어지는지 확인한다.
3. **계산량과 완결을 함께 본다.** 여러 생성 시드에서 같은 예산으로 정답과 완결을 비교한다. 더 생각하면 맞힐 수 있는 문항에서 이득이 남는지는 추가 계산을 허용하는 대조로 따로 검증해야 한다.

[Gate와 Up의 원형인 GLU와 SwiGLU 논문](https://arxiv.org/abs/2002.05202) · [Qwen2 MLP 구현](https://github.com/huggingface/transformers/blob/main/src/transformers/models/qwen2/modeling_qwen2.py) · [11개 조건과 전체 실험 설계](../research/qfft-reasoning-pathways.html#design)
