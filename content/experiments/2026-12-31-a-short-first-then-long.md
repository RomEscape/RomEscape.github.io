---
title: 짧은 풀이 두 개의 답이 갈릴 때만 길게 풀면 어떻게 될까?
date: 2026-12-31
project: QFFT
status: 진행 중
summary: 이미 발표된 순서를 우리 모델에 적용해 비교 기준을 만들었다. 학습 전 모델이 짧게 두 번 풀고, 두 답이 다를 때만 긴 풀이를 학습한 모델이 이어 푼다. 여섯 벤치마크에서 정답률은 표준 SFT와 QFFT보다 높았고 토큰은 표준 SFT의 65%(LIMO)와 38%(S1.1)였다. 새 방법이 아니라 앞으로 만들 방법이 넘어야 할 선이다.
published: true
---

<div class="qp-note"><strong>2026년 12월 31일 기록 · 비교 기준</strong><a href="../research/qfft-adaptive-reasoning.html#short-first">연구 전체 보기</a></div>

긴 풀이를 학습한 모델은 쉬운 문제도 길게 풀고, 그러다 틀리기도 한다. 학습 전 모델은 짧게 풀지만 어려운 문제에서 막힌다. 그렇다면 **학습 전 모델이 짧게 두 번 풀어 답이 같으면 거기서 끝내고, 다를 때만 긴 풀이를 학습한 모델이 이어 풀게 하면** 어떨까?

**이 순서는 새 방법이 아니다.** 짧게 먼저 풀고 답이 갈릴 때만 길게 푸는 순서는 [DART](https://arxiv.org/abs/2606.23181)와 [SAND](https://arxiv.org/abs/2612.35187)가, 같은 답이 두 번 나오면 멈추는 규칙은 [F2R](https://arxiv.org/abs/2612.08857)이 이미 발표했다. 이 글은 그 순서를 우리 모델에 적용하면 어디까지 가는지 잰 기록이다. **앞으로 만들 방법은 적어도 이 선을 넘어야 한다.** 모든 결과는 표준 SFT, QFFT와 함께 적었다.

<nav class="qp-nav" aria-label="이 글의 목차"><a href="#rule">규칙</a><a href="#why">둘로 나눈 까닭</a><a href="#result">여섯 벤치마크</a><a href="#level">난이도별 결과</a><a href="#setting">설정을 고른 방법</a><a href="#weak">이 순서로 안 되는 것</a><a href="#related">이미 발표된 연구</a><a href="#next">남은 일</a></nav>

<h2 id="rule">규칙</h2>

1. 학습 전 모델(Qwen2.5-7B-Instruct)이 문제를 두 번 푼다.
2. 두 답이 같으면 그 답을 내고 끝낸다.
3. 다르면 QFFT가 한 번에 하나씩, 최대 세 번 이어 푼다. 지금까지 나온 답 가운데 하나가 다시 나오면 바로 멈추고 그 답을 낸다. 짧은 풀이의 답도 함께 센다.
4. 끝까지 같은 답이 나오지 않으면 마지막으로 끝난 풀이의 답을 낸다.

QFFT는 학습 전 모델에 질문 없이 긴 풀이만 학습시킨 모델이다. 학습 자료가 LIMO인 것과 S1.1인 것을 따로 쓴다. 답은 `\boxed{}` 안의 값을 표기만 맞춰 비교한다. QFFT의 풀이 하나에는 토큰 제한을 두고(LIMO 6,000, S1.1 3,000), 제한 안에 끝나지 않은 풀이의 답은 세지 않는다.

<figure class="qd-fig" id="rule-figure">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-31-short-first/rule.svg" target="_blank" rel="noopener" aria-label="A는 규칙의 흐름이다. 학습 전 모델이 짧게 두 번 풀고, 두 답이 같으면 그 답을 낸다. 다르면 긴 풀이를 학습한 모델이 최대 세 번 풀고, 어느 답이든 두 번 나오면 멈춘다. B는 2,191문항이 끝나는 곳이다. 79%는 짧은 풀이 둘에서, 11%는 긴 풀이에서 끝나고 10%는 끝까지 갈린다. 끝까지 갈린 10%가 토큰의 52~63%를 쓴다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-31-short-first/rule.svg" width="760" height="528" alt="A는 규칙의 흐름이다. 학습 전 모델이 짧게 두 번 풀고, 두 답이 같으면 그 답을 낸다. 다르면 긴 풀이를 학습한 모델이 최대 세 번 풀고, 어느 답이든 두 번 나오면 멈춘다. B는 2,191문항이 끝나는 곳이다. 79%는 짧은 풀이 둘에서, 11%는 긴 풀이에서 끝나고 10%는 끝까지 갈린다. 끝까지 갈린 10%가 토큰의 52~63%를 쓴다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-31-short-first/rule.svg" width="760" height="528" alt=""></span></a>
<figcaption><strong>그림 1. 규칙과, 문항이 끝나는 곳.</strong> B의 ‘정답률’은 그 자리에서 끝난 문항만의 정답률이다. <a href="../uploads/qfft/figures/2026-12-31-short-first/rule.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

실제로 나온 풀이 두 가지를 본다. 숫자는 풀이 하나하나의 토큰이다.

<div class="qp-example"><small>짧은 답 둘이 같아 바로 끝난 문제 · GSM8K</small><p><strong>문제.</strong> 세 사람이 피자를 나눠 먹었다. 베키는 10조각을 먹었고 제이크보다 3조각 많다. 실비아는 제이크의 두 배를 먹었다. 모두 몇 조각을 먹었는가? 피자는 8조각짜리 네 판이고, 정답은 31조각이다.</p><p><strong>풀이.</strong> 학습 전 모델의 두 답이 모두 31조각이어서 709토큰에서 멈췄다. 표준 SFT (S1.1)는 네 번 가운데 두 번을 32조각으로 틀렸다. 31을 구하고도 피자 32조각에 답을 맞춘 것이다.</p></div>

<div class="qp-example"><small>두 답이 갈려 긴 풀이로 넘어간 문제 · GSM8K</small><p><strong>문제.</strong> 영상 구독료가 처음 6개월은 월 8달러, 다음 8개월은 월 12달러, 그 뒤로는 월 14달러다. 2년 동안 내는 돈은 모두 얼마인가? 정답은 284달러다.</p><p><strong>풀이.</strong> 학습 전 모델의 두 답이 256달러와 284달러로 갈렸다. QFFT (S1.1)가 이어 풀어 284달러를 냈고, 같은 답이 두 번 나와 850토큰에서 멈췄다. 표준 SFT (S1.1)는 네 번 모두 맞혔고 평균 3,427토큰을 썼다.</p></div>

<figure class="qd-fig" id="example-figure">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-31-short-first/example.svg" target="_blank" rel="noopener" aria-label="A는 피자 문제다. 짧은 풀이 둘이 283, 426토큰으로 31을 내어 709토큰에서 멈췄다. 표준 SFT는 11,582, 9,761토큰을 쓴 두 번을 32로 틀렸고 4,406, 2,391토큰을 쓴 두 번은 맞혔다. B는 구독료 문제다. 짧은 풀이가 256과 284로 갈렸고 QFFT가 328토큰으로 284를 내어 850토큰에서 멈췄다. 표준 SFT는 2,222에서 4,795토큰을 써서 네 번 모두 맞혔다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-31-short-first/example.svg" width="760" height="452" alt="A는 피자 문제다. 짧은 풀이 둘이 283, 426토큰으로 31을 내어 709토큰에서 멈췄다. 표준 SFT는 11,582, 9,761토큰을 쓴 두 번을 32로 틀렸고 4,406, 2,391토큰을 쓴 두 번은 맞혔다. B는 구독료 문제다. 짧은 풀이가 256과 284로 갈렸고 QFFT가 328토큰으로 284를 내어 850토큰에서 멈췄다. 표준 SFT는 2,222에서 4,795토큰을 써서 네 번 모두 맞혔다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-31-short-first/example.svg" width="760" height="452" alt=""></span></a>
<figcaption><strong>그림 2. GSM8K의 두 문제에서 실제로 나온 풀이.</strong> A와 B의 막대 눈금은 서로 다르다. 표준 SFT의 네 번은 저장해 둔 풀이 전부다. <a href="../uploads/qfft/figures/2026-12-31-short-first/example.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

<h2 id="why">둘로 나눈 까닭</h2>

벤치마크 2,191문항을 **학습 전 모델이 여덟 번 풀어 몇 번 맞혔는지**로 나눴다. 칸은 정답률(%) / 평균 토큰이다.

| 여덟 번 가운데 맞힌 횟수 | 문항 | 학습 전 모델 한 번 | 표준 SFT (LIMO) | 표준 SFT (S1.1) |
|---|---:|---:|---:|---:|
| 여덟 번 모두 | 1,437 | **98.9 / 330** | 95.8 / 2,079 | 96.7 / 2,205 |
| 네 번~일곱 번 | 347 | 74.0 / 531 | **79.6 / 5,474** | **81.1 / 5,874** |
| 한 번~세 번 | 137 | 29.6 / 657 | **49.8 / 9,512** | **49.8 / 10,246** |
| 한 번도 못 맞힘 | 270 | 2.0 / 810 | **9.9 / 14,139** | **12.2 / 14,760** |

학습 전 모델의 정답률은 문항을 나눌 때 쓰지 않은 다른 여덟 번으로 쟀다.

- **학습 전 모델이 늘 맞히는 문제에서는 긴 풀이가 손해다.** 전체의 66%인 이 문항에서 표준 SFT는 여섯 배가 넘는 토큰을 쓰고 정답률은 2~3%p 낮다.
- **나머지 문제에서는 긴 풀이가 값을 한다.** 한 번씩 푼 값을 견주면 표준 SFT의 정답률이 6~20%p 높다.
- **어느 쪽인지는 정답을 몰라도 꽤 가려진다.** 짧은 풀이 두 개의 답이 같은 문항에서는 그 답의 93%가 맞았다. 답이 다른 문항에서는 규칙대로 끝까지 풀어도 42% 안팎만 맞았다.

<h2 id="result">여섯 벤치마크의 결과</h2>

<figure class="qd-fig" id="result-figure">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-31-short-first/result.svg" target="_blank" rel="noopener" aria-label="A는 LIMO다. 표준 SFT 79.8%, 4,567토큰, QFFT 79.8%, 2,922토큰, 이 규칙 82.6%, 2,957토큰이다. B는 S1.1이다. 표준 SFT 80.9%, 4,836토큰, QFFT 80.1%, 1,941토큰, 이 규칙 82.3%, 1,858토큰이다. 학습 전 모델은 한 번 풀면 78.8%, 446토큰이고 거듭 물으면 82.6%, 2,343토큰이다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-31-short-first/result.svg" width="760" height="456" alt="A는 LIMO다. 표준 SFT 79.8%, 4,567토큰, QFFT 79.8%, 2,922토큰, 이 규칙 82.6%, 2,957토큰이다. B는 S1.1이다. 표준 SFT 80.9%, 4,836토큰, QFFT 80.1%, 1,941토큰, 이 규칙 82.3%, 1,858토큰이다. 학습 전 모델은 한 번 풀면 78.8%, 446토큰이고 거듭 물으면 82.6%, 2,343토큰이다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-31-short-first/result.svg" width="760" height="456" alt=""></span></a>
<figcaption><strong>그림 3. 여섯 벤치마크 2,191문항의 정답률과 평균 토큰.</strong> ‘학습 전 모델만 거듭’은 같은 답이 세 번 나올 때까지 학습 전 모델에게만 물은 값이다(최대 16번). <a href="../uploads/qfft/figures/2026-12-31-short-first/result.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

칸은 정답률(%) / 평균 토큰이다. 문항은 GSM8K 1,319개, MATH500 500개, AIME25와 AIME24 30개씩, AMC 40개, Minerva 272개다.

<div class="qp-scroll" tabindex="0" role="region" aria-label="벤치마크별 정답률과 평균 토큰">
<table class="qp-table"><thead><tr><th scope="col">벤치마크</th><th scope="col">SFT (LIMO)</th><th scope="col">QFFT (LIMO)</th><th scope="col">규칙 (LIMO)</th><th scope="col">SFT (S1.1)</th><th scope="col">QFFT (S1.1)</th><th scope="col">규칙 (S1.1)</th></tr></thead><tbody>
<tr><th scope="row">GSM8K</th><td>91.9&nbsp;/&nbsp;2,050</td><td>91.3&nbsp;/&nbsp;839</td><td class="qp-em">94.3&nbsp;/&nbsp;904</td><td>92.4&nbsp;/&nbsp;2,166</td><td>92.0&nbsp;/&nbsp;453</td><td class="qp-em">94.1&nbsp;/&nbsp;727</td></tr>
<tr><th scope="row">MATH500</th><td>79.5&nbsp;/&nbsp;6,568</td><td>80.6&nbsp;/&nbsp;4,562</td><td class="qp-em">83.6&nbsp;/&nbsp;4,028</td><td>80.3&nbsp;/&nbsp;6,920</td><td>80.4&nbsp;/&nbsp;3,028</td><td class="qp-em">83.1&nbsp;/&nbsp;2,541</td></tr>
<tr><th scope="row">AIME25</th><td>15.8&nbsp;/&nbsp;21,180</td><td>16.7&nbsp;/&nbsp;18,369</td><td class="qp-em">13.9&nbsp;/&nbsp;15,853</td><td>20.0&nbsp;/&nbsp;20,150</td><td>19.2&nbsp;/&nbsp;12,020</td><td class="qp-em">14.8&nbsp;/&nbsp;8,639</td></tr>
<tr><th scope="row">AIME24</th><td>16.7&nbsp;/&nbsp;21,656</td><td>17.5&nbsp;/&nbsp;19,890</td><td class="qp-em">15.7&nbsp;/&nbsp;16,644</td><td>15.8&nbsp;/&nbsp;21,693</td><td>17.5&nbsp;/&nbsp;16,184</td><td class="qp-em">13.5&nbsp;/&nbsp;9,496</td></tr>
<tr><th scope="row">AMC</th><td>61.9&nbsp;/&nbsp;12,927</td><td>56.9&nbsp;/&nbsp;11,638</td><td class="qp-em">56.9&nbsp;/&nbsp;9,254</td><td>58.8&nbsp;/&nbsp;13,469</td><td>57.5&nbsp;/&nbsp;8,359</td><td class="qp-em">57.4&nbsp;/&nbsp;5,177</td></tr>
<tr><th scope="row">Minerva</th><td>38.2&nbsp;/&nbsp;8,151</td><td>39.8&nbsp;/&nbsp;5,154</td><td class="qp-em">43.3&nbsp;/&nbsp;7,089</td><td>43.3&nbsp;/&nbsp;9,136</td><td>39.1&nbsp;/&nbsp;3,533</td><td class="qp-em">42.7&nbsp;/&nbsp;4,006</td></tr>
<tr><th scope="row"><strong>전체</strong></th><td><strong>79.8&nbsp;/&nbsp;4,567</strong></td><td><strong>79.8&nbsp;/&nbsp;2,922</strong></td><td class="qp-em"><strong>82.6&nbsp;/&nbsp;2,957</strong></td><td><strong>80.9&nbsp;/&nbsp;4,836</strong></td><td><strong>80.1&nbsp;/&nbsp;1,941</strong></td><td class="qp-em"><strong>82.3&nbsp;/&nbsp;1,858</strong></td></tr>
</tbody></table></div>

| 이 규칙과의 차이 | 정답률 | 토큰 |
|---|---:|---:|
| QFFT (LIMO)보다 | +2.8%p [+2.2, +3.5] | 1.01배 |
| 표준 SFT (LIMO)보다 | +2.9%p [+2.1, +3.7] | 0.65배 |
| QFFT (S1.1)보다 | +2.2%p [+1.6, +2.8] | 0.96배 |
| 표준 SFT (S1.1)보다 | +1.5%p [+0.7, +2.2] | 0.38배 |

대괄호는 문항을 다시 뽑아 구한 95% 구간이다. GSM8K와 MATH500에서는 표준 SFT와 QFFT보다 모두 높았다. Minerva에서는 LIMO만 둘 다 넘었고, S1.1은 QFFT보다 높지만 표준 SFT와는 비슷했다. **AIME와 AMC를 합친 경시 100문항에서는 오르지 않았다.** QFFT와의 차이는 LIMO −1.3%p [−5.3, +2.5], S1.1 −2.6%p [−5.7, +0.5]다.

**계산한 방법.** 새로 생성한 결과가 아니라 저장해 둔 답으로 계산했다. 문항마다 학습 전 모델의 답 16개와 긴 모델의 답 4개를 무작위 순서로 뽑아 규칙을 따라가게 하고, 이것을 1,000번 되풀이해 평균했다. 규칙에 쓴 QFFT의 답과 비교한 QFFT의 답은 같은 4회에서 나왔다. 그래서 16회 평균을 적은 [연구 글의 표](../research/qfft-adaptive-reasoning.html#benchmarks)와는 값이 조금 다르다.

<h2 id="level">난이도별 결과</h2>

벤치마크에 없는 MATH 3,000문항을 Level 1(쉬움)에서 5(어려움)까지 나눴다. LIMO에서는 **다섯 난이도 모두에서 QFFT보다 정답률이 높고 토큰이 적었다.**

<figure class="qd-fig" id="level-figure">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-31-short-first/level.svg" target="_blank" rel="noopener" aria-label="A는 QFFT (LIMO) 한 번과의 정답률 차이다. Level 1부터 5까지 1.3, 2.0, 1.6, 1.8, 1.9%p 높고 전체로 1.8%p 높다. B는 평균 토큰이다. Level 1에서 표준 SFT 2,653, QFFT 1,499, 이 규칙 1,306이고 Level 5에서 10,014, 7,645, 7,275다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-31-short-first/level.svg" width="760" height="432" alt="A는 QFFT (LIMO) 한 번과의 정답률 차이다. Level 1부터 5까지 1.3, 2.0, 1.6, 1.8, 1.9%p 높고 전체로 1.8%p 높다. B는 평균 토큰이다. Level 1에서 표준 SFT 2,653, QFFT 1,499, 이 규칙 1,306이고 Level 5에서 10,014, 7,645, 7,275다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-31-short-first/level.svg" width="760" height="432" alt=""></span></a>
<figcaption><strong>그림 4. LIMO의 난이도별 결과.</strong> 벤치마크에 없는 MATH 3,000문항이다. <a href="../uploads/qfft/figures/2026-12-31-short-first/level.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

| LIMO (문항) | 학습 전 모델 한 번 | 표준 SFT | QFFT | 이 규칙 |
|---|---:|---:|---:|---:|
| Level 1 (267) | 93.4 / 348 | 92.0 / 2,653 | 93.5 / 1,499 | **94.9 / 1,306** |
| Level 2 (529) | 88.8 / 469 | 90.3 / 3,202 | 91.4 / 1,848 | **93.5 / 1,739** |
| Level 3 (669) | 84.0 / 568 | 88.5 / 4,527 | 89.3 / 2,802 | **90.9 / 2,609** |
| Level 4 (735) | 72.4 / 675 | 78.9 / 7,056 | 80.2 / 5,014 | **82.0 / 4,411** |
| Level 5 (800) | 54.5 / 893 | 65.4 / 10,014 | 67.1 / 7,645 | **69.0 / 7,275** |
| 전체 (3,000) | 75.0 / 644 | 80.6 / 6,209 | 81.9 / 4,351 | **83.7 / 4,026** |

- QFFT보다 +1.8%p [+1.2, +2.4]에 0.93배, 표준 SFT보다 +3.1%p [+2.2, +3.9]에 0.65배다.
- **학습 전 모델만 더 많이 묻는 것으로는 여기에 닿지 못했다.** 같은 답이 네 번 나올 때까지 물으면 토큰은 4,332로 비슷하지만 정답률은 80.9%다. Level 5에서는 63.5% / 7,519로 이 규칙과 5.6%p [+3.8, +7.5] 차이가 난다.
- LIMO의 학습 문항과 같거나 비슷한 74문항을 빼도 QFFT와의 차이는 +1.8%p로 같다.
- 짧은 풀이를 두 번으로 정한 것은 이 3,000문항의 절반에서 결과를 본 뒤였다. 그래서 처음 보는 문항에서 한 확인이라고 할 수는 없다.

S1.1은 이 가운데 771문항에만 답이 있다.

| S1.1 (문항) | Level 1~4 (369) | Level 5 (402) | 전체 (771) |
|---|---:|---:|---:|
| 학습 전 모델 한 번 | 89.7 / 459 | 53.0 / 918 | 70.6 / 698 |
| 표준 SFT | 생성 중 | 생성 중 | 생성 중 |
| QFFT | 91.3 / 1,032 | 63.3 / 5,407 | 76.7 / 3,313 |
| 이 규칙 | **93.1 / 1,302** | **63.8 / 4,666** | **77.8 / 3,056** |

Level 1~4에서는 QFFT보다 +1.8%p [+0.7, +2.9] 높고 토큰은 1.26배였다. Level 5에서는 정답률 차이가 +0.5%p [−1.8, +2.6]로 분명하지 않고 토큰은 0.86배였다. 전체 차이 +1.1%p [−0.2, +2.3]도 구간에 0이 들어 있어, **S1.1에서는 난이도별로 올랐다고 아직 말할 수 없다.**

<h2 id="setting">설정을 고른 방법</h2>

정할 것은 셋이다. 짧은 풀이를 몇 번 할지(0~2번), 긴 풀이를 몇 번까지 할지(1~4번), 긴 풀이 하나를 몇 토큰에서 끊을지(2,000에서 8,000까지 다섯 가지와 제한 없음). 모두 72가지이고, **정답을 쓰지 않고** 골랐다.

1. 벤치마크에 없는 MATH 128문항을 학습 전 모델과 QFFT가 여덟 번씩 풀게 한다.
2. 설정마다 이 풀이들로 규칙을 따라가 답 하나를 얻는다.
3. 그 답이 **규칙에 쓰지 않은 QFFT의 다른 풀이에서 얼마나 자주 다시 나오는지** 센다.
4. 평균 토큰이 QFFT 한 번의 0.9배를 넘지 않는 설정 가운데 이 값이 가장 큰 것을 고른다.

설정을 정답 없이 고르는 일도 [C3PO](https://arxiv.org/abs/2511.07396)가 이미 했다. LIMO와 S1.1에서 모두 ‘짧게 두 번, 길게 세 번까지’가 뽑혔고 토큰 제한만 6,000과 3,000으로 달랐다. 이 제한 하나로 정답률과 토큰을 함께 조절할 수 있다. 여섯 벤치마크 전체의 값은 다음과 같다.

| 긴 풀이 하나의 토큰 제한 | 3,000 | 4,000 | 6,000 | 8,000 |
|---|---:|---:|---:|---:|
| LIMO | 81.9 / 2,139 | 82.2 / 2,435 | **82.6 / 2,957** | 82.9 / 3,381 |
| S1.1 | **82.3 / 1,858** | 82.6 / 2,077 | 82.8 / 2,451 | 83.0 / 2,780 |

굵은 칸이 이 글의 설정이다. LIMO 8,000과 S1.1 4,000은 벤치마크의 값을 보기 전에 적어 둔 설정이고, 예산을 QFFT의 1배로 잡으면 뽑히는 설정이기도 하다. 짧은 풀이 두 번이 좋다는 것은 다른 MATH 문항에서 먼저 알았으므로, 이 선택이 완전히 독립된 확인은 아니다.

<h2 id="weak">이 순서로 안 되는 것</h2>

<figure class="qd-fig" id="groups-figure">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-31-short-first/groups.svg" target="_blank" rel="noopener" aria-label="학습 전 모델이 여덟 번 풀어 맞힌 횟수로 나눈 정답률이다. 여덟 번 모두 맞힌 1,437문항에서 이 규칙은 99.7%로 가장 높다. 한 번도 못 맞힌 270문항에서는 LIMO의 표준 SFT 9.9%, QFFT 9.2%, 이 규칙 3.6%이고, S1.1은 12.2%, 10.6%, 5.3%다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-31-short-first/groups.svg" width="760" height="530" alt="학습 전 모델이 여덟 번 풀어 맞힌 횟수로 나눈 정답률이다. 여덟 번 모두 맞힌 1,437문항에서 이 규칙은 99.7%로 가장 높다. 한 번도 못 맞힌 270문항에서는 LIMO의 표준 SFT 9.9%, QFFT 9.2%, 이 규칙 3.6%이고, S1.1은 12.2%, 10.6%, 5.3%다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-31-short-first/groups.svg" width="760" height="530" alt=""></span></a>
<figcaption><strong>그림 5. 어디에서 이기고 어디에서 지는가.</strong> 규칙의 짧은 풀이도 문항을 나눌 때 쓰지 않은 여덟 번에서 뽑았다. <a href="../uploads/qfft/figures/2026-12-31-short-first/groups.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

1. **가장 어려운 문제에서 QFFT보다 낮다.** 학습 전 모델이 한 번도 못 맞힌 270문항에서 LIMO는 9.2%에서 3.6%로, S1.1은 10.6%에서 5.3%로 낮아졌다. 까닭은 둘이다. 27%는 짧은 풀이 두 개의 답이 같아 거기서 끝났는데, 거의 모두 틀린 답이었다. 또 QFFT가 이 문항을 맞힌 풀이의 약 60%는 토큰 제한보다 길어서, 제한을 두면 답이 나오기 전에 끊긴다.
2. **짧은 답 둘이 똑같이 틀리면 고칠 기회가 없다.** 아래가 그런 문제다.
3. **여섯 벤치마크만 보면 학습 전 모델을 거듭 묻는 것과 비슷하다.** 같은 답이 세 번 나올 때까지 학습 전 모델에게만 물으면 82.6% / 2,343토큰이다. 벤치마크 문항의 60%는 쉬운 GSM8K다. 긴 모델이 더한 몫은 MATH 3,000문항의 Level 4와 5에서 보인다.
4. **쉬운 문제에서 S1.1의 QFFT보다 길다.** 학습 전 모델이 늘 맞히는 1,437문항에서 484토큰이 714토큰이 됐다. 정답률은 97.3%에서 99.7%로 올랐다. LIMO에서는 834토큰이 816토큰이 됐다.
5. **두 모델을 함께 띄워야 한다.** 메모리와 시간에서 얼마나 손해인지는 아직 재지 않았다.

<div class="qp-example"><small>짧은 답 둘이 똑같이 틀리는 예 · GSM8K</small><p><strong>문제.</strong> 수학책과 과학책은 한 권에 2파운드, 프랑스어책은 4파운드, 영어책은 3파운드이고 역사책은 영어책의 두 배다. 책을 모두 들면 몇 파운드인가(정답 17)?</p><p><strong>학습 전 모델.</strong> 열여섯 번 가운데 열두 번을 21로 답했다. 수학책과 과학책을 두 권씩으로 읽었다.</p><p><strong>긴 풀이를 학습한 모델.</strong> LIMO와 S1.1의 표준 SFT와 QFFT는 저장해 둔 풀이에서 모두 17을 맞혔다. 그래도 짧은 풀이 두 개가 21로 같으면 이 모델들에게 묻지 않고 끝난다.</p></div>

<h2 id="related">이미 발표된 연구</h2>

멈추는 규칙도, 짧게 먼저 푸는 순서도, 설정을 정답 없이 고르는 일도 저마다 발표돼 있다.

| 연구 | 하는 일 | 이 글의 규칙과 다른 점 |
|---|---|---|
| [F2R](https://arxiv.org/abs/2612.08857) (2026-12) | 풀이를 하나씩 뽑다가 같은 답이 두 번 나오면 멈춘다 | 한 모델에게 같은 방식으로만 묻는다 |
| [DART](https://arxiv.org/abs/2606.23181) (2026-06) | 생각 없이 쓴 짧은 답 두 개가 같으면 끝내고, 다르면 생각을 켠다 | 생각을 켜고 끌 수 있는 한 모델을 쓴다. 길게는 한 번만 푼다 |
| [SAND](https://arxiv.org/abs/2612.35187) (2026-12) | 짧은 답 두 개 가운데 하나를 살짝 다른 쪽으로 이끌고, 둘이 다를 때만 생각한다 | 위와 같다 |
| [답이 갈린 문제에 풀이 횟수를 몰아주기](https://arxiv.org/abs/2605.26849) (2026-05) | 모든 문제를 두 번 풀어 답이 같으면 끝내고, 남은 횟수를 갈린 문제에 고르게 나눈다 | 한 모델만 쓰고 끝까지 푼 뒤 다수결한다 |
| [약한 모델의 답이 일치하면 끝내기](https://arxiv.org/abs/2310.03094) (2023-10) | 약한 모델의 여러 답이 충분히 일치하면 끝내고, 아니면 강한 모델을 부른다 | 서로 다른 두 모델을 쓰고 약한 모델의 답은 버린다 |
| [JointThinking](https://arxiv.org/abs/2508.03363) (2025-08) | 생각한 답과 생각하지 않은 답을 함께 내고, 다르면 한 번 더 생각한다 | 처음부터 긴 풀이를 하나 쓴다 |
| [C3PO](https://arxiv.org/abs/2511.07396) (2025-11) | 싼 모델에서 비싼 모델로 넘어가는 기준을 정답 없이 고른다 | 크기가 다른 모델들을 잇는다 |
| [PIVOT](https://arxiv.org/abs/2604.26644) (2026-04) | 답이 계속 갈리면 문제를 고쳐 쓰고 다시 푼다 | 갈린 문제를 같은 모델이 고쳐 써서 푼다 |

DART와 F2R의 순서대로 풀면 어떤지도 **우리가 저장해 둔 같은 답으로** 계산했다. 원래 방법을 그대로 다시 만든 것이 아니라 묻는 순서만 본뜬 값이다.

| 여섯 벤치마크 전체 | LIMO | S1.1 |
|---|---:|---:|
| 이 규칙 | 82.6 / 2,957 | 82.3 / 1,858 |
| DART의 순서: 짧게 두 번, 갈리면 QFFT가 제한 없이 한 번 | 82.3 / 2,722 | 82.2 / 2,161 |
| F2R의 순서: QFFT만 같은 답이 두 번 나올 때까지(최대 네 번) | 83.0 / 9,259 | 83.0 / 6,264 |
| 학습 전 모델만 같은 답이 세 번 나올 때까지 | 82.6 / 2,343 | 82.6 / 2,343 |

**DART의 순서와 거의 같은 자리다.** 짧은 풀이의 답까지 함께 세고 긴 풀이를 세 번까지 늘린 것으로는 앞서지 못했다. 그래서 이 규칙을 연구의 새로운 점으로 내세우지 않고 비교 기준으로만 쓴다.

11월 20일에는 [긴 풀이를 학습한 모델의 풀이 네 개에서 먼저 끝난 두 답이 같으면 멈추는 규칙](2026-11-20-first-two-finished.html)을 시험했고, 단순한 표결보다 낫지 않았다. 이번에는 처음 두 번을 학습 전 모델이 짧게 푼다는 점이 다르다.

<h2 id="next">남은 일</h2>

- **이 선을 넘는 방법을 찾는다.** 풀이를 여러 번 묻는 순서가 아니라, 긴 풀이를 학습한 모델이 언제 왜 길게 푸는지에서 출발하는 방법을 찾는다. 이미 발표된 방법과 겹치지 않는지 먼저 대조하고, 정해지면 따로 글로 쓴다.
- **가장 어려운 문항에서 QFFT보다 낮아지지 않아야 한다.** 위의 표에서 이 순서가 잃은 곳이다.
- **S1.1은 새 문항에서 다시 잰다.** 아직 풀지 않은 MATH 1,500문항의 답을 만들어 확인한다.
- **다른 계열에서도 확인한다.** Llama(DeepSeek-R1-Distill-Llama-8B)와 GPT-OSS-20B에 같은 순서를 쓴다.
