---
title: CueRevert, 학습 전 모델과 갈리는 자리를 되돌려 본 시험
project: QFFT · 방법론
order: 1
status: 채택하지 않음
summary: 긴 풀이를 학습한 모델을 문장이 시작되는 자리에서 학습 전 쪽으로 되돌려 보았다. 토큰은 줄었지만 쉬운 문제와 어려운 문제를 같은 세기로 줄여 정답률을 올리지 못했다. 긴 추론이 필요한 곳은 길게 남기고 정답률과 토큰을 함께 개선한다는 목표에 맞지 않아 채택하지 않았다. 방법과 결과, 알게 된 점을 기록으로 남긴다.
published: true
---

<div class="qp-note"><strong>시험 기록 · 2026년 12월 30일 · 채택하지 않음</strong><a href="qfft-adaptive-reasoning.html">QFFT 연구 개요로 돌아가기</a></div>

<h2 id="verdict">이 방법을 채택하지 않은 까닭</h2>

**목표는 학습 전으로 돌아가는 것이 아니다.** 긴 추론이 필요한 문제와 자리는 길게 남기고 짧아도 되는 곳은 짧게 풀어, **정답률을 올리면서 토큰을 줄이는 것**이 목표다. 풀이가 짧아져 정답률이 떨어지면 목표에서 벗어난다.

CueRevert는 모든 문제를 같은 세기로 되돌린다. 그래서 토큰은 줄었지만 정답률은 오르지 않았고, 세게 되돌리면 어려운 문항부터 틀렸다. 아래 표는 벤치마크에 없는 MATH 771문항을 네 번씩 푼 결과다. 칸은 정답률 / 평균 토큰이고, Level 5가 가장 어려운 402문항이다.

| LIMO로 학습한 모델 | Level 1~4 | Level 5 | 전체 |
|---|---:|---:|---:|
| 학습 전 모델 | 89.7% / 452 | 52.9% / 831 | 70.5% / 649 |
| 표준 SFT | 90.9% / 3,267 | 64.0% / 10,022 | 76.9% / 6,789 |
| QFFT | 91.1% / 1,846 | 65.4% / 7,983 | 77.7% / 5,046 |
| QFFT + CueRevert, 4분의 1 | 91.9% / 1,396 | 63.6% / 6,594 | 77.1% / 4,106 |
| QFFT + CueRevert, 절반 | 91.1% / 1,102 | 61.8% / 5,018 | 75.8% / 3,144 |

| S1.1로 학습한 모델 | Level 1~4 | Level 5 | 전체 |
|---|---:|---:|---:|
| 표준 SFT | 생성 중 | 생성 중 | 생성 중 |
| QFFT | 91.3% / 1,032 | 63.3% / 5,407 | 76.7% / 3,313 |
| QFFT + CueRevert, 4분의 1 | 91.9% / 938 | 64.1% / 4,297 | 77.4% / 2,690 |
| QFFT + CueRevert, 절반 | 91.3% / 731 | 60.5% / 3,056 | 75.2% / 1,943 |

<div class="qp-example"><small>필요한 재검토까지 사라진 예 · MATH Level 5 · QFFT (S1.1)</small><p><strong>문제.</strong> 1,000달러를 연 7.5%, 분기 복리로 2년 맡기면 얼마가 되는가? 가장 가까운 달러로 답한다(정답 1160).</p><p><strong>고치기 전.</strong> 네 번 가운데 세 번은 500~600토큰에서 끝나 틀렸다. 한 번만 1158이라고 적은 뒤 1.01875를 여덟 번 곱하는 계산을 하나씩 다시 해서, 2,441토큰으로 1160을 맞혔다.</p><p><strong>절반을 되돌린 뒤.</strong> 네 번 모두 약 500토큰에서 1158로 끝나 틀렸다.</p></div>

그림 1의 재검토는 같은 계산의 되풀이여서 없어도 됐다. 위 문제의 재검토는 틀린 답을 고쳤다. **CueRevert는 이 둘을 구분하지 못한다.** 앞으로는 비교 기준으로만 쓰고, 긴 추론이 필요한 문제와 자리를 가려내는 방법을 찾는다. 아래에는 무엇을 시험했고 무엇을 알게 됐는지 남긴다.

## 답을 구하고도 계속 확인하는 모델

긴 풀이(Long CoT)를 학습한 모델은 쉬운 문제에서도 답을 구한 뒤 같은 계산을 되풀이한다. 그림 1은 ELEVEN의 여섯 글자를 배열하는 경우의 수를 물었을 때 QFFT가 쓴 답이다. QFFT는 질문과 시스템 지시를 빼고 풀이만 학습한 모델이다.

<figure class="qd-fig" id="fig-example">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/example.svg" target="_blank" rel="noopener" aria-label="고치기 전 답은 781토큰으로 120을 구한 뒤 네 번 다시 확인하고, 고친 뒤 답은 437토큰으로 120을 구한 뒤 바로 끝난다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/example.svg" width="760" height="620" alt="고치기 전 답은 781토큰으로 120을 구한 뒤 네 번 다시 확인하고, 고친 뒤 답은 437토큰으로 120을 구한 뒤 바로 끝난다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/example.svg" width="760" height="620" alt=""></span></a>
<figcaption><strong>그림 1. 같은 문제에 대한 두 답.</strong> 막대의 숫자는 토큰 수다. 처음 401토큰은 글자까지 같고 120을 구한 뒤에 갈라진다. 고친 답은 21번 층에서 차이의 절반을 되돌린 모델이 썼다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/example.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

이런 재검토를 줄이려고, 추가 학습 없이 가중치 한 곳을 고쳐 오른쪽처럼 답하게 했다.

1. **같은 글을 두 모델에 읽힌다.** 고칠 모델과 학습 전 모델이다.
2. **문장이 시작되는 자리에서 둘이 얼마나 벌어졌는지 잰다.** 재검토는 문장의 첫 단어에서 시작된다.
3. **그 차이를 되돌리는 행렬 하나를 한 번에 계산한다.** 고치는 곳은 MLP의 출력 행렬이다.

단어 목록과 정답은 쓰지 않으며, 계산에 쓰는 문항은 128개다.

<nav class="qp-nav" aria-label="이 글의 목차"><a href="#verdict">채택하지 않은 까닭</a><a href="#change">1 바뀐 점</a><a href="#where">2 갈리는 자리</a><a href="#method">3 방법</a><a href="#results">4 결과</a><a href="#failed">5 버린 생각</a><a href="#related">6 선행연구</a><a href="#name">7 이름</a><a href="#limits">8 한계</a><a href="#data">9 데이터와 설정</a><a href="#next">10 다음 방향</a></nav>

<h2 id="change">1. 이전 방법에서 무엇이 바뀌었는가</h2>

<figure class="qd-fig" id="fig-oldnew">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/oldnew.svg" target="_blank" rel="noopener" aria-label="이전 방법은 I/we로 헤드 20개, Okay/To로 뉴런 64개를 골랐고, 새 방법은 같은 글을 두 모델에 읽혀 MLP 출력 행렬 하나를 고친다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/oldnew.svg" width="760" height="440" alt="이전 방법은 I/we로 헤드 20개, Okay/To로 뉴런 64개를 골랐고, 새 방법은 같은 글을 두 모델에 읽혀 MLP 출력 행렬 하나를 고친다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/oldnew.svg" width="760" height="440" alt=""></span></a>
<figcaption><strong>그림 2. 이전 방법과 새 방법의 구성.</strong> 왼쪽은 단서마다 기준과 부품을 따로 찾고, 오른쪽은 한 가지 계산으로 끝난다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/oldnew.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

이전 방법 [CueUnbind](qfft-adaptive-reasoning.html#cue-result)는 시스템 지시에는 I/we, 답의 첫 단어에는 Okay/To라는 단어 쌍을 사람이 정했다. 그런 다음 헤드 20개와 뉴런 64개를 따로 골라 고쳤다. 여기에는 세 가지 문제가 있었다.

- **모델이 바뀌면 단어부터 다시 찾아야 한다.** GPT-OSS는 Okay나 I로 시작하지 않는다.
- **단서가 늘 때마다 고칠 부품도 다시 찾아야 한다.** 왜 어떤 단서는 헤드이고 어떤 단서는 MLP인지 한 가지 이유로 설명할 수 없었다.
- **QFFT는 거의 짧아지지 않았다.** QFFT는 이미 To와 we로 시작하므로 고칠 것이 없었다.

<figure class="qd-fig" id="fig-oldresult">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/oldresult.svg" target="_blank" rel="noopener" aria-label="SFT는 LIMO 4,573에서 2,184토큰, S1.1 4,836에서 1,996토큰으로 줄었지만 QFFT는 2,939에서 2,665, 1,911에서 1,873으로 거의 그대로다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/oldresult.svg" width="760" height="370" alt="SFT는 LIMO 4,573에서 2,184토큰, S1.1 4,836에서 1,996토큰으로 줄었지만 QFFT는 2,939에서 2,665, 1,911에서 1,873으로 거의 그대로다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/oldresult.svg" width="760" height="370" alt=""></span></a>
<figcaption><strong>그림 3. 이전 방법의 결과.</strong> 여섯 벤치마크 2,191문항을 16회 생성한 평균이다. 회색이 고치기 전, 빨간색이 고친 뒤다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/oldresult.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

| | 이전 방법 (CueUnbind) | 새 방법 (CueRevert) |
|---|---|---|
| 찾는 기준 | 사람이 고른 단어 쌍 | 학습 전 모델과 다음 단어 예측이 다른 정도 |
| 고치는 곳 | 어텐션 헤드 20개, MLP 뉴런 64개 | MLP 출력 행렬 하나 |
| 겨냥한 자리 | 시스템 지시, 답의 시작 | 답의 시작, 첫 문장, 뒤 문장의 시작 |
| 계산에 쓴 문항 | MATH 12,000개 | MATH 128개 |

<h2 id="where">2. 두 모델은 어디에서 갈리는가</h2>

### 2.1 앞의 글이 같아도 다음 단어가 갈린다

그림 1에서 120을 막 구한 자리를 보자. 두 모델에 글자까지 같은 앞부분을 읽히고 다음 단어를 묻는다.

<figure class="qd-fig" id="fig-nextword">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/nextword.svg" target="_blank" rel="noopener" aria-label="고칠 모델은 But 77%, 학습 전 모델은 답을 상자에 적는 \boxed 76%다. 고친 모델은 \boxed 46%, Thus 30%다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/nextword.svg" width="760" height="464" alt="고칠 모델은 But 77%, 학습 전 모델은 답을 상자에 적는 \boxed 76%다. 고친 모델은 \boxed 46%, Thus 30%로 여기서 끝낸다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/nextword.svg" width="760" height="464" alt=""></span></a>
<figcaption><strong>그림 4. 답을 구한 직후의 다음 단어.</strong> 막대는 그 단어가 나올 확률이다. 오른쪽은 고친 모델에 같은 글을 읽힌 결과다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/nextword.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

QFFT는 But을, 학습 전 모델은 답을 상자에 적는 `\boxed`를 가장 유력하게 본다. But이 나오면 재검토 문장이 이어지고, `\boxed`가 나오면 답을 적고 끝낸다. 재검토를 할지는 이 단어 하나에서 갈린다. 앞의 글이 같으므로 이 차이는 학습이 만든 것이다.

**학습 전과 다르다고 모두 없애야 하는 것은 아니다.** 이 문제에서는 But 뒤의 재검토가 같은 계산을 되풀이했을 뿐이다. 그러나 [위의 복리 문제](#verdict)에서는 답을 적은 뒤에 다시 한 계산이 틀린 답을 고쳤다. 두 모델이 갈린다는 사실만으로는 어느 쪽인지 알 수 없다. CueRevert는 이런 자리를 모두 같은 정도로 되돌렸고, 그것이 이 방법의 한계다.

같은 답의 문장을 처음부터 끝까지 따라가면 다음과 같다.

<figure class="qd-fig" id="fig-sentences">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/sentences.svg" target="_blank" rel="noopener" aria-label="답을 구하기 전에는 같은 단어를 고르는 문장이 섞여 있고, 답을 구한 뒤에는 모든 문장에서 두 모델의 단어가 다르다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/sentences.svg" width="760" height="500" alt="답을 구하기 전에는 같은 단어를 고르는 문장이 섞여 있고, 답을 구한 뒤에는 모든 문장에서 두 모델의 단어가 다르다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/sentences.svg" width="760" height="500" alt=""></span></a>
<figcaption><strong>그림 5. 한 답의 문장마다 갈리는 정도.</strong> 두 모델이 각 문장의 첫 단어로 가장 유력하게 본 것을 나란히 적었다. 빨간 줄은 두 단어가 다른 문장이다. KL은 두 확률 분포가 다른 정도이며 같으면 0이다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/sentences.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

But과 Alternatively는 사람이 찾아 넣은 단어가 아니다. 두 모델이 갈린 자리를 세었더니 나왔다.

### 2.2 토큰 하나당 차이는 문장의 시작에서 크다

<figure class="qd-fig" id="fig-where">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/where.svg" target="_blank" rel="noopener" aria-label="SFT는 답의 시작 15.21, 첫 문장 2.98, 뒤 문장의 시작 4.77, 문장 안 1.94이고, QFFT는 0.09, 0.22, 3.86, 0.85다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/where.svg" width="760" height="372" alt="SFT는 답의 시작 15.21, 첫 문장 2.98, 뒤 문장의 시작 4.77, 문장 안 1.94이고, QFFT는 0.09, 0.22, 3.86, 0.85다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/where.svg" width="760" height="372" alt=""></span></a>
<figcaption><strong>그림 6. 자리별로 갈리는 정도.</strong> 행렬을 구할 때 쓰지 않은 32문항에서, 고칠 모델이 쓴 풀이를 두 모델이 읽었다. 토큰 하나당 KL의 평균이다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/where.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

SFT는 답의 시작부터 학습 전 모델과 다르다. QFFT는 답의 시작이 이미 같고, 뒤 문장의 시작에서만 크게 갈린다. **이전 방법이 QFFT에 듣지 않은 까닭이 여기에 있다.** 답의 시작을 고치는 방법이었는데, QFFT에 남은 차이는 뒤 문장의 시작에 있었다.

그래서 답의 시작, 첫 문장, 뒤 문장의 시작을 **단서 자리**라고 부르고 이 자리만 고친다. 문장은 마침표, 물음표, 쌍점, 줄바꿈으로 나눈다.

### 2.3 단어는 모델마다 다르고 자리는 같다

두 모델이 가장 유력하게 본 단어가 달랐던 짝을 많이 나온 순서로 적었다. 앞이 고칠 모델, 뒤가 기준 모델이다.

| 고칠 모델 | 답의 시작 | 첫 문장 | 뒤 문장의 시작 |
|---|---|---|---|
| SFT (LIMO) | Okay / To | I / we | Wait / So, Therefore / So, But / So |
| QFFT (LIMO) | 거의 같음 | can / will | Wait / So, Therefore / So, Wait / Therefore |
| QFFT (S1.1) | 거의 같음 | 거의 같음 | Wait / Therefore, Wait / So, But / Therefore |
| GPT-OSS-20B | We / Compute | need / have | But / Thus, But / Let's, But / So |

손으로 찾았던 Okay/To와 I/we가 SFT에서 다시 나왔다. 계열이 다른 GPT-OSS에서는 다른 단어가 나왔고, I에 해당하는 짝은 없었다. 공통인 것은 단어보다 자리다.

<h2 id="method">3. 방법</h2>

### 3.1 헤드나 뉴런을 고르지 않는 까닭

<figure class="qd-fig" id="fig-stream">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/stream.svg" target="_blank" rel="noopener" aria-label="이전 방법의 부품 9%, 가장 센 부품 34%, 모든 헤드 37%, 모든 MLP 뉴런 71%, 합쳐진 상태 전체 84%다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/stream.svg" width="760" height="492" alt="이전 방법의 부품 9%, 가장 센 부품 34%, 모든 헤드 37%, 모든 MLP 뉴런 71%, 합쳐진 상태 전체 84%다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/stream.svg" width="760" height="492" alt=""></span></a>
<figcaption><strong>그림 7. 부품과 합쳐진 상태.</strong> 오른쪽은 QFFT (LIMO)에서 그 부품만 학습 전 모델의 값으로 바꿨을 때 문장 시작의 차이가 없어진 비율이다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/stream.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

헤드와 MLP는 하나의 내부 상태에 값을 더하고, 다음 단어는 그 합으로 정해진다. 학습이 만든 차이는 여러 부품에 퍼져 있었다. 이전 방법의 헤드 20개와 뉴런 64개를 학습 전 값으로 바꾸면 문장 시작의 차이가 9%만 없어졌고, 가장 큰 부품으로 다시 골라도 34%였다. 그래서 부품을 고르는 대신 **합쳐진 상태**를 학습 전 모델과 견준다.

### 3.2 자리마다 목표를 적고 행렬 하나를 구한다

<figure class="qd-fig" id="fig-matrix">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/matrix.svg" target="_blank" rel="noopener" aria-label="질문을 다 읽은 자리와 첫 문장은 차이의 전부, 계산하는 중간은 0, 문장이 끝난 자리는 차이의 일부를 목표로 적고 선형 회귀로 행렬을 구한다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/matrix.svg" width="760" height="460" alt="질문을 다 읽은 자리와 첫 문장은 차이의 전부, 계산하는 중간은 0, 문장이 끝난 자리는 차이의 일부를 목표로 적고 선형 회귀로 행렬을 구한다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/matrix.svg" width="760" height="460" alt=""></span></a>
<figcaption><strong>그림 8. 목표와 계산.</strong> 왼쪽의 빨간 칸이 바꿀 자리다. 옅은 칸은 차이의 일부만 목표로 적는다. 오른쪽은 그 목표에 가장 가까운 행렬을 구하는 식이다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/matrix.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

128문항마다 학습 전 모델이 쓴 풀이 두 개와 고칠 모델이 쓴 풀이 하나를 준비해 두 모델에 똑같이 읽힌다. 새로 쓰게 하지는 않는다. 단서 자리에서는 두 상태의 차이를, 나머지 자리에서는 0을 목표로 적는다.

<div class="qp-eq"><span>D = 학습 전 모델의 상태 − 고칠 모델의 상태　(단서 자리가 아니면 0)</span><strong>W′ = W + D A<sup>⊤</sup> (A A<sup>⊤</sup> + λI)<sup>−1</sup></strong><small>A는 토큰마다 W가 읽는 입력이다. λ는 변화가 지나치게 커지지 않게 막는 상수다.</small></div>

이 식은 선형 회귀(ridge regression)의 해여서 한 번 풀면 끝난다. 풀이를 미리 만들어 두면, 두 모델이 글을 읽고 행렬을 구하는 데 GPU 한 장으로 5분이 걸리지 않았다. 식 자체는 이미 알려진 것이고 목표 D를 정하는 방식이 이 방법의 내용이다.

나머지 자리를 0으로 두는 까닭은 계산 능력을 지키기 위해서다. 모든 토큰을 학습 전 쪽으로 되돌리면 QFFT (LIMO)의 정답률이 MATH 500문항에서 88.0%에서 84.0%로 떨어졌다.

### 3.3 어느 층을 고치는가

<figure class="qd-fig" id="fig-layer">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/layer.svg" target="_blank" rel="noopener" aria-label="14번 층 9%, 18번 층 19%, 21번 층 29%, 24번 층 30%, 27번 층 29%다. 고치는 곳은 뉴런의 출력을 내부 상태로 옮기는 행렬이다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/layer.svg" width="760" height="440" alt="14번 층 9%, 18번 층 19%, 21번 층 29%, 24번 층 30%, 27번 층 29%다. 고치는 곳은 뉴런의 출력을 내부 상태로 옮기는 행렬이다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/layer.svg" width="760" height="440" alt=""></span></a>
<figcaption><strong>그림 9. 고치는 층과 행렬.</strong> 왼쪽은 층마다 따로 행렬을 구해 단서 자리의 차이가 없어진 비율을 잰 것이다. 21번 층부터 비슷하다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/layer.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

96문항으로 행렬을 구하고 남긴 32문항에서 차이가 얼마나 없어지는지 쟀다. 28개 층인 Qwen2.5-7B 계열에서는 깊이의 3/4 지점인 21번 층부터 효과가 커지고 그 뒤는 비슷했다. 층 번호는 0부터 센다. 처음에는 모델마다 값이 가장 큰 층을 자동으로 골랐는데, QFFT (LIMO)에서 뽑힌 24번 층은 어려운 문항의 정답률이 21번 층보다 낮았다([4.1](#strength)). 그래서 긴 풀이를 따로 학습한 모델에는 모두 3/4 지점을 쓰는 방안을 확인하고 있다.

**모든 모델에 맞는 층은 아직 찾지 못했다.** 기반 모델과 GPT-OSS는 5/8 지점이 가장 좋았고 3/4에서는 효과가 4분의 1에서 3분의 1가량 작았다. 다섯 모델의 값은 [12월 30일 결과 기록](../experiments/2026-12-30-a-cue-revert-results.html#depth)에 있다.

### 3.4 얼마나 되돌리는가

답의 시작과 첫 문장은 차이를 전부 되돌린다. 뒤 문장의 시작은 **일부만** 되돌린다. 여기까지 전부 되돌리면 QFFT (LIMO)의 정답률이 MATH 500문항에서 88.0%에서 85.5%로 떨어졌다. 재검토 가운데 필요한 것도 있다는 뜻이다.

차이의 4분의 1, 절반, 그리고 모델이 여러 번 풀었을 때 답이 일치하는 정도에 맞춘 값을 견주었다. 고르는 규칙은 결과를 보기 전에 적어 두었다. 두 QFFT 모델에서 정답률 손실의 평균이 1%p를 넘지 않는 값 가운데 토큰이 가장 적은 것을 쓰고, 모든 모델에 같은 값을 쓴다. 이 규칙으로 **4분의 1**이 골라졌다. 다만 이 규칙은 정답률을 지키는 데 맞춘 것이다. 정답률을 올린다는 목표에는 맞지 않는 기준이었다.

### 3.5 고친 모델은 무엇이 달라지는가

<figure class="qd-fig" id="fig-after">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/after.svg" target="_blank" rel="noopener" aria-label="망설임이 0.2보다 작은 자리는 첫 단어가 거의 바뀌지 않고 1 이상인 자리는 40%가 바뀐다. Wait은 7.6%에서 5.6%로 줄고 So는 8.0%에서 9.7%로 는다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/after.svg" width="760" height="434" alt="망설임이 0.2보다 작은 자리는 첫 단어가 거의 바뀌지 않고 1 이상인 자리는 40%가 바뀐다. Wait은 7.6%에서 5.6%로 줄고 So는 8.0%에서 9.7%로 는다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/after.svg" width="760" height="434" alt=""></span></a>
<figcaption><strong>그림 10. 절반을 되돌린 모델에서 달라지는 것.</strong> 계산에 쓴 128문항에서 QFFT (LIMO)가 쓴 풀이를 고치기 전과 뒤의 모델이 읽었다. 엔트로피는 다음 단어를 정할 때 망설이는 정도이며, 한 단어를 확신하면 0이다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/after.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

확신하던 자리는 그대로 두고 망설이던 자리만 기운다. 재검토를 시작하는 단어의 확률은 내려가고 결론을 내는 단어의 확률은 올라간다. 한 자리의 변화는 단어마다 0.6~2.0%p로 작지만, 답 하나에 문장이 수십 개씩 이어지므로 전체 길이가 달라진다.

설계를 하나씩 바꿔 단서 자리의 차이가 얼마나 없어지는지도 비교했다. QFFT (LIMO)의 24번 층에서 절반을 되돌리고 잰 값이다.

| 바꾼 조건 | 단서 자리의 차이가 없어진 비율 |
|---|---:|
| **단서 자리만 되돌림 (채택)** | **30%** |
| 모든 토큰을 되돌림 | 31% |
| 단서가 아닌 자리만 되돌림 | 1% |
| MLP 대신 어텐션 출력 행렬을 고침 | 21% |
| 128문항 대신 32문항만 사용 | 28% |

<h2 id="results">4. 결과</h2>

<h3 id="strength">4.1 되돌리는 정도와 층</h3>

벤치마크에 없는 MATH 771문항을 네 번씩 풀었다. 칸은 정답률 / 평균 토큰이다. Level 5는 이 가운데 가장 어려운 402문항이다.

| QFFT (LIMO) | 771문항 | Level 5 |
|---|---:|---:|
| 비교: 표준 SFT (LIMO) | 76.9% / 6,789 | 64.0% / 10,022 |
| 고치기 전 | 77.7% / 5,046 | 65.4% / 7,983 |
| **24번 층, 4분의 1** | **77.1% / 4,106** | **63.6% / 6,594** |
| 24번 층, 절반 | 75.8% / 3,144 | 61.8% / 5,018 |
| 21번 층, 절반 | 77.4% / 3,083 | 65.1% / 4,893 |
| 21번 층, 답이 일치하는 정도 | 77.5% / 4,052 | 65.3% / 6,484 |

| QFFT (S1.1) | 771문항 | Level 5 |
|---|---:|---:|
| 고치기 전 | 76.7% / 3,313 | 63.3% / 5,407 |
| **21번 층, 4분의 1** | **77.4% / 2,690** | **64.1% / 4,297** |
| 21번 층, 절반 | 75.2% / 1,943 | 60.5% / 3,056 |
| 21번 층, 답이 일치하는 정도 | 77.0% / 2,882 | 63.7% / 4,618 |

굵은 줄이 규칙으로 고른 값이다. 4분의 1에서 정답률의 변화는 LIMO −0.5%p [−1.8, +0.7], S1.1 +0.7%p [−0.5, +1.9]였다. 절반에서는 LIMO −1.8%p [−3.1, −0.5], S1.1 −1.5%p [−2.7, −0.2]로 낮아졌다. 대괄호는 문항을 다시 뽑아 구한 95% 구간이다. 4분의 1에서도 LIMO의 Level 5는 −1.7%p [−3.8, +0.3] 낮은 쪽이었다. S1.1의 Level 5는 +0.8%p [−1.1, +2.9]다.

LIMO 모델은 21번 층에서 고치면 절반을 되돌려도 정답률이 거의 같았다(−0.2%p [−1.5, +1.1]). 정답률이 오르지는 않았으므로 결론은 같다. 층에 따른 차이가 우연인지는 더 확인하지 않았다.

### 4.2 여섯 벤치마크

<figure class="qd-fig" id="fig-newresult">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/newresult.svg" target="_blank" rel="noopener" aria-label="QFFT (LIMO)는 2,922에서 1,719토큰, QFFT (S1.1)는 1,941에서 1,077토큰이 됐다. 경시 문항의 정답률은 33.0%에서 30.2%, 34.0%에서 29.0%로 낮아졌다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/newresult.svg" width="760" height="370" alt="QFFT (LIMO)는 2,922에서 1,719토큰, QFFT (S1.1)는 1,941에서 1,077토큰이 됐다. 경시 문항의 정답률은 33.0%에서 30.2%, 34.0%에서 29.0%로 낮아졌다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/newresult.svg" width="760" height="370" alt=""></span></a>
<figcaption><strong>그림 11. 여섯 벤치마크의 결과.</strong> 절반을 되돌린 판을 한 번 생성했다. 경시 문항 가운데 QFFT (LIMO)만 4회 평균이다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/newresult.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

되돌리는 정도를 정하기 전에 **절반**으로 한 번 생성한 결과다. 방법을 채택하지 않았으므로 고른 값으로는 생성하지 않는다. 칸은 정답률 / 평균 토큰이다.

| | 표준 SFT | QFFT | QFFT + CueRevert, 절반 |
|---|---:|---:|---:|
| LIMO, 2,191문항 | 79.8% / 4,567 | 79.8% / 2,922 | 79.4% / 1,719 |
| LIMO, 경시 100문항 | 34.5% / 18,022 | 33.0% / 16,133 | 30.2% / 10,512 |
| S1.1, 2,191문항 | 80.9% / 4,836 | 80.2% / 1,941 | 80.0% / 1,077 |
| S1.1, 경시 100문항 | 34.3% / 17,941 | 34.0% / 11,805 | 29.0% / 5,459 |

GSM8K, MATH500, AIME25, AIME24, AMC, Minerva의 2,191문항을 합친 값이다. 경시 문항은 AIME25, AIME24, AMC다. 표준 SFT와 QFFT는 4회 평균이고, 고친 뒤는 1회다(LIMO의 경시 문항만 4회 평균). 표준 SFT (LIMO)에 직접 적용하면 전체는 79.5% / 2,378, 경시 문항은 34.5%에서 29.0%가 됐다. 전체 정답률은 거의 같지만 **경시 문항에서는 세 모델 모두 낮아졌다.**

### 4.3 어디에서 줄었는가

<figure class="qd-fig" id="fig-saving">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/saving.svg" target="_blank" rel="noopener" aria-label="QFFT (LIMO)는 첫 결과까지 973에서 717, 그 뒤 1,032에서 372토큰이 됐다. QFFT (S1.1)는 763에서 581, 573에서 234토큰이 됐다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/saving.svg" width="760" height="374" alt="QFFT (LIMO)는 첫 결과까지 973에서 717, 그 뒤 1,032에서 372토큰이 됐다. QFFT (S1.1)는 763에서 581, 573에서 234토큰이 됐다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/saving.svg" width="760" height="374" alt=""></span></a>
<figcaption><strong>그림 12. 처음 결과를 내기 전과 뒤의 토큰.</strong> 첫 결과는 풀이에서 최종 답을 처음으로 적은 곳이다. 최종 답이 숫자인 답만 골라 비교했다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/saving.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

줄어든 토큰의 65~72%는 처음 결과를 낸 뒤의 재검토였다. 결과를 내기 전의 풀이도 함께 짧아졌다.

### 4.4 다른 모델

| 모델 | 어떤 모델인가 | 지금까지 확인한 것 |
|---|---|---|
| Qwen2.5-7B-Instruct | 긴 풀이를 학습하지 않은 모델 | 줄일 것이 거의 없다. ‘최대한 짧게’라고 지시한 자기 자신을 기준으로 절반을 되돌리면 MATH 500문항에서 85.0% / 503토큰이 85.3% / 484토큰이 됐다 |
| GPT-OSS-20B | 다른 계열의 추론 모델 | 짧은 추론 설정(Reasoning: low)을 기준으로 절반을 되돌리면 여섯 벤치마크 1회에서 84.7% / 3,139토큰이 84.6% / 2,018토큰이 됐다 |

GPT-OSS는 학습 전 가중치가 공개되지 않아 같은 모델의 짧은 설정을 기준으로 썼다. MLP가 전문가 여러 개로 나뉘어 있어 다음 층 어텐션의 출력 행렬에 같은 식을 적용했다. 이 모델에는 길이를 조절하는 설정이 이미 있고 중간 설정(medium)은 84.4% / 1,151토큰이다. 그래서 이 결과는 절차가 다른 계열에서도 작동한다는 근거로만 쓴다.

<h2 id="failed">5. 시험하고 버린 생각</h2>

- **재검토가 다음 재검토를 부른다.** 앞서 쓴 재검토 문장을 가리고 다시 물어도 재검토를 시작할 확률은 17.0%에서 15.6~17.5%로 거의 그대로였다(QFFT (LIMO)). 재검토가 많이 쌓인 답은 원래 어려운 문제의 답이었다.
- **맞은 답 뒤의 재검토만 줄인다.** 답이 맞았는지는 고칠 자리의 상태에서 거의 읽히지 않았다. 맞은 결과 뒤와 틀린 결과 뒤가 똑같이 바뀌었다.
- **학습 전 모델에 긴 풀이 습관을 입힌다.** 방향을 거꾸로 해 SFT 쪽으로 밀면 첫 단어가 Okay로 바뀌고 But이 늘지만, MATH 500문항의 정답률은 85.0%에서 84.1%로 오르지 않았다. 행렬 하나로는 두 모델의 차이가 17%만 옮겨져, 습관이 쓸모없다는 증거로 볼 수는 없다.

<h2 id="related">6. 선행연구와 겹치는 부분</h2>

방법을 이루는 부분은 대부분 발표된 적이 있다. 2026년 12월 30일까지 찾은 연구 가운데 가까운 것을 부분별로 적는다.

| 이 방법의 부분 | 이미 발표된 연구 | 다른 점 |
|---|---|---|
| 두 모델의 다음 단어 분포를 같은 글에서 견준다 | [Sparse but Critical](https://arxiv.org/abs/2603.22446), [Reasoning Can Be Restored](https://arxiv.org/abs/2605.16874), [FoReaL-Decoding](https://arxiv.org/abs/2506.06998) | 갈리는 토큰을 답을 쓸 때 바꾼다. 가중치는 고치지 않는다 |
| 두 모델이 문장의 앞부분에서 갈린다 | [FoReaL-Decoding](https://arxiv.org/abs/2506.06998) | 답을 쓸 때마다 두 모델을 함께 실행한다 |
| 같은 글을 두 번 읽은 차이를 회귀로 풀어 가중치에 쓴다 | [BaseRSI](https://arxiv.org/abs/2611.24578), [Distilling Instructions into Weights](https://arxiv.org/abs/2611.11894) | 기준이 지시를 덧붙인 자기 자신이다 |
| 뒤쪽 층의 down_proj를 닫힌 식으로 고치고, 지킬 자료에서는 0으로 둔다 | [FWSP](https://arxiv.org/abs/2611.34612), [LUNAR](https://arxiv.org/abs/2502.07218) | 학습 전 모델을 기준으로 삼지 않는다. LUNAR는 식만 유도하고 실험에서는 행렬을 학습했다 |
| 기준 모델에 같은 글을 읽히고, 글의 경계에서 난 차이를 MLP 출력 행렬 하나에서 되돌린다 | [ConciseQuant](https://arxiv.org/abs/2612.24291) | 기준이 양자화 전 모델이다. 재검토 방향 하나에서 더 기운 만큼만 되돌린다 |
| 두 상태가 갈리는 자리에서만 목표를 주고 나머지 자리는 그대로 둔다 | [Weight-Space Programming Doesn't Replace Thinking](https://arxiv.org/abs/2612.35187) | 목표가 같은 모델의 생각 모드이고, 정답률을 올리려 했다 |
| Wait 계열과 Therefore 계열의 차이를 MLP에 쓴다 | [Exploring Weight-Space Programming](https://arxiv.org/abs/2611.09382) | 단어 목록을 사람이 정한다 |
| 추가 학습 없이 가중치를 고쳐 긴 풀이를 줄인다 | [StratEdit](https://arxiv.org/abs/2612.04220), [Steer2Edit](https://arxiv.org/abs/2602.09870) | 고칠 모델 자신의 풀이에서 방향을 구한다 |
| 짧게 푸는 모델의 가중치로 추론 모델을 줄인다 | [Gold-Switch](https://arxiv.org/abs/2510.06750), [ACM](https://arxiv.org/abs/2505.14009), [S³](https://arxiv.org/abs/2609.37976) | 두 가중치를 섞거나 일부를 빼며, 자리는 구분하지 않는다 |
| 학습 전후를 비교해 Wait을 만드는 부분을 찾는다 | [Transcoder Adapters](https://arxiv.org/abs/2602.20904) | 어댑터를 따로 학습해 분석한다 |

**찾지 못한 것은 이 부분들을 합친 구성이다.** 긴 풀이를 학습한 모델의 학습 전 모델을 기준으로, 단서 자리에서만, 일부만 되돌려 행렬 하나에 쓴 연구는 검색한 범위에서 나오지 않았다. 다만 기준을 양자화 전 모델로 바꾸면 ConciseQuant와 구성이 거의 같다. 조합만으로는 새로움이 약하다. 겹치지 않는 원리를 따로 찾고 있다. 빠뜨린 연구가 있을 수 있어 ‘최초’라고 쓰지 않는다. 이전 방법까지 포함한 전체 목록과 지금 읽을 논문은 [논문 정리](../experiments/2026-12-30-b-methods-and-papers.html)에 있다.

고칠 곳을 MLP의 출력 행렬로 정한 것은 다른 연구의 결과와도 맞는다. [Delivered Sooner](https://arxiv.org/abs/2612.01699)는 모델과 그 모델을 짧게 학습시킨 판 사이에서 가중치를 부분별로 바꿔 끼웠고, 같은 크기로 바꿨을 때 MLP가 어텐션보다 길이를 더 줄였다고 보고했다. 반대되는 증거도 있다. Sparse but Critical은 추론 모델의 일부 토큰을 학습 전 모델의 토큰으로 바꾸면 정답률이 크게 떨어진다고 보고했다. 이 방법에서도 경시 문항의 정답률은 내려갔다.

<h2 id="name">7. 이름을 왜 바꾸는가</h2>

**CueUnbind**는 단서와 긴 풀이의 묶임을 푼다(unbind)는 뜻이었다. 여기서 단서는 시스템 지시와 첫 단어 Okay라는 정해진 문구였다. 새 방법에는 정해진 문구가 없고, 묶임을 푸는 단계도 없다. 단서 자리(cue)의 상태를 학습 전으로 되돌린다(revert). 그래서 **CueRevert**라고 적는다. 12월 30일 검색에서 같은 이름의 방법은 찾지 못했다. 방법을 채택하지 않았으므로 이 이름은 시험 기록에서만 쓴다.

<h2 id="limits">8. 한계</h2>

- **세게 되돌리면 어려운 문항부터 틀린다.** 절반을 되돌린 판은 Level 5와 경시 문항에서 정답률이 낮아졌다. 처음 구한 답이 틀렸을 때 뒤에서 바로잡을 기회가 줄기 때문으로 보인다.
- **필요한 재검토와 불필요한 재검토를 구분하지 못한다.** 문제마다 필요한 만큼 생각하게 한다는 [연구 목표](qfft-adaptive-reasoning.html)에는 아직 닿지 못했다. 채택하지 않은 가장 큰 까닭이다([위의 표와 예](#verdict)).
- **모델마다 다른 규칙이 남아 있다.** 기준으로 삼는 모델, 고칠 층, 되돌리는 정도, 고칠 모델이 쓴 첫 문장을 빼는 것, GPT-OSS의 고칠 행렬이다. 하나로 통일하지 못했다.
- **새로움이 조합에 머문다.** 부분마다 가까운 선행연구가 있다([6](#related)).
- **시험한 모델이 적다.** 지금까지의 결과는 Qwen2.5-7B 계열과 GPT-OSS-20B에서 얻었다. Llama 계열과 강화학습만으로 만든 모델은 시험하지 않았다.
- **벤치마크 결과는 아직 1회 생성이다.** 채택하지 않았으므로 반복해서 재지 않는다.

<h2 id="data">9. 데이터와 설정</h2>

**행렬을 구하는 128문항.** MATH 전체 12,500문항에서 MATH500을 뺀 12,000문항 중 무작위로 뽑았다. 일곱 과목과 다섯 난이도가 모두 들어 있어 풀이의 길이가 고르게 섞인다. 여섯 벤치마크의 2,191문항, 아래의 평가 문항 771개, LIMO 학습 문항 817개와 같은 문항은 없다. S1.1 학습 문항과는 2개가 같다. 정답은 어느 단계에서도 쓰지 않는다.

**되돌리는 정도를 정하는 771문항.** 같은 12,000문항에서 위의 128개와 겹치지 않게 골랐다. 난이도가 섞인 500문항과, 긴 풀이가 필요한 Level 5 문항 271개다. 처음 500문항에도 Level 5가 131개 있어 Level 5는 모두 402개다. 벤치마크를 보고 설정을 고르지 않으려고 따로 두었다. 이 가운데 5개는 LIMO, 7개는 S1.1의 학습 문항과 같다. 고치기 전과 후를 같은 문항에서 비교한다.

| 설정 | 값 |
|---|---|
| 기반 모델 | Qwen2.5-7B-Instruct |
| 읽는 글 | 문항마다 기준 모델의 풀이 2개, 고칠 모델의 풀이 1개 |
| λ | A A<sup>⊤</sup> 대각 평균의 0.1 |
| 남기는 방향 | 16개 |
| 답변 생성 | temperature 0.6, 최대 32,000토큰 |

<h2 id="next">10. 다음 방향</h2>

CueRevert의 층 비교와 16회 생성은 더 하지 않는다. 다음 방법은 세 가지를 모두 만족해야 채택한다. 비교 기준은 늘 표준 SFT와 QFFT의 정답률과 토큰이다.

1. **쉬운 문제.** 두 기준보다 짧고, 정답률은 떨어지지 않는다.
2. **어려운 문제.** 정답률이 두 기준보다 높다. 이를 위해 토큰을 더 써도 된다.
3. **전체.** 정답률은 두 기준보다 높고 토큰은 적다.

LIMO와 S1.1에서 확인한 뒤 Llama와 GPT-OSS-20B에서 같은 규칙으로 확인한다.

<div class="qp-link"><small>12월 30일 · 결과 기록</small><a href="../experiments/2026-12-30-a-cue-revert-results.html">학습 전 모델과 갈리는 자리를 되돌리면 얼마나 줄고 무엇을 잃는가? <span aria-hidden="true">↗</span></a><p>벤치마크별 값, 난이도별 정답률, 모델마다 고쳐지는 층의 깊이를 날짜순으로 적었다.</p></div>

<div class="qp-link"><small>함께 읽기</small><a href="../meetings/2026-12-28-qfft-research-meeting.html">12월 28일 QFFT 연구 회의록 <span aria-hidden="true">↗</span></a><p>이전 방법의 어떤 점이 지적되어 CueRevert를 시험했는지 정리했다. 이전 방법의 편집 위치와 평가는 <a href="qfft-adaptive-reasoning.html#cue-result">QFFT 연구 개요</a>에 있다.</p></div>
