---
title: 풀이가 길어지는 신호는 어디에서 생기는가?
project: QFFT · 방법론
order: 1
status: 진행 중
summary: QF-free와 SF-free의 학습 변화를 이용해 MLP의 두 분기와 다음 층으로 전달되는 신호를 분리했다. 같은 문항에서 계산량이 어떻게 달라지는지 관찰하고, 한 번 정한 규칙으로 유용한 추론을 보존할 수 있는지 검증한다.
published: true
---

<div class="qp-note"><strong>연구 보고서 · 2026년 12월 22일</strong><a href="qfft-adaptive-reasoning.html">QFFT 연구 개요로 돌아가기</a></div>

## 초록

한 번 더 생각하면 정답에 도달할 수 있는 문제와, 이미 답을 구한 뒤 같은 계산을 반복하는 문제가 있다. 두 경우에 똑같이 풀이를 줄이면 평균 비용은 낮아져도 필요한 계산을 잃을 수 있다. 이 연구는 **긴 풀이를 지속시키는 성분과 문항에 따라 계산을 달리하는 성분을 따로 조절할 수 있는가**를 묻는다.

학습 조건이 다른 두 모델의 출력 길이를 자체 생성 192문항에서 비교했다. 로그 길이 상관은 0.655였으나 유형과 계산 단계를 보정한 뒤 0.024로 낮아졌다. 가중치로 조사한 81개 경로 중 한 후보가 재검사까지 남았고, 인접 층에서도 비슷한 신호가 관찰됐다. 이에 같은 풀이를 읽는 모델의 내부 연산을 직접 바꾸어 자유 생성 결과를 비교했다. **후속 168문항에서 QF-free 가중치를 적용한 MLP의 교차항을 빼자 정답 수가 74개에서 86개로 바뀌었다.** 표준 SFT는 81개를 맞혔고, QF 제외 조건은 표준 SFT보다 평균 173토큰을 더 썼다. 학습 조건에 따라 교차항의 효과가 달라지는지와 실제 계산을 절약하는지는 각각 확인해야 한다.

<nav class="qp-nav" aria-label="보고서 목차"><a href="#priorities">연구 가능성 순위</a><a href="#question">1 연구 질문</a><a href="#paths">2 경로 선정</a><a href="#method">3 방법</a><a href="#design">4 실험 설계</a><a href="#dataset">문항 출처</a><a href="#dedup">중복 검사</a><a href="#results">5 결과</a><a href="#discussion">6 논의</a><a href="#references">참고문헌</a></nav>

**한국어 해설**　[지도 한 문제를 풀며 연산 따라가기](../experiments/2026-12-22-c-mlp-interaction.html#gate-guide) · [168문항 결과](#paired-results) · [계산 단계별 변화](../experiments/2026-12-22-c-mlp-interaction.html#matched-trio)

**그림으로 읽기**　[두 분기 계산](#gate-figure) · [MLP와 Value 비교](#route-figure) · [문항 차이 보호](#protect-figure) · [두 실험 결과](#cross-results)

<h2 id="question">1. 같은 풀이 길이가 같은 판단을 뜻하는가?</h2>

### 1.1 학습 조건이 다른 두 모델

[QFFT 연구 개요의 학습 입력 그림](qfft-adaptive-reasoning.html#training-figure)에서 두 비교 모델을 골랐다. **QF-free**는 질문을 뺀 상태로, **SF-free**는 시스템 프롬프트를 뺀 상태로 학습했다. 두 모델 모두 첫 응답 토큰을 맞히는 손실을 제외했다. 첫 토큰 자체는 뒤 토큰을 예측하는 문맥에 남는다. 추론할 때 두 모델은 같은 시스템 프롬프트와 질문을 받는다.

두 모델이 모두 짧게 답하더라도 한쪽은 특정 단어에서 바로 풀이를 마치고 다른 쪽은 필요한 계산을 끝냈을 때 마칠 수 있다. 그래서 다음 세 가지를 나누어 검증한다.

| 검증할 가설 | 실험에서 바꾸는 부분 | 가설을 약화하는 결과 |
|---|---|---|
| 생성 · 두 분기의 결합이 장문 성향에 관여한다 | MLP의 Gate와 Up을 각각 또는 함께 바꾼다 | 결합 항을 빼도 결과가 그대로다 |
| 전달 · 그 효과가 다음 층의 Value를 거친다 | 해당 층의 Value로 가는 부분만 바꾼다 | 전체 MLP의 효과가 해당 경로에서는 사라진다 |
| 보존 · 문항별 차이를 유지하는 편집이 유리하다 | 같은 평균 변화량으로 보호 제약의 유무를 비교한다 | 상수 보정이나 무작위 대조와 차이가 없다 |

세 가설을 각각 판정한다. 예를 들어 첫 번째 개입만 성능을 개선하면 MLP를 조절하는 방법으로 발전시킬 수 있다. 세 가지를 하나의 원리로 설명하려면 같은 신호가 생성되고 전달된다는 증거와 보호 제약의 추가 이득이 모두 필요하다.

### 1.2 문항을 짝짓는 방법

한 상황에서 목표만 바꿔 비교한다. 다음은 원리를 보여 주는 **설명용 예시**다. 실험 문항이나 실제 모델 출력과 구별해 읽어야 한다.

<div class="qp-example"><small>같은 출발값과 같은 규칙</small><div class="qp-chain" aria-label="A는 8, 5를 더하면 B는 13, 2를 곱하면 C는 26, 4를 빼면 D는 22"><b>A = 8</b><span>+5 →</span><b>B = 13</b><span>×2 →</span><b>C = 26</b><span>−4 →</span><b>D = 22</b></div><p>“B의 값은?”에는 한 단계, “D의 값은?”에는 세 단계가 필요하다. 두 질문 사이에서 달라진 것은 목표 하나다.</p></div>

실제 자료에서는 산술 관계와 수조·창고에서 값이 전달되는 경로 등을 사용했다. [문항 생성과 사용 이력](#dataset)을 별도로 기록했다. 같은 상황에 속한 세 질문은 입력 길이가 같고, 목표를 나타내는 한 토큰만 다르다. 단계 수가 많아도 모델이 한 번에 답을 구할 수 있고, 단순한 문제를 여러 번 검산할 수도 있다. **구조상 필요한 단계 수**와 **추가 토큰이 정답률을 얼마나 높이는지**는 따로 측정해야 한다.

<h2 id="paths">2. 왜 81개 경로를 비교했는가?</h2>

기반 모델인 Qwen2.5-7B-Instruct에는 28개 층이 있다. 한 층의 MLP가 계산 결과를 더하면 다음 층의 어텐션이 그 값을 읽는다. 사이에 다른 층이 끼지 않아 어떤 연산이 신호를 받는지 추적하기 쉬운 **인접 층**부터 조사했다.

<figure class="qp-network"><div class="qp-origin">앞층 MLP <span>계산 결과를 더한다</span></div><div class="qp-junction" aria-hidden="true"></div><div class="qp-receivers"><div><b>Query</b><span>무엇을 찾을까?</span></div><div><b>Key</b><span>어디가 관련될까?</span></div><div class="qp-selected"><b>Value</b><span>무슨 내용을 보낼까?</span></div></div><figcaption>그림 1. 층 사이 경계 27개 × 다음 층의 읽기 연산 3개 = 81개 경로. 강조한 Value가 실제 생성 시험의 대상이다.</figcaption></figure>

81개는 인접 층에서 정한 **탐색 범위**다. 멀리 떨어진 층, 개별 헤드의 조합, MLP 사이의 직접 연결까지 포함하면 가능한 경로는 더 많다. 층 번호는 0부터 센다.

<details class="qp-details"><summary>경로가 비슷한지 계산한 방법과 후보 선정 기준</summary><p>앞층의 MLP 출력 행렬 D를 QFFT 모델에서 가져와 고정했다. 다음 층 읽기 행렬 W와 입력 정규화의 학습 계수 γ를 이용해 <code>W diag(γ) D</code>를 계산했다. 이 행렬은 MLP가 같은 신호를 냈을 때 다음 층의 읽기가 얼마나 달라질 수 있는지 보여 준다. 실제 활성값과 토큰별 정규화 분모, 위치 회전은 생략한다.</p><p>각 학습 모델에서 같은 학습 시드의 SFT를 뺀 변화량을 구했다. QF-free와 SF-free의 차이를 비교할 때 서로 다른 시드의 SFT를 사용해 공통 기준을 빼면서 생기는 상관을 줄였다. 두 시드의 역할을 바꾼 비교와 S1.1에서 학습한 SF-free에 대한 두 비교까지 포함했다.</p><p>출력 행렬의 열을 둘로 나눠 양쪽 모두에서 코사인 유사도가 양수이고, 전체 유사도가 읽기 행렬 단독 및 좌표를 섞은 대조를 넘어야 후보로 남겼다. 이 기준은 후보 선별용이다. 같은 모델에서 가중치의 다른 부분을 읽는 절차에는 새로운 모델에서 재현하는 것과 다른 한계가 있다.</p></details>

<h2 id="method">3. 내부 연산을 분리하는 세 가지 방법</h2>

### 3.1 생성 단계에서 Gate와 Up을 나누어 바꾸기

MLP는 입력 벡터를 받아 다음 층에 넘길 값을 계산하는 부분이다. 여기서 쓰는 SwiGLU에는 두 갈래가 있다. **Gate**는 각 성분에 걸리는 계수를 계산하고, **Up**은 그 계수와 곱할 값을 만든다. 같은 위치에 있는 두 값을 곱한 다음 Down 행렬로 원래 차원에 돌려보낸다.

<div class="qp-eq"><span>g = SiLU(W<sub>gate</sub> x)　 ·　 u = W<sub>up</sub> x</span><strong>MLP(x) = W<sub>down</sub> (g ⊙ u)</strong><small>⊙는 같은 위치에 있는 원소끼리의 곱이다. g는 활성화 함수를 지난 값이다.</small></div>

<figure class="qd-fig" id="gate-figure">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-22-pathways/gate.svg" target="_blank" rel="noopener" aria-label="같은 6번 층 입력을 Gate와 Up에 전달한다. 각 분기에 SFT 또는 제공 모델 가중치를 넣어 네 가지 곱을 계산한다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-22-pathways/gate.svg" width="760" height="428" alt="같은 6번 층 입력을 Gate와 Up에 전달한다. 각 분기에 SFT 또는 제공 모델 가중치를 넣어 네 가지 곱을 계산한다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-22-pathways/gate.svg" width="760" height="428" alt=""></span></a>
<figcaption><strong>그림 2. 두 갈래를 따로 바꾸는 방법.</strong> 행은 Gate, 열은 Up의 가중치 출처다. SFT가 계산한 입력을 네 칸에 똑같이 넣는다. 제공 모델의 답이나 풀이를 가져오지 않는다. <a href="../uploads/qfft/figures/2026-12-22-pathways/gate.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

표준 SFT를 기준으로 먼저 Gate만, 다음에는 Up만 바꾼다. 두 번의 변화량을 기준값에 더하면 두 분기를 함께 바꾼 결과와 같을까? 아래 그림에서 **교차항 제외**와 **두 분기 모두**를 번갈아 선택하면 차이가 보인다.

<fieldset class="qp-calc"><legend>계산 예제 · 성분 하나만 남긴 가상 입력</legend><p>Gate는 2에서 3으로, Up은 3에서 5로 바꾼다. 아래 다섯 조건을 선택해 보자.</p>
<input type="radio" id="qp-base" name="qp-op"><label for="qp-base">기준</label>
<input type="radio" id="qp-gate" name="qp-op"><label for="qp-gate">Gate만</label>
<input type="radio" id="qp-up" name="qp-op"><label for="qp-up">Up만</label>
<input type="radio" id="qp-add" name="qp-op"><label for="qp-add">교차항 제외</label>
<input type="radio" id="qp-both" name="qp-op" checked><label for="qp-both">두 분기 모두</label>
<div class="qd-area" aria-hidden="true"><span></span><span>Up 3</span><span>변화 +2</span><span>Gate<br>2</span><div class="qd-fixed">기준<b>6</b></div><div class="qd-up">Up 효과<b>4</b></div><span>변화<br>+1</span><div class="qd-gate">Gate 효과<b>3</b></div><div class="qd-cross">교차항<b>2</b></div></div>
<small class="qd-legend">가로는 Up, 세로는 Gate다. 선택한 조건에 포함된 영역의 넓이를 더한다.</small>
<div class="qp-output" aria-live="polite"><div class="qp-base"><b>2 × 3 = 6</b><span>원래 연산의 출력은 6이다.</span></div><div class="qp-gate"><b>3 × 3 = 9</b><span>Gate만 바꾸면 기준보다 3 커진다.</span></div><div class="qp-up"><b>2 × 5 = 10</b><span>Up만 바꾸면 기준보다 4 커진다.</span></div><div class="qp-add"><b>6 + 3 + 4 = 13</b><span>기준에 각 분기가 따로 만든 변화량만 더했다.</span></div><div class="qp-both"><b>3 × 5 = 15</b><span>따로 바꾼 효과의 합 13보다 2 크다. 이 2가 교차항이다.</span></div></div></fieldset>

원래 두 값을 g₀, u₀라 하고 학습 조건을 바꿨을 때의 차이를 Δg, Δu라 두면, 두 분기에서 생긴 변화는 다음 세 항으로 정확히 나뉜다.

<div class="qp-eq"><strong>Δ(g ⊙ u) = Δg ⊙ u₀ + g₀ ⊙ Δu + Δg ⊙ Δu</strong><small>왼쪽부터 Gate만 바꾼 효과, Up만 바꾼 효과, 두 변화의 교차항이다.</small></div>

교차항을 시험할 때는 두 분기를 모두 바꾼 상태와 그 상태에서 마지막 항만 뺀 경우를 비교한다. 수신 모델의 입력과 Down 행렬은 같다. 이 식은 한 연산에서의 정확한 분해다. 생성이 시작되면 단어 하나의 차이로 뒤의 풀이도 달라질 수 있으므로 출력 토큰 수가 같은 비율로 바뀐다고 가정하지 않는다.

### 3.2 전달 단계에서 Value만 바꾸기

첫 실험은 6번 층 MLP의 출력에 변화를 더한다. 그러면 뒤에 있는 여러 연산이 모두 그 값을 읽는다. 두 번째 실험은 **7번 층의 Value가 읽는 몫**만 바꾼다. 앞에서 계산한 변화량을 원래의 정규화 분모와 Value 행렬에 통과시키고, 계산된 값만 해당 위치에 더한다.

<figure class="qd-fig" id="route-figure">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-22-pathways/route.svg" target="_blank" rel="noopener" aria-label="6번 층 잔차에 변화량을 더하는 조건과, 원래 정규화 분모를 사용해 7번 층의 Value만 바꾸는 조건을 따로 비교한다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-22-pathways/route.svg" width="760" height="448" alt="6번 층 잔차에 변화량을 더하는 조건과, 원래 정규화 분모를 사용해 7번 층의 Value만 바꾸는 조건을 따로 비교한다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-22-pathways/route.svg" width="760" height="448" alt=""></span></a>
<figcaption><strong>그림 3. 같은 변화량을 서로 다른 위치에 넣는 두 실험.</strong> 빨간 화살표가 바꾸는 경로다. h는 MLP 출력을 더하기 전의 잔차, γ는 정규화 계수, ρ는 원래 잔차 h + m에서 구한 정규화 분모다. <a href="../uploads/qfft/figures/2026-12-22-pathways/route.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

예를 들어 위 계산에서 Down이 1이라면 MLP 출력 변화 Δm은 교차항을 포함할 때 15 − 6 = 9, 제외할 때 13 − 6 = 7이다. 정규화 분모가 2이고 γ와 Value 가중치가 모두 1인 가상 예에서, 오른쪽 경로가 Value에 더할 양은 각각 4.5와 3.5가 된다. 실제 실험에서는 벡터와 행렬로 계산한다.

개입하는 순간 그 층의 Query와 Key는 그대로여서 어떤 위치를 얼마나 읽는지 유지된다. 달라지는 것은 읽어서 전달하는 내용이다. 이후 토큰은 변경된 Value를 다시 사용할 수 있어 다음 시점의 어텐션까지 같다고 할 수는 없다.

### 3.3 문항별 차이를 보호하는 고정 규칙 만들기

개발용 질문마다 강도를 따로 정하면 새 질문을 받을 때마다 다시 계산해야 한다. 여기서는 보정용 자료에서 한 방향과 한 변화 벡터를 구한 뒤 고정한다. 실제로는 현재 토큰의 내부 신호가 이 방향을 얼마나 가리키는지에 따라 변화량이 달라진다.

1. 보정용 96개 상황에서 같은 사실을 사용하는 첫 번째와 세 번째 수준의 질문을 짝짓는다. 수준은 유형 안의 순서다.
2. 풀이 65–96번째 토큰의 MLP 출력에 다음 층의 정규화 분모를 반영해 평균을 구한다.
3. 두 질문의 평균 신호 차이가 놓인 방향을 모은다. 전체 평균에서 그 방향들과 겹치는 부분을 뺀다.
4. 남은 방향으로 편집 계수를 계산한다. 보정 자료에서 평균 변화량을 같게 맞춘 뒤, 보호 제약이 없는 편집·상수 보정·방향을 섞은 대조와 비교한다.

<figure class="qd-fig" id="protect-figure">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-22-pathways/protect.svg" target="_blank" rel="noopener" aria-label="1단계와 3단계 질문의 신호가 가로축으로만 다를 때 세로축으로 계수를 구하면 두 질문에 같은 보정량을 더할 수 있다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-22-pathways/protect.svg" width="760" height="418" alt="1단계와 3단계 질문의 신호가 가로축으로만 다를 때 세로축으로 계수를 구하면 두 질문에 같은 보정량을 더할 수 있다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-22-pathways/protect.svg" width="760" height="418" alt=""></span></a>
<figcaption><strong>그림 4. 문항 차이 보호의 기하학적 원리.</strong> 두 질문의 평균 신호를 두 점으로 그린 설명용 예시다. b는 보정 자료로 정한 평균 Value 변화량이다. 평균 방향으로 보정하면 한쪽에 0.75b, 다른 쪽에 1.25b가 더해진다. 수직인 방향을 쓰면 양쪽 모두 b가 더해진다. <a href="../uploads/qfft/figures/2026-12-22-pathways/protect.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

그림에서 두 신호의 차이는 오른쪽으로 두 칸이다. 세로 좌표로만 계수를 구하면 두 신호에 같은 양이 더해져 원래 차이가 남는다. 세로 좌표가 다른 새 입력에는 같은 규칙을 써도 보정량이 달라진다. 문제마다 사람이 강도를 정할 필요는 없다.

<details class="qp-details"><summary>수식으로 확인하는 보호 범위</summary><p>입력 신호를 z, 보정 표본의 평균을 μ, 질문 쌍의 차이들이 만드는 공간으로의 직교투영을 P라 두자. u = μ − Pμ로 정하고, 평균 Value 변화 벡터 b를 사용해 <code>δv(z) = b (uᵀz)/(uᵀμ)</code>를 더한다. 보정에 사용한 각 쌍의 차이 d에는 uᵀd = 0이므로 두 질문의 평균 보정량이 같다. 분모가 거의 0이면 이 방향은 사용하기 어렵다.</p><p>이 제약이 지키는 것은 고정된 입력에서 측정한 평균 신호의 차이다. 새 문항의 판단 능력이나 최종 정답률을 지키는지는 별도 실험으로 확인해야 한다.</p></details>

<h2 id="design">4. 실험 설계</h2>

기반 모델은 Qwen2.5-7B-Instruct다. LIMO로 학습한 표준 SFT를 수신 모델로 사용했다. QF-free와 SF-free에서 각각 Gate와 Up 가중치를 가져와 두 번 실험했다. 두 실험에서 같은 SFT를 사용하고 제공 모델만 바꿨다.

<h3 id="dataset">4.1 문항 출처와 분할 기준</h3>

**직접 작성한 규칙으로 영어 문제 864개를 생성했다.** 난수 시드는 22122027이다. 12개 유형에서 288개 상황을 만들고, 한 상황에 세 가지 목표를 둔다. 입력을 길게 하거나 새로운 정보를 덧붙이지 않고도 계산 경로만 달라지도록 설계했다.

- 지도 문제에서 안내소 T, Y, P 중 어느 곳을 묻느냐에 따라 답은 각각 494장, 529장, 501장이다. 세 질문은 모두 영문 본문이 73토큰이다. [실제 문항과 응답 비교](../experiments/2026-12-22-c-mlp-interaction.html#dataset)
- 한 묶음 안에서는 문자 수, 단어 수, 숫자의 개수와 자릿수, 입력 토큰 수, 정답 자릿수를 맞췄다. 시스템 지시를 넣은 뒤에도 목표를 나타내는 토큰 한 자리만 다르다. 생성 규칙으로 낸 정답을 두 번째 계산법으로 검산했다.
- 세 목표는 유형 안에서 필요한 연산이 적은 순서다. 예를 들어 지도는 1·2·3회, 병 채우기는 2·4·6회, 스튜디오 요금은 1·3·5회다. 세 번째 목표가 항상 세 번의 연산을 뜻하지는 않는다. 실제 모델이 더 생각하면 유리한지는 별도 질문이다.

| 용도 | 상황 × 질문 | 사용한 유형 |
|---|---:|---|
| 위치 탐색과 보정 | 96 × 3 = 288 | 셔틀 환승, 회전 다이얼, 스튜디오 요금 각 96문항 |
| 개발 점검 | 8 × 3 = 24 | 직사각형 밭의 넓이와 변 길이 |
| 후속 평가 | 56 × 3 = 168 | 안내소 지도, 병 채우기, 수조 물 혼합, 창고 운송 각 42문항 |

**864개 중 이번 설계에 들어간 문항은 480개**다. 표 조회용 진단 문항 264개와 앞선 평가에 배정했던 다섯 묶음 120개를 제외했다. 유형과 상황은 보정·개발·후속 평가 사이에서 겹치지 않는다. 보정 자료는 위치를 탐색하고 고정된 보호 방향을 구하는 데 썼다. MLP의 교차항은 각 토큰에서 직접 계산한다.

<h3 id="reuse">4.2 후속 168문항 중 이전 실험에서 본 문제는 몇 개인가?</h3>

기존의 길이 상관 분석은 64상황의 192문항을 사용했다. 그중 96문항의 풀이를 고정 문맥 검사에도 썼다. 아래는 후속 평가 목록과 이전 두 실험의 저장된 응답을 문항 식별자로 대조한 결과다. **각 행은 서로 겹치지 않는다.**

| 앞선 사용 이력 | 상황 | 문항 | 결과 해석 |
|---|---:|---:|---|
| 고정 문맥 검사에서 풀이를 읽힘 | 24 | 72 | 첫 후속 24문항 포함. 같은 문항에서 개입 효과 비교 |
| 고정 문맥 검사 밖에서 이미 생성함 | 8 | 24 | 이전 생성 기록이 있어 별도 보고 |
| 두 실험의 저장 응답에서 찾지 못함 | 24 | 72 | 네 유형에서 각 18개. 문항이 바뀌어도 결과가 이어지는지 점검 |

**12월 22일 재검산.** 앞서 고정 문맥 검사와 겹치지 않는 96문항을 새 평가 대상으로 설명했다. 그중 24문항에 이전 생성 기록이 추가로 확인됐다. 마지막 72문항도 같은 생성 규칙을 사용하므로 새로운 유형에 대한 일반화나 외부 벤치마크 성능을 입증하지 않는다. 개발 24문항은 앞선 생성 기록에 모두 등장해 탐색에만 사용한다.

<h3 id="dedup">4.3 벤치마크와 학습 질문의 중복 검사</h3>

비교 자료의 **질문 본문**을 추출했다. 23개 파일의 총 41,828행을 정규화해 중복을 합치면 고유 질문 27,811개다. 아래 수치는 합치기 전 건수다. 공개 벤치마크에서 질문을 뽑아 생성 규칙에 넣거나, 이 항목들을 모델의 보정 입력으로 사용하지 않았다.

| 비교 자료 | 검사한 범위 | 원본 행 수 |
|---|---|---:|
| [GSM8K](https://huggingface.co/datasets/openai/gsm8k) | 학습 7,473 + 시험 1,319 | 8,792 |
| [MATH 공개 재분할본](https://huggingface.co/datasets/nlile/hendrycks-MATH-benchmark) | 해당 배포본의 학습 12,000 + 시험 500 | 12,500 |
| [Omni-MATH](https://huggingface.co/datasets/KbsdJames/Omni-MATH) | 시험 질문 | 4,428 |
| [ProcessBench](https://huggingface.co/datasets/Qwen/ProcessBench) | GSM8K, MATH, OlympiadBench, Omni-MATH 부분집합 | 3,400 |
| GPQA | 보유 시험 파일 | 198 |
| LIMO | 실제 미세조정에 쓴 질문 | 817 |
| [s1K-1.1](https://huggingface.co/datasets/simplescaling/s1K-1.1) | 공개 학습 질문 | 1,000 |
| 기존 평가·탐색 입력 | MATH, GSM8K, AMC, AIME 2024·2025, Minerva 등 11개 파일 | 10,693 |

| 검사 방법 | 중복 후보로 보는 기준 | 실제 사용 480문항 |
|---|---|---:|
| 표기 차이를 없앤 질문 | 유니코드·대소문자 정규화 후 공백·기호 등을 빼고 일치 | 0건 |
| 숫자를 가린 질문 | 숫자를 같은 표시로 바꾼 뒤 전체 일치 | 0건 |
| 연속 구절 | 영어 단어 또는 숫자 8개가 연속 일치 | 0건 |
| 숫자를 가린 연속 구절 | 숫자를 치환한 뒤 8개 연속 일치 | 0건 |
| 3단어 묶음의 자카드 유사도 | 0.50 이상 | 최대 0.066 |
| 연속 4글자 기반 TF-IDF 코사인 유사도 | 0.80 이상 | 최대 0.637 |

숫자를 가린 연속 구절은 추가 검사다. 원본 864개 중 261개가 이 기준에 걸렸고 모두 처음부터 주 분석에서 제외한 표 조회형이었다. 실제 사용한 480개 중에는 없었다. 연속 구절은 영어 단어와 숫자를 분리해 비교하며 모델이 읽는 토큰과 단위가 다르다.

검사 범위는 위 자료의 질문 문장이다. 공개 s1K-1.1 파일이 실제 학습 전처리본과 같은지는 확인하지 못했다. 풀이의 중복, 바꿔 쓴 동형 문제, 비공개 사전학습 말뭉치까지 대조한 결과는 아니다. [과거 MATH 3,000문항과 LIMO의 중복 확인](qfft-adaptive-reasoning.html#math-overlap)은 이전 평가에 관한 별도 기록이다.

<details class="qp-details"><summary>생성·검사의 재현 정보</summary><p>문항 생성 시드 22122027, 개발 응답 시드 65000, 첫 후속 응답 시드 65001이다. 생성 시드로 다시 만든 864개 질문·정답·메타데이터와 저장본이 일치했다. 문항 파일의 SHA-256은 <code style="overflow-wrap:anywhere">145d5cae84fcd28290b7e576ca45f2b6d6b9f60be65ce73d8f6c5d62fa7608e0</code>이다.</p><p>유사도를 계산할 때는 숫자를 치환했다. 자카드 유사도는 세 단어씩 묶은 집합의 교집합 크기를 합집합 크기로 나눈 값이다. TF-IDF의 어휘와 가중치는 비교 자료에서만 구했다. 생성 풀 전체의 비교 자료 대비 최대 유사도는 각각 0.145와 0.637이었고 생성 풀의 서로 다른 분할 간 최대 문자 코사인 유사도는 0.344였다.</p></details>

### 4.4 고정 문맥 검사와 자유 생성

- **고정 문맥 검사**에서는 모델들에 같은 풀이를 읽힌다. 입력이 같을 때 각 연산이 어떻게 달라지는지 측정한다. 다른 모델의 답을 실제로 따라 쓰게 했을 때의 정답률을 뜻하지 않는다.
- **자유 생성**에서는 같은 질문에 대해 처음 97개 토큰과 난수열을 조건 간에 맞춘다. 97–608번째 응답 토큰을 모델에 넣는 동안 개입하므로 처음 달라질 수 있는 출력은 98번째 토큰이다. 각 조건은 같은 난수열을 사용하며 자신이 생성한 토큰을 다시 입력한다. 609번째 출력까지 직접 영향을 줄 수 있다. 그다음에 개입을 꺼도 이전에 생성한 풀이와 캐시의 영향은 남는다.

생성 상한은 응답당 8,192토큰이다. 종료 토큰이 나오지 않은 응답은 오답으로 처리하고 길이 집계에도 포함했다. 끝난 답의 마지막 `\boxed{…}`에 담긴 정수를 기준 정답과 비교했다. 샘플링 온도는 0.6, top-k는 20, top-p는 0.95다.

<h2 id="results">5. 실험 결과</h2>

### 5.1 유형을 보정하면 길이의 상관이 작아졌다

기존 192문항에서 각 모델의 출력 길이에 1을 더해 로그를 취했다. 각 유형과 단계의 조합마다 두 모델의 평균을 따로 빼고, 그 안에서 어떤 질문을 더 길게 풀었는지 다시 비교했다.

<figure class="qp-forest"><div class="qp-forest-head"><b>QF-free와 SF-free의 길이 상관</b><span>피어슨 r · 95% 구간</span></div>
<div class="qp-ci"><b>전체 문항</b><div><i style="--lo:76.47%;--hi:93.90%;--point:85.46%"></i></div><span>0.655 [0.565, 0.739]</span></div>
<div class="qp-ci"><b>유형·단계 보정</b><div><i style="--lo:6.23%;--hi:38.91%;--point:22.42%"></i></div><span>0.024 [−0.138, 0.189]</span></div>
<div class="qp-ci"><b>같은 상황의 단계 차이</b><div><i style="--lo:2.33%;--hi:51.12%;--point:26.68%"></i></div><span>0.067 [−0.177, 0.311]</span></div>
<div class="qp-axis" aria-hidden="true"><div><span>−0.2</span><span>0</span><span>0.2</span><span>0.4</span><span>0.6</span><span>0.8</span></div></div>
<figcaption>그림 5. 점은 상관계수, 가로선은 같은 유형 안에서 상황을 5,000회 재표집한 95% 구간이다. 아래 두 구간은 모두 0을 포함한다.</figcaption></figure>

두 모델이 같은 유형의 문제를 길게 푼다는 사실만으로 그 안의 특정 문항에 필요한 연산을 비슷하게 판단한다고 결론지을 수 없다. 상한에 도달한 답도 QF-free 60개, SF-free 28개여서 그 뒤의 풀이 길이는 관찰하지 못했다.

### 5.2 가중치에서 찾은 후보는 한 곳에만 고유하지 않았다

81개 중 층별로 56개 행과 512개 열을 표집한 첫 검사에서 6개가 남았다. 겹치지 않는 56개 행과 1,024개 열을 뽑고 좌표를 8회 섞은 대조까지 통과한 곳은 **6번 층 MLP → 7번 층 Value**였다.

남은 400개 행과 17,408개 열에서 QF-free와 SF-free가 학습으로 변화한 방향의 코사인 유사도는 0.0310이었다. 같은 위치에서 서로 다른 학습 시드의 QF-free끼리는 0.2556, SF-free끼리는 0.1161이었다. 기준 행렬을 인접 층의 것으로 바꿔도 0.0282와 0.0302가 나왔다. 한 경로가 선별 과정에서 살아남았다는 사실과 그 경로가 추론을 제어한다는 주장은 구분해야 한다.

### 5.3 고정된 풀이에서 교차항의 크기는 작았다

QFFT가 작성한 96개 풀이를 표준 SFT가 같은 위치까지 읽었다. 각 위치 직전 32토큰 구간에서 한 칸씩 건너뛴 16개 위치를 측정했다. 다음 표는 교차항이 만든 Value 변화의 크기를 두 분기를 모두 바꿨을 때의 변화 크기로 나눈 비율이다. 위치별 비율을 문항 안에서 평균한 뒤 문항과 27개 층 경계에 차례로 중앙값을 취했다.

| 관찰 위치 | 해당 길이를 넘긴 풀이 | QF-free | SF-free |
|---|---:|---:|---:|
| 96토큰 | 96 | 0.78% | 0.51% |
| 512토큰 | 88 | 0.85% | 0.60% |
| 1,024토큰 | 74 | 0.86% | 0.61% |

이 비율은 벡터 크기의 비다. 정답률 변화나 전체 추론에서 해당 연산이 차지하는 기여율로 해석할 수 없다. 긴 풀이가 남는 방식도 위치마다 다르다.

11개 경계의 추가 대조에서 1,024토큰 지점의 교차항 코사인 유사도는 QF-free와 SF-free가 0.092였다. 첫 토큰의 손실을 유지한 A1과 SF-free도 0.117이었다. 관찰한 유사도가 두 학습법에만 나타나는 특징이라는 증거는 부족하다.

<h3 id="pilot">5.4 실제 생성에서 교차항을 제외한 조건은 어떻게 달라졌나?</h3>

<div class="qp-note"><strong>QF-free의 변화를 적용한 개발 실험</strong><span>2026년 12월 22일 12시 16분 완료 · 한국 시각</span></div>

8개 상황의 24문항에 조건 11개를 적용해 응답 264개를 얻었다. 생성 시드는 하나로 고정하고 각 문항을 조건마다 한 번씩 풀었다. 24문항은 모두 한 종류의 산술 과제다. **표준 SFT에서 교차항을 제외한 두 분기의 변화만 적용하면 평균 541토큰을 덜 쓰고 정답이 1개 늘었다.** 각 조건의 길이는 반올림했으며 차이는 반올림 전 값에서 계산했다.

<div class="qp-scroll" tabindex="0" role="region" aria-label="개발 실험 11개 조건의 결과">
<table class="qp-table"><thead><tr><th scope="col">개입 조건</th><th scope="col">정답 / 24</th><th scope="col">평균 토큰</th><th scope="col">완결 / 24</th></tr></thead><tbody>
<tr><th scope="row">표준 SFT</th><td>19</td><td>4,663</td><td>21</td></tr>
<tr><th scope="row">Gate만 변경</th><td>15</td><td>4,557</td><td>16</td></tr>
<tr><th scope="row">Up만 변경</th><td>17</td><td>4,541</td><td>19</td></tr>
<tr><th scope="row">두 분기 모두 변경</th><td>17</td><td>4,429</td><td>18</td></tr>
<tr class="qp-em"><th scope="row">두 분기에서 교차항 제외</th><td>20</td><td>4,122</td><td>21</td></tr>
<tr><th scope="row">Value에만 전달</th><td>17</td><td>4,495</td><td>18</td></tr>
<tr><th scope="row">Value에만 전달 · 교차항 제외</th><td>16</td><td>5,041</td><td>17</td></tr>
<tr><th scope="row">한 방향으로 보정 · 보호 없음</th><td>13</td><td>5,073</td><td>15</td></tr>
<tr><th scope="row">한 방향으로 보정 · 차이 보호</th><td>18</td><td>4,616</td><td>18</td></tr>
<tr><th scope="row">상수 보정</th><td>14</td><td>5,036</td><td>14</td></tr>
<tr><th scope="row">보정 방향 섞기</th><td>15</td><td>4,597</td><td>17</td></tr>
</tbody></table></div>

**정답이 하나 늘어나는 과정에서 어떤 답이 달라졌나?** 표준 SFT와 교차항 제외 조건을 문항별로 짝지었다. 새로 맞힌 문제 4개와 놓친 문제 3개가 동시에 있었다.

<figure class="qp-flips"><div class="qp-stack" aria-hidden="true"><i style="flex:16">16</i><i style="flex:4">4</i><i style="flex:3">3</i><i style="flex:1">1</i></div><ul><li>둘 다 정답 <b>16</b></li><li>새로 맞힘 <b>4</b></li><li>새로 놓침 <b>3</b></li><li>둘 다 오답 <b>1</b></li></ul><figcaption>그림 6. QF-free의 두 분기를 바꾸고 교차항을 제외한 조건과 표준 SFT를 비교했다. 같은 24문항에서 정답이 바뀐 방향. 한 칸의 폭은 해당 문항 수에 비례한다.</figcaption></figure>

첫 번째 상황을 예로 들면 두 번째 질문에서는 3,145토큰을 쓰고 틀렸던 답이 개입 후 1,907토큰으로 정답이 됐다. 반대로 두 번째 상황의 두 번째 질문에서는 3,699토큰을 쓰고 맞혔던 답이 개입 후 6,152토큰을 쓰고도 틀렸다.

이 표본에서 8개 상황을 단위로 5,000회 재표집한 결과, 표준 SFT 대비 교차항 제외 조건의 평균 토큰 변화는 −541개로 95% 구간은 **−1,752~+703개**였다. 정답률 차이는 +4.17%p이고 95% 구간은 **−12.50~+20.83%p**였다. 두 구간 모두 0을 포함한다. 여러 조건을 비교한 개발 실험이므로 이 수치를 일반적인 성능 개선으로 제시하기 어렵다.

교차항의 고유한 효과는 **두 분기를 모두 바꾼 조건**과 비교해야 한다. 교차항을 제외하면 MLP 전체 개입에서는 정답이 17개에서 20개로 늘었지만 Value 경로에서는 17개에서 16개로 줄었다. 이 차이는 전달 경로를 하나로 좁히기 전에 재현해야 할 관찰이다.

<h3 id="sf-pilot">5.5 SF-free의 가중치로 바꿔도 같은 변화가 나타날까?</h3>

표준 SFT가 같은 24문항을 다시 풀었다. 첫 97토큰과 난수열을 맞추고, 이번에는 SF-free의 가중치로 변화량을 구했다. 11개 조건의 응답 264개를 추가로 얻었다. 두 실행의 표준 SFT 응답은 **24개 모두 처음부터 끝까지 같은 토큰열**이었다. 같은 문항을 두 번 사용했으므로 독립된 48문항으로 세지 않는다.

<figure class="qd-fig" id="cross-results">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-22-pathways/result.svg" target="_blank" rel="noopener" aria-label="교차항 제외 시 QF-free는 MLP 정답 17개에서 20개, Value 17개에서 16개다. SF-free는 MLP 19개에서 15개, Value 17개에서 20개다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-22-pathways/result.svg" width="760" height="440" alt="교차항 제외 시 QF-free는 MLP 정답 17개에서 20개, Value 17개에서 16개다. SF-free는 MLP 19개에서 15개, Value 17개에서 20개다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-22-pathways/result.svg" width="760" height="440" alt=""></span></a>
<figcaption><strong>그림 7. 같은 문항에서 교차항을 뺀 전후.</strong> 두 점을 잇는 선은 정답 수의 변화다. 가로 점선 한 칸은 한 문항이다. 각 점 아래에는 평균 출력 토큰 수를 표시했다. 두 실험 모두 LIMO로 학습한 표준 SFT가 답했다. <a href="../uploads/qfft/figures/2026-12-22-pathways/result.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

**제공 모델이 바뀌자 교차항을 뺐을 때 정답이 늘어나는 위치도 달라졌다.** QF-free에서는 MLP 전체에 적용했을 때 정답이 3개 늘었고, SF-free에서는 같은 조작으로 4개 줄었다. Value에만 적용하면 반대였다. 이 결과는 두 학습 조건이 같은 경로를 이용한다는 가설에 불리하다. 표본이 작아 서로 다른 경로를 이용한다고 확정하기도 어렵다.

<details class="qp-details"><summary>SF-free에서 11개 조건의 정답 수와 토큰 수 보기</summary>
<div class="qp-scroll" tabindex="0" role="region" aria-label="SF-free 가중치로 계산한 개발 실험 전체 결과">
<table class="qp-table"><thead><tr><th scope="col">개입 조건</th><th scope="col">정답 / 24</th><th scope="col">평균 토큰</th><th scope="col">완결 / 24</th></tr></thead><tbody>
<tr><th scope="row">표준 SFT</th><td>19</td><td>4,663</td><td>21</td></tr>
<tr><th scope="row">Gate만 변경</th><td>13</td><td>4,890</td><td>15</td></tr>
<tr><th scope="row">Up만 변경</th><td>17</td><td>4,909</td><td>18</td></tr>
<tr><th scope="row">두 분기 모두 변경</th><td>19</td><td>4,230</td><td>20</td></tr>
<tr><th scope="row">두 분기에서 교차항 제외</th><td>15</td><td>5,098</td><td>15</td></tr>
<tr><th scope="row">Value에만 전달</th><td>17</td><td>5,084</td><td>18</td></tr>
<tr class="qp-em"><th scope="row">Value에만 전달 · 교차항 제외</th><td>20</td><td>4,249</td><td>20</td></tr>
<tr><th scope="row">한 방향으로 보정 · 보호 없음</th><td>16</td><td>4,493</td><td>16</td></tr>
<tr><th scope="row">한 방향으로 보정 · 차이 보호</th><td>19</td><td>4,359</td><td>20</td></tr>
<tr><th scope="row">상수 보정</th><td>17</td><td>4,947</td><td>17</td></tr>
<tr><th scope="row">보정 방향 섞기</th><td>16</td><td>4,808</td><td>16</td></tr>
</tbody></table></div></details>

SF-free에서 교차항을 뺀 변화를 Value에만 더했을 때 표준 SFT 대비 정답은 19개에서 20개로 늘고 평균 토큰은 4,663개에서 4,249개로 줄었다. 4문항을 새로 맞히고 3문항을 놓쳤다. 완결된 답은 21개에서 20개로 줄었다. 앞과 같은 방식으로 추정한 평균 길이 차이의 95% 구간은 −1,713~+990토큰, 정답률 차이의 구간은 −8.33~+16.67%p다.

두 실험에서 정답 20개를 얻은 조건은 모두 여러 결과를 살펴본 뒤 눈에 띈 **탐색 결과**다. 사전에 정한 개발 단계의 판정은 두 실험 모두 결론 유보였다.

<h3 id="followup">5.6 첫 후속 24문항에서도 같은 차이가 나타났나?</h3>

12월 22일 13시 6분까지 두 제공 모델이 모두 마친 첫 묶음이다. 안내소 지도, 병 채우기, 수조 물 혼합, 창고 운송을 각 6문항씩 사용했다. 총 8개 상황이다. 개발용 질문과 분리했고 생성 시드는 65001이다. 두 실행에서 표준 SFT는 24문항 모두 같은 답을 생성했다. 정답은 9개, 평균 길이는 5,043토큰, 완결은 17개였다.

| 개입 위치 | 가중치 | 정답 / 24 | 평균 토큰 | 완결 / 24 |
|---|---|---:|---:|---:|
| MLP 전체 | QF-free | 11 → 13 | 5,186 → 4,895 | 16 → 15 |
| MLP 전체 | SF-free | 13 → 11 | 5,390 → 5,558 | 15 → 12 |
| Value만 | QF-free | 17 → 12 | 5,393 → 5,741 | 18 → 12 |
| Value만 | SF-free | 12 → 11 | 5,100 → 5,281 | 16 → 15 |

화살표는 각 경로에서 **교차항을 포함한 조건 → 제외한 조건**이다. MLP에서는 개발 문항과 마찬가지로 QF-free의 정답이 늘면서 길이가 줄었고 SF-free는 반대였다. Value에서는 두 제공 모델 모두 정답이 줄었다. 첫 후속 묶음의 네 비교에서 완결 수는 모두 감소했다.

이 24문항은 고정 문맥 검사와 겹친 72문항에 속한다. 아래 누적 결과에 이 24문항도 한 번씩 들어 있다.

<h3 id="paired-results">5.7 같은 168문항에서 세 가지 개입은 어떻게 달랐나?</h3>

12월 22일 16시 43분 기준이다. 각 칸은 **정답 수 / 평균 출력 토큰 / 완결 수**다. 두 열 모두 표준 SFT가 답했다. 가중치를 제공한 학습 조건만 다르다.

| 적용한 조건 | QF-free | SF-free |
|---|---:|---:|
| 원래 SFT | 81 / 5,160 / 110 | 81 / 5,160 / 110 |
| Gate만 | 84 / 5,318 / 110 | 85 / 5,267 / 108 |
| Up만 | 83 / 5,292 / 108 | 86 / 5,138 / 103 |
| MLP 교차항 포함 | 74 / 5,341 / 98 | 81 / 5,277 / 112 |
| MLP 교차항 제외 | 86 / 5,332 / 104 | 82 / 5,357 / 103 |
| Value 교차항 포함 | 88 / 5,328 / 112 | 84 / 5,255 / 109 |
| Value 교차항 제외 | 82 / 5,391 / 100 | 77 / 5,293 / 106 |
| 보호 없음 | 78 / 5,179 / 109 | 81 / 5,233 / 111 |
| 문항 차이 보호 | 84 / 5,326 / 110 | 81 / 5,520 / 101 |
| 상수 보정 | 79 / 5,488 / 96 | 83 / 5,377 / 110 |
| 출력 좌표 섞기 | 80 / 5,329 / 103 | 85 / 5,065 / 110 |

**한 분기만 바꿨을 때.** QF에서 Gate만 바꾸면 84개, Up만 바꾸면 83개를 맞혔다. 교차항을 뺀 86개와의 차이는 각각 2개, 3개다. SF의 Up 단독도 86개를 맞혔지만, 이전 기록에 없는 72문항에서는 38개로 원래 SFT의 39개를 넘지 못했다. ‘교차항을 빼야만 개선된다’는 설명을 지지하기 어렵다.

**MLP 전체.** 교차항을 제외한 효과의 학습 조건 간 차이는 정답률 +6.55%p로, 56개 상황 단위로 계산한 95% 구간은 +0.60~+12.50%p다. 초기 24문항에서 보였던 SF 정답 감소는 전체에서 이어지지 않았다.

**계산 단계.** QF에서 교차항을 빼면 첫째 목표는 436토큰 짧아지고 셋째는 540토큰 길어졌다. 하지만 셋째의 완결은 5개 줄었다. [같은 지문에서 계산 단계를 바꾼 실험](../experiments/2026-12-22-c-mlp-interaction.html#matched-trio)에서 긴 출력이 이 결과에 얼마나 기여했는지 비교했다.

**다음 층 Value.** QF에서 교차항 제외로 생긴 정답 수 변화는 MLP에서 +12개, Value만 바꿨을 때 −6개다. 전체 MLP 출력을 바꿀 때의 효과를 이 경로 하나로 설명하기 어렵다.

**문항 차이 보호.** 보호 조건과 출력 좌표를 섞은 대조의 정답 수 차이는 각각 +4개와 −4개다. 두 학습 조건에 공통인 효과는 확인하지 못했다. 여러 조건 가운데 가장 높게 나온 한 값은 별도 검증이 필요하다.

[교차항 비교의 불확실성과 완결 분석](../experiments/2026-12-22-c-mlp-interaction.html#evidence) · [앞선 두 실험에서 보지 못한 72문항](../experiments/2026-12-22-c-mlp-interaction.html#less-exposed)

<h3 id="priorities">연구 가능성 순위</h3>

<!-- idea-priorities: QFFT -->

[연구 개요의 평가 기준과 기존 결과](qfft-adaptive-reasoning.html#priorities) · [후보별 방법론 예시](qfft-adaptive-reasoning.html#idea-candidates)

<h2 id="discussion">6. 논의와 다음 검증</h2>

### 현재 결과가 지지하는 범위

개발 24문항에서 문항 차이를 보호하면 보호하지 않은 조건보다 QF-free에서 5개, SF-free에서 3개 더 맞혔다. 후속 평가에서는 같은 이득이 두 조건 모두에서 이어지지 않았다. MLP, Value 전달, 문항 차이 보호를 각각 판정한 뒤 결합 여부를 정한다.

### 어떤 결과가 나와야 방법론으로 채택할 수 있을까?

- **재현성** — 다른 상황과 생성 시드에서 제공 모델에 따라 효과가 뒤바뀌는지 먼저 확인한다. 학습 시드와 학습 자료를 바꾼 비교도 필요하다.
- **효율** — 같은 평균 토큰 예산에서 정답률을 비교하고, 비슷한 정답률에서 비용과 실제 지연 시간을 비교한다. 현재의 진단 코드는 추가 연산을 사용한다.
- **적응성** — 같은 풀이 상태에서 곧바로 답하게 한 경우와 더 계산하게 한 경우를 별도 반복으로 비교한다. 추가 계산으로 실제 정답이 늘어나는 문항의 이득이 개입 후에도 유지되는지 본다.

현재 검증은 같은 기반 모델에서 이루어졌다. [Llama 3](https://github.com/meta-llama/llama3/blob/main/llama/model.py)와 [Mistral](https://github.com/mistralai/mistral-inference/blob/main/src/mistral_inference/transformer_layers.py)에서도 곱셈형 MLP를 분해하는 발상은 적용할 수 있다. 층 위치와 편집 방향, 캐시 구현은 각 모델에 맞게 다시 검증해야 한다. S1.1으로 학습 자료를 바꾸는 실험과 기반 아키텍처를 바꾸는 실험은 구분한다.

### 선행연구와의 관계

기존 연구는 학습 형식에 따른 추론 변화, 가중치 편집을 통한 길이 제어, 가중치에서 읽은 층 사이의 연결을 이미 다뤘다. 여기서 남은 질문은 **서로 다른 학습 조건에서 나타난 변화가 같은 내부 연산을 통해 유용한 계산을 보존하는가**이다. 그 질문에 답하려면 내부 신호의 유사도, 직접 개입, 독립 문항의 정답 전환을 함께 확인해야 한다.

<h2 id="references">참고문헌과 관련 기록</h2>

1. [QFFT, Question-Free Fine-Tuning for Adaptive Reasoning](https://arxiv.org/abs/2506.12860) — 학습에서 질문을 제거하는 접근.
2. [GLU Variants Improve Transformer](https://arxiv.org/abs/2002.05202) — SwiGLU를 포함하는 곱셈형 연산.
3. [Probing Reasoning Length Control in Language Models via Neurons](https://aclanthology.org/2026.findings-aacl.244/) — MLP 뉴런과 추론 길이의 관계.
4. [Steer2Edit](https://arxiv.org/abs/2602.09870) 및 [StratEdit](https://arxiv.org/abs/2612.04220) — 활성 방향을 이용한 가중치 편집과 추론 비용 조절.
5. [The Communication Map of a Transformer](https://arxiv.org/abs/2608.22007) — 가중치로 측정한 구성 요소 간 연결.
6. [AlphaEdit](https://arxiv.org/abs/2410.02355) — 보존할 방향을 제약으로 사용하는 편집.
7. [To Think or Not to Think](https://arxiv.org/abs/2609.29664) 및 [Kerf](https://arxiv.org/abs/2612.19764) — 추가 추론의 이득과 같은 상태에서 분기한 평가.

<div class="qp-link"><small>앞선 실험 읽기</small><a href="qfft-adaptive-reasoning.html#cue-result">CueUnbind의 가중치 편집 결과로 돌아가기 <span aria-hidden="true">↗</span></a><p><a href="../experiments/2026-11-25-b-where-adaptivity-comes-from.html">기존 실험의 설계와 전체 결과</a></p></div>
