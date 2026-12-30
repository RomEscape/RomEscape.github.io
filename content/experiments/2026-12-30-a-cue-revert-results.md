---
title: 학습 전 모델과 갈리는 자리를 되돌리면 얼마나 줄고 무엇을 잃는가?
date: 2026-12-30
project: QFFT
status: 완료
idea: 제외
summary: CueRevert로 고친 모델의 결과를 날짜순으로 적었다. 차이의 절반을 되돌리면 여섯 벤치마크에서 QFFT의 토큰이 41~45% 줄고 전체 정답률은 비슷했지만 경시 문항은 낮아졌다. 난이도를 나눠 보니 정답률을 잃는 곳은 가장 어려운 문항이었다. 정답률을 올리지 못해 이 방법은 채택하지 않았다.
published: true
---

<div class="qp-note"><strong>2026년 12월 30일 기록 · 채택하지 않은 방법</strong><a href="../research/qfft-adaptive-reasoning.html#verdict">채택하지 않은 까닭</a></div>

CueRevert는 긴 풀이를 학습한 모델과 학습 전 모델에 같은 글을 읽히고, 둘이 갈리는 자리의 상태를 학습 전 쪽으로 되돌리는 방법이다. 이 글에는 12월 29일과 30일에 나온 결과만 모았다. 토큰은 줄었지만 정답률이 오르지 않았고 어려운 문항에서 손실이 있어, 이 방법은 채택하지 않았다.

<nav class="qp-nav" aria-label="이 글의 목차"><a href="#bench">12월 29일 벤치마크</a><a href="#level">난이도별 결과</a><a href="#depth">12월 30일 고치는 층</a><a href="#others">다른 모델</a><a href="#decided">판정</a></nav>

<h2 id="bench">12월 29일. 여섯 벤치마크의 첫 결과</h2>

차이의 **절반**을 되돌린 판을 한 번 생성했다. 고치기 전은 4회 평균이다. 칸은 정답률(%) / 평균 토큰이다.

<div class="qp-scroll" tabindex="0" role="region" aria-label="벤치마크별 정답률과 평균 토큰">
<table class="qp-table"><thead><tr><th scope="col" style="min-width:6.5em">벤치마크 (문항)</th><th scope="col">SFT (LIMO) 전</th><th scope="col">후</th><th scope="col">QFFT (LIMO) 전</th><th scope="col">후</th><th scope="col">QFFT (S1.1) 전</th><th scope="col">후</th></tr></thead><tbody>
<tr><th scope="row">GSM8K (1,319)</th><td>91.9&nbsp;/&nbsp;2,050</td><td>92.0&nbsp;/&nbsp;823</td><td>91.3&nbsp;/&nbsp;839</td><td>91.3&nbsp;/&nbsp;456</td><td>92.0&nbsp;/&nbsp;453</td><td>91.8&nbsp;/&nbsp;346</td></tr>
<tr><th scope="row">MATH500 (500)</th><td>79.5&nbsp;/&nbsp;6,568</td><td>79.2&nbsp;/&nbsp;3,673</td><td>80.6&nbsp;/&nbsp;4,562</td><td>78.8&nbsp;/&nbsp;2,668</td><td>80.3&nbsp;/&nbsp;3,028</td><td>81.2&nbsp;/&nbsp;1,740</td></tr>
<tr><th scope="row">AIME25 (30)</th><td>15.8&nbsp;/&nbsp;21,180</td><td>6.7&nbsp;/&nbsp;15,065</td><td>16.7&nbsp;/&nbsp;18,369</td><td>14.2&nbsp;/&nbsp;11,792</td><td>19.2&nbsp;/&nbsp;12,020</td><td>20.0&nbsp;/&nbsp;5,255</td></tr>
<tr><th scope="row">AIME24 (30)</th><td>16.7&nbsp;/&nbsp;21,656</td><td>16.7&nbsp;/&nbsp;17,992</td><td>17.5&nbsp;/&nbsp;19,890</td><td>15.0&nbsp;/&nbsp;14,964</td><td>17.5&nbsp;/&nbsp;16,184</td><td>6.7&nbsp;/&nbsp;7,796</td></tr>
<tr><th scope="row">AMC (40)</th><td>61.9&nbsp;/&nbsp;12,927</td><td>55.0&nbsp;/&nbsp;7,539</td><td>56.9&nbsp;/&nbsp;11,638</td><td>53.8&nbsp;/&nbsp;6,212</td><td>57.5&nbsp;/&nbsp;8,359</td><td>52.5&nbsp;/&nbsp;3,860</td></tr>
<tr><th scope="row">Minerva (272)</th><td>38.2&nbsp;/&nbsp;8,151</td><td>38.6&nbsp;/&nbsp;3,656</td><td>39.8&nbsp;/&nbsp;5,154</td><td>40.8&nbsp;/&nbsp;2,867</td><td>39.1&nbsp;/&nbsp;3,533</td><td>39.7&nbsp;/&nbsp;1,791</td></tr>
<tr><th scope="row"><strong>전체 (2,191)</strong></th><td><strong>79.8&nbsp;/&nbsp;4,567</strong></td><td><strong>79.5&nbsp;/&nbsp;2,378</strong></td><td><strong>79.8&nbsp;/&nbsp;2,922</strong></td><td><strong>79.4&nbsp;/&nbsp;1,719</strong></td><td><strong>80.2&nbsp;/&nbsp;1,941</strong></td><td><strong>80.0&nbsp;/&nbsp;1,077</strong></td></tr>
</tbody></table></div>

전체 정답률은 SFT (LIMO) −0.2%p [−1.4, +0.9], QFFT (LIMO) −0.4%p [−1.5, +0.6], QFFT (S1.1) −0.1%p [−1.1, +0.9]만큼 달라졌다. 대괄호는 문항을 다시 뽑아 구한 95% 구간이며, 셋 다 0을 포함한다.

**AIME와 AMC를 합친 경시 100문항은 세 모델에서 모두 낮아졌다.** SFT (LIMO)는 34.5%에서 29.0%, QFFT (LIMO)는 33.0%에서 30.2%, QFFT (S1.1)는 34.0%에서 29.0%가 됐다. 문항이 적고 고친 뒤를 한 번만 생성했으므로 벤치마크 하나하나의 값은 크게 흔들린다. QFFT (LIMO)의 경시 문항만 고친 뒤도 4회 평균이다.

S1.1로 학습한 표준 SFT에는 적용하지 않았다. 고치기 전의 값은 4회 평균으로 전체 80.9 / 4,836, 경시 100문항 34.3 / 17,941이다.

<h2 id="level">12월 29~30일. 잃는 곳은 가장 어려운 문항이다</h2>

벤치마크에 없는 MATH 771문항을 네 번씩 풀어 난이도별로 나눴다. MATH의 난이도는 Level 1에서 5까지다.

<figure class="qd-fig" id="level-figure">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/bylevel.svg" target="_blank" rel="noopener" aria-label="Level 1에서 4까지는 절반을 되돌려도 정답률이 그대로이고 토큰만 줄어든다. Level 5는 토큰이 줄면서 정답률도 내려간다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/bylevel.svg" width="760" height="404" alt="Level 1에서 4까지는 절반을 되돌려도 정답률이 그대로이고 토큰만 줄어든다. Level 5는 토큰이 줄면서 정답률도 내려간다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/bylevel.svg" width="760" height="404" alt=""></span></a>
<figcaption><strong>그림 1. 난이도별 평균 토큰과 정답률.</strong> 두 칸의 막대 눈금은 서로 다르다. QFFT (LIMO)는 24번 층, QFFT (S1.1)는 21번 층을 고쳤다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/bylevel.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

Level 1~4에서는 절반을 되돌려도 정답률이 그대로였고 토큰은 LIMO에서 40%, S1.1에서 29% 줄었다. Level 5에서는 절반을 되돌리면 정답률이 LIMO에서 3.6%p, S1.1에서 2.8%p 내려갔다. 표준 SFT (LIMO)는 같은 문항에서 Level 1~4가 90.9% / 3,267토큰, Level 5가 64.0% / 10,022토큰이다. S1.1의 표준 SFT는 생성하고 있다.

세기를 고르는 규칙은 결과를 보기 전에 적어 두었다. 두 모델의 정답률 손실을 평균해 1%p를 넘지 않는 값 가운데 토큰이 가장 적은 것이다. 이 규칙으로 **4분의 1**이 골라졌다. 771문항 전체의 값은 [방법론 보고서 4.1](../research/qfft-adaptive-reasoning.html#strength)에 있다.

QFFT (LIMO)를 21번 층에서 고치면 절반을 되돌려도 Level 5의 정답률이 65.4%에서 65.0%로 거의 같았고 토큰은 7,983에서 4,893으로 줄었다. 정답률이 오르지는 않아 결론은 같다.

<h2 id="depth">12월 30일. 모델마다 어느 깊이에서 고쳐지는가</h2>

모든 모델에 똑같이 쓸 수 있는 층이 있는지 확인했다. 행렬을 층마다 따로 구해 넣고, 계산에 쓰지 않은 32문항에서 단서 자리의 차이가 얼마나 없어지는지 쟀다. 층의 깊이는 전체 층 수에 대한 비율이다.

<figure class="qd-fig" id="depth-figure">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/depth.svg" target="_blank" rel="noopener" aria-label="긴 풀이를 따로 학습한 세 모델은 3/4 깊이부터 26에서 36%를 되돌린다. 기반 모델과 GPT-OSS는 5/8 깊이에서 74%와 56%로 가장 높고 그 뒤로 내려간다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/depth.svg" width="760" height="420" alt="긴 풀이를 따로 학습한 세 모델은 3/4 깊이부터 26에서 36%를 되돌린다. 기반 모델과 GPT-OSS는 5/8 깊이에서 74%와 56%로 가장 높고 그 뒤로 내려간다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/depth.svg" width="760" height="420" alt=""></span></a>
<figcaption><strong>그림 2. 고치는 층의 깊이와 없어진 차이.</strong> 세로는 단서 자리에서 두 모델의 차이가 없어진 비율이다. Qwen 계열은 28개 층, GPT-OSS는 24개 층이다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/depth.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

<div class="qp-scroll" tabindex="0" role="region" aria-label="깊이별로 없어진 차이">
<table class="qp-table"><thead><tr><th scope="col" style="min-width:6.5em">깊이</th><th scope="col">SFT (LIMO)</th><th scope="col">QFFT (LIMO)</th><th scope="col">QFFT (S1.1)</th><th scope="col">기반 모델</th><th scope="col">GPT-OSS-20B</th></tr></thead><tbody>
<tr><th scope="row">1/2</th><td>10%</td><td>9%</td><td>9%</td><td>73%</td><td>3%</td></tr>
<tr><th scope="row">5/8</th><td>22%</td><td>18%</td><td>20%</td><td><strong>74%</strong></td><td><strong>56%</strong></td></tr>
<tr><th scope="row">3/4</th><td>34%</td><td>28%</td><td><strong>26%</strong></td><td>56%</td><td>36%</td></tr>
<tr><th scope="row">7/8</th><td><strong>36%</strong></td><td><strong>30%</strong></td><td>25%</td><td>41%</td><td>24%</td></tr>
</tbody></table></div>

**다섯 모델에서 모두 가장 좋은 층은 없었다.** 긴 풀이를 따로 학습한 세 모델은 3/4부터 비슷하다. 기반 모델과 GPT-OSS는 5/8이 가장 높고 뒤로 갈수록 낮아진다. 두 묶음은 기준도 다르다. 앞의 셋은 학습 전 모델을, 뒤의 둘은 짧게 답하라는 지시를 받은 자기 자신을 기준으로 썼다. 지시에서 온 차이는 중간 층에서, 학습에서 온 차이는 뒤쪽 층에서 고쳐지는 것일 수 있다. 방법을 채택하지 않아 더 재지 않았다.

<h2 id="others">12월 30일. 다른 모델</h2>

**GPT-OSS-20B.** 이 모델은 추론을 얼마나 할지 정하는 설정(high, medium, low)을 갖고 있다. low를 기준으로 high의 차이를 되돌렸다. MLP가 전문가 여러 개로 나뉘어 있어 어텐션의 출력 행렬을 고쳤다. 여섯 벤치마크를 한 번씩 생성한 값이다.

| 설정 | 전체 2,191문항 | 경시 100문항 |
|---|---:|---:|
| high | 84.7% / 3,139 | 73.0% / 15,874 |
| high, 4분의 1을 되돌림 | 83.9% / 2,243 | 77.0% / 14,368 |
| **high, 절반을 되돌림** | **84.6% / 2,018** | **79.0% / 12,864** |
| medium (모델의 설정) | 84.4% / 1,151 | 88.0% / 6,903 |
| low (모델의 설정) | 80.9% / 427 | 64.0% / 1,676 |

계열이 다른 모델에서도 같은 절차로 토큰이 줄고 정답률은 유지됐다. 다만 **모델이 원래 갖고 있는 medium 설정이 더 짧고 정답률도 비슷하다.** 그래서 이 결과는 절차가 다른 계열에서도 작동한다는 확인으로만 쓴다.

**기반 모델(Qwen2.5-7B-Instruct).** 긴 풀이를 학습하지 않아 줄일 것이 거의 없었다. 771문항에서 70.5% / 649토큰이 71.0% / 633토큰이 됐다.

<h2 id="decided">판정</h2>

**방법으로 채택하지 않고, 현재 모델을 확인하고 검증하는 데만 쓴다**([쓰는 곳](../research/qfft-adaptive-reasoning.html#revert-use)). 목표는 긴 추론이 필요한 곳은 길게 남기고 짧아도 되는 곳은 짧게 풀어, 정답률을 올리면서 토큰을 줄이는 것이다. 이 방법은 모든 문제를 같은 세기로 줄인다.

| 확인한 것 | 결과 |
|---|---|
| 쉬운 문항이 정답률을 잃지 않고 짧아지는가 | 그렇다. Level 1~4에서 절반을 되돌려도 정답률이 그대로였다 |
| 어려운 문항의 정답률이 오르는가 | 아니다. Level 5와 경시 문항에서 낮아지거나 그대로였다 |
| 전체 정답률이 표준 SFT와 QFFT보다 높은가 | 아니다. 가장 나은 경우도 차이가 95% 구간 안이었다 |

16회 생성과 다른 방법과의 비교는 하지 않는다. 앞으로는 비교 기준으로만 쓴다.

답은 모두 temperature 0.6, 최대 32,000토큰으로 생성했다.

<div class="qp-link"><small>함께 읽기</small><a href="../research/qfft-adaptive-reasoning.html#timeline">QFFT의 날짜별 결과 <span aria-hidden="true">↗</span></a><p>학습 조건을 바꾼 11월부터의 결과와 이전 방법 CueUnbind의 16회 결과를 한 표에서 볼 수 있다.</p></div>
