---
title: 계산 줄마다 검산 숫자를 붙이면 실수를 바로 알아챌까?
method_name: 계산 줄마다 검산 숫자 붙이기
date: 2027-01-01
project: QFFT
status: 계획
idea: 후보
idea_rank: 6
published: true
rank_reason: 계산 한 줄을 쓸 때마다 식을 9로 나눈 나머지를 먼저 적고 결과를 9로 나눈 나머지를 뒤에 적어, 두 숫자가 다르면 그 결과를 가리고 바로 그 줄을 다시 계산하도록 가르치는 방법이다. 아직 재지 않음.
summary: 계산 한 줄을 쓸 때마다 식을 9로 나눈 나머지를 먼저 적고 결과를 9로 나눈 나머지를 뒤에 적어, 두 숫자가 다르면 그 결과를 가리고 바로 그 줄을 다시 계산하도록 가르치는 방법이다.
---

<div class="qp-note"><strong>2027년 1월 1일 기록 · 아직 재지 않음.</strong><a href="../research/qfft-adaptive-reasoning.html#idea-candidates">연구 전체 보기</a></div>

<figure class="qd-fig" id="fig-1">
<a class="qd-view" href="../uploads/qfft/figures/2027-01-01-untried/check-digits.svg" target="_blank" rel="noopener" aria-label="계산 줄마다 검산 숫자 붙이기 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2027-01-01-untried/check-digits.svg" width="760" height="402" alt="계산 줄마다 검산 숫자 붙이기"></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2027-01-01-untried/check-digits.svg" width="760" height="402" alt=""></span></a>
<figcaption><strong>그림 1. 틀린 계산 한 줄이 지나가는 모습과 그 줄에서 바로 걸리는 모습.</strong> <a href="../uploads/qfft/figures/2027-01-01-untried/check-digits.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

<div class="qp-example"><small>설명을 위해 만든 예</small><p><strong>문제.</strong> 사과가 24개씩 든 상자가 17개 있다. 사과는 모두 몇 개인가? 정답은 408개다.</p><p><strong>나머지 구하기.</strong> 9로 나눈 나머지는 자릿수를 더해 얻는다. 17은 1 + 7 = 8, 24는 2 + 4 = 6이다. 8 × 6 = 48은 4 + 8 = 12, 다시 1 + 2 = 3이다. 그래서 17 × 24의 나머지는 3이다.</p><p><strong>틀렸을 때.</strong> 모델이 17 × 24 [3] = 418 [4]라고 적으면 3과 4가 다르므로 틀린 줄이다. 418을 가리면 모델은 17 × 20 = 340, 17 × 4 = 68, 340 + 68 = 408 [3]이라고 다시 쓴다. 이번에는 나머지가 같으므로 408로 이어 간다.</p></div>

<h2 id="problem">어떤 문제를 푸는가</h2>

긴 풀이로 학습한 모델이 쉬운 문제를 잃는 길 가운데 하나는 계산 한 줄의 실수가 확인 없이 지나가는 것이다. 풀이가 끝난 뒤에 다시 확인해도 잘 고쳐지지 않는다. 첫 결과가 틀린 뒤에 한 번 더 풀게 하면, 제 풀이가 보일 때는 54~74%가 같은 틀린 결과를 다시 냈고 보이지 않을 때는 16~22%만 그랬다(학습 전 모델, S1.1과 LIMO의 QFFT, LIMO 표준 SFT). 그래서 실수가 난 바로 그 줄에서, 틀린 결과를 보지 않은 채 바로잡게 한다.

<h2 id="steps">무엇을 바꾸는가</h2>

1. 정수의 더하기, 빼기, 곱하기로 된 계산 줄을 학습 글에서 프로그램으로 모두 찾는다. 소수, 분수, 나눗셈이 든 줄에는 붙이지 않는다.
2. 식의 나머지를 결과보다 먼저 적고, 결과를 적은 다음 결과의 나머지를 적는다. 먼저 적으므로 결과를 보고 베낄 수 없고, 틀림을 알아보는 일은 숫자 두 개가 같은지 보는 일로 바뀐다.
3. 글 두 편에 하나꼴로 계산 한 줄을 일부러 틀리게 적고, 두 나머지가 다른 것을 보인 다음 더 작은 계산으로 나누어 다시 쓴다. 틀리게 적은 숫자는 배우는 대상에서 뺀다.
4. 이렇게 바꾼 풀이만으로 QFFT와 같은 방식으로 학습한다. 같은 자리에 아무 숫자나 적은 글로도 한 번 학습해, 나머지의 효과와 글자가 늘어난 효과를 가른다.
5. 쓸 때는 모델 하나가 답 하나를 쓴다. 두 나머지가 다르면 프로그램이 틀린 결과를 가리고, 모델은 그 줄만 다시 쓴다.

새 학습: 필요함. 아직 하지 않았다.

<h2 id="papers">이미 있는 논문과 무엇이 다른가</h2>

<ul class="qp-papers"><li><a href="https://arxiv.org/abs/2611.13107">Catch It Where It Happens: Real-Time Error Correction During LLM Reasoning</a><small>arXiv 2611.13107</small><p><strong>같은 점.</strong> 목적이 같다. 풀이를 쓰는 동안 식 하나하나를 바로 검사하고, 틀리면 그 자리로 돌아가 이어 쓰게 한다. 정답률이 1.4점에서 5.6점 오르고 토큰은 6%에서 7% 늘었다고 보고한다.</p><p><strong>다른 점.</strong> 검사를 밖의 계산 프로그램이 한다. 이 방법은 모델이 스스로 검산 숫자를 적어 제 실수를 알아채도록 가르친다.</p></li><li><a href="https://arxiv.org/abs/2510.12157">Self-Verifying Reflection Helps Transformers with CoT Reasoning</a><small>arXiv 2510.12157</small><p><strong>같은 점.</strong> 풀이의 단계마다 맞고 틀림을 적고, 틀렸다고 적은 단계는 다시 쓰게 가르친다.</p><p><strong>다른 점.</strong> 맞고 틀림은 모델의 판단이고 따로 셈한 숫자가 아니다. 아주 작은 모델의 곱셈과 스도쿠에서 시험했다.</p></li><li><a href="https://arxiv.org/abs/2408.16293">Physics of Language Models: Part 2.2, How to Learn From Mistakes on Grade-School Math Problems</a><small>arXiv 2408.16293</small><p><strong>같은 점.</strong> 틀린 단계 바로 뒤에 고친 단계를 둔 글로 학습한다.</p><p><strong>다른 점.</strong> 틀림을 알아채게 하는 숫자가 없다. 이미 배운 모델에 작은 덧붙임만 학습해서는 고치는 솜씨가 잘 붙지 않는다고 보고하므로, 이 방법에도 걸림돌이 된다.</p></li><li><a href="https://arxiv.org/abs/2507.12379">Probing for Arithmetic Errors in Language Models</a><small>arXiv 2507.12379</small><p><strong>같은 점.</strong> 틀린 계산을 그 줄에서 알아채고 그 식만 다시 계산하게 한다.</p><p><strong>다른 점.</strong> 알아채는 것은 모델 속의 상태를 읽도록 따로 배운 판별기이고, 모델이 글에 적는 검산 숫자가 아니다. 틀린 결과가 보이는 채로 다시 쓰게 했고, 걸러 낸 틀린 계산 가운데 많아야 11.8%가 고쳐졌다.</p></li><li><a href="https://arxiv.org/abs/2502.11771">The Validation Gap: A Mechanistic Analysis of How Language Models Compute Arithmetic but Fail to Validate It</a><small>arXiv 2502.11771</small><p><strong>같은 점.</strong> 작은 모델은 다시 계산해서가 아니라 글에 적힌 숫자끼리 같은지를 보아서 계산의 틀림을 알아챈다고 분석한다.</p><p><strong>다른 점.</strong> 분석이며 학습 방법이 아니다. 검산 숫자는 이 분석을 뒤집어 쓴 것으로, 견줄 숫자 두 개를 계산 줄에 적어 둔다.</p></li><li><a href="https://arxiv.org/abs/2311.07172">VerityMath: Advancing Mathematical Reasoning by Self-Verification Through Unit Consistency</a><small>arXiv 2311.07172</small><p><strong>같은 점.</strong> 계산마다 확인하는 줄을 넣은 글로 학습한다.</p><p><strong>다른 점.</strong> 확인하는 것이 단위이므로 숫자의 실수는 보지 못한다. 그 논문에서는 확인 줄이 없는 학습보다 조금 낮았다.</p></li><li><a href="https://arxiv.org/abs/2404.00459">NumeroLogic: Number Encoding for Enhanced LLMs' Numerical Reasoning</a><small>arXiv 2404.00459</small><p><strong>같은 점.</strong> 수를 적을 때마다 짧은 숫자를 하나 더 적게 한다.</p><p><strong>다른 점.</strong> 덧붙이는 것은 자릿수이고, 수를 바르게 쓰도록 돕는 것이다. 틀림을 알아보는 데 쓰지 않는다.</p></li><li><a href="https://arxiv.org/abs/2406.03445">Pre-trained Large Language Models Use Fourier Features to Compute Addition</a><small>arXiv 2406.03445</small><p><strong>같은 점.</strong> 모델이 더하기를 할 때 2, 5, 10으로 나눈 나머지를 속에서 쓴다고 분석한다.</p><p><strong>다른 점.</strong> 검산 방법이 아니다. 속에서 이미 쓰는 나머지로는 따로 셈한 확인이 되기 어려우므로, 이 방법이 9를 고른 까닭이 된다.</p></li></ul>

<h2 id="measured">지금까지 잰 것</h2>

이 방법 자체는 아직 재지 않았다. 가까운 작은 시험만 있다. 모델이 틀리게 쓴 계산식 36개를 식만 주어 다시 계산하게 하자 18개가 고쳐졌고, 맞게 쓴 계산식 36개 가운데 6개는 다르게 바뀌었는데 그 일부는 쉼표를 찍는 방식만 달랐다. 최종 답이 지켜야 할 나머지를 밖에서 알려 준 아주 작은 시험에서는 나아지지 않았다. 모델이 나머지를 얼마나 바르게 적는지는 아직 모른다.

<h2 id="test">첫 시험과 그만둘 기준</h2>

먼저 얻을 수 있는 가장 큰 값을 학습 없이 잰다. 저장된 답에서 프로그램이 틀린 계산 줄을 찾아 그 결과를 지우고 이어 쓰게 하여, 이렇게 완벽하게 검산해도 정답률이 0.5점 오르지 않으면 접는다. 넘으면 모델이 나머지를 믿을 만하게 쓰는지 본다. 맞은 줄 100개에서 3개 넘게 틀렸다고 하거나 틀린 줄의 절반도 잡아내지 못하면 접는다. 여기까지 넘으면 나머지를 적은 글과 아무 숫자나 적은 글로 한 번씩 학습해, 나머지를 적은 쪽의 정답률이 0.5점 이상 높지 않으면 접는다. 비교할 값은 아래와 같다.

| 여섯 벤치마크, 문항마다 답 4개 (정답률 % / 평균 토큰) | LIMO | S1.1 |
|---|---:|---:|
| 표준 SFT | 79.8 / 4,567 | 80.9 / 4,836 |
| QFFT | 79.8 / 2,922 | 80.1 / 1,941 |

<h2 id="risk">안 될 수 있는 이유</h2>

밖의 계산 프로그램이 식을 직접 확인해 주면 검산 숫자는 필요 없고 틀린 경보도 없다(2611.13107). 그래서 이 방법의 값어치는 도구 없이 모델 혼자 제 실수를 알아챌 수 있는지를 보는 데 있다. 계산 실수만 고치는 방법이므로 얻을 수 있는 점수가 크지 않다. 나머지를 잘못 적으면 토큰만 늘고 맞은 값까지 바뀔 수 있다. 숫자 두 개를 서로 바꾸어 적은 실수처럼 나머지가 그대로인 실수는 잡지 못한다. 학습 글이 천 편 안팎이라 다시 쓰는 솜씨를 배우기에 모자랄 수 있다.

<h2 id="search">찾아본 범위</h2>

이 구성은 **논문 원문 약 1,200편과 지금까지의 연구 기록에서 찾지 못했다.** 웹 검색으로는 확인하지 못했고, 같은 생각을 다른 말로 쓴 논문은 놓쳤을 수 있다. 그래서 ‘처음’이라고 쓰지 않는다. 논문으로 쓰기 전에 검색을 다시 한다.

[아직 시도된 적을 찾지 못한 방법 전체](2027-01-01-b-untried-methods.html) · [QFFT 연구 전체](../research/qfft-adaptive-reasoning.html)
