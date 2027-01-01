---
title: 제 틀린 답을 거르는 검사를 먼저 적게 하면 나아질까?
method_name: 제 틀린 답을 걸러 내는 검사를 먼저 적기
date: 2027-01-01
project: QFFT
status: 계획
idea: 후보
idea_rank: 11
published: true
rank_reason: 풀기 전에 답이 지켜야 할 검사를 한두 줄 적게 가르치되, 그 모델이 실제로 냈던 틀린 답을 얼마나 걸러 내는지 세어 쓸모 있는 검사만 학습 글에 넣는 방법이다. 아직 재지 않음.
summary: 풀기 전에 답이 지켜야 할 검사를 한두 줄 적게 가르치되, 그 모델이 실제로 냈던 틀린 답을 얼마나 걸러 내는지 세어 쓸모 있는 검사만 학습 글에 넣는 방법이다.
---

<div class="qp-note"><strong>2027년 1월 1일 기록 · 아직 재지 않음.</strong><a href="../research/qfft-adaptive-reasoning.html#idea-candidates">연구 전체 보기</a></div>

<figure class="qd-fig" id="fig-1">
<a class="qd-view" href="../uploads/qfft/figures/2027-01-01-untried/red-green.svg" target="_blank" rel="noopener" aria-label="제 틀린 답을 걸러 내는 검사를 먼저 적기 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2027-01-01-untried/red-green.svg" width="760" height="466" alt="제 틀린 답을 걸러 내는 검사를 먼저 적기"></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2027-01-01-untried/red-green.svg" width="760" height="466" alt=""></span></a>
<figcaption><strong>그림 1. 검사를 고르는 기준과 학습 글의 순서.</strong> <a href="../uploads/qfft/figures/2027-01-01-untried/red-green.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

<div class="qp-example"><small>설명을 위해 만든 예</small><p><strong>문제.</strong> 연속한 세 짝수의 합이 54일 때 가장 큰 수는 무엇인가? 정답은 20이고, 모델이 자주 내는 틀린 답은 18과 19였다고 하자.</p><p><strong>검사 둘.</strong> ‘답은 짝수다’는 19만 거른다. ‘답, 답보다 2 작은 수, 답보다 4 작은 수의 합이 54다’는 18이면 48, 19면 51이 되어 둘 다 거르고, 20은 54가 되어 통과시킨다.</p><p><strong>학습 글.</strong> 둘째 검사를 맨 앞에 적고 풀이를 쓴다.</p></div>

<h2 id="problem">어떤 문제를 푸는가</h2>

답을 낸 뒤에 확인을 시작하면 이미 적은 답에 끌린다. 학습 전 모델은 처음에 틀렸을 때 제 풀이가 보이면 같은 틀린 결과를 74%, 보이지 않으면 22%에서 되풀이했다. 두 번 풀라고 시켜도 388번 가운데 387번은 둘째 결과가 첫 결과와 같았다. 그래서 무엇으로 확인할지를 답이 나오기 전에 정한다.

<h2 id="steps">무엇을 바꾸는가</h2>

1. 학습 문제를 학습 전 모델에게 16번씩 풀게 해, 맞은 답과 자주 내는 틀린 답을 모은다.
2. 질문만 본 모델이 검사를 열 개까지 쓴다. 답을 문제에 도로 넣어 보는 식, 답의 범위, 단위 같은 것이다.
3. 검사를 풀이가 보이지 않는 곳에서 맞은 답과 틀린 답에 세 번씩 적용한다. 맞은 답을 떨어뜨린 검사는 버리고, 틀린 답을 가장 많이 떨어뜨리는 것을 두 개까지 고르며, 30%도 거르지 못하면 검사를 적지 않는다.
4. 학습 글은 검사, 틀린 값을 넣어 실패하는 모습, 풀이, 결과에 같은 검사를 하는 모습의 차례로 쓴다. 늘 맞히는 문제에는 검사 없이 제 가장 짧은 풀이만 둔다.
5. 글의 30%에는 제 틀린 풀이를 넣어, 검사에 실패한 뒤 새로 푸는 모습을 보인다. 틀린 풀이는 배우는 대상에서 뺀다.

새 학습: 필요함. 아직 하지 않았다.

<h2 id="papers">이미 있는 논문과 무엇이 다른가</h2>

<ul class="qp-papers"><li><a href="https://arxiv.org/abs/2511.21734">Asking LLMs to Verify First is Almost Free Lunch</a><small>arXiv 2511.21734</small><p><strong>같은 점.</strong> 풀기 전에 아무 값이나 넣어 맞는지 확인하게 하면 정답률이 오른다고 보고한다.</p><p><strong>다른 점.</strong> 프롬프트로 시키는 방법이고, 어떤 검사가 쓸모 있는지 고르지 않는다. 토큰은 MATH500에서 808.3에서 1,109.6으로 늘었다.</p></li><li><a href="https://arxiv.org/abs/2611.11368">BiVerify: Closing the Loop Between Backward and Forward Verification for Mathematical Self-Correction</a><small>arXiv 2611.11368</small><p><strong>같은 점.</strong> 답을 문제의 조건에 도로 넣어 보는 확인을 먼저 하고, 이어서 풀이를 차례로 확인한다.</p><p><strong>다른 점.</strong> 답을 낸 다음에 모델을 여러 번 부르고 계산 도구도 쓰는 방법이다. 풀기 전에 검사를 적지 않고, 제 틀린 답을 얼마나 거르는지 세어 검사를 고르지도 않는다.</p></li><li><a href="https://arxiv.org/abs/2608.05254">Constraint-First Reasoning: A Training-Free Protocol for Exploiting Answer-Space Constraints in Mathematical Problem Solving</a><small>arXiv 2608.05254</small><p><strong>같은 점.</strong> 풀기 전에 문제만 보고 답이 지켜야 할 조건을 먼저 뽑는다.</p><p><strong>다른 점.</strong> 두 단계로 나누어 시키는 프롬프트 방법이다. 제 틀린 답을 얼마나 거르는지로 조건을 고르지 않는다.</p></li><li><a href="https://arxiv.org/abs/2502.01619">Learning to Generate Unit Tests for Automated Debugging</a><small>arXiv 2502.01619</small><p><strong>같은 점.</strong> 틀린 코드의 잘못을 드러내는 검사를 쓰도록 가르친다.</p><p><strong>다른 점.</strong> 프로그램 코드에 쓰는 것이며, 수학 풀이 하나 안에 검사와 풀이를 함께 적지 않는다.</p></li><li><a href="https://arxiv.org/abs/2506.03136">Co-Evolving LLM Coder and Unit Tester via Reinforcement Learning</a><small>arXiv 2506.03136</small><p><strong>같은 점.</strong> 제가 낸 맞은 코드와 틀린 코드를 가려내는 검사를 만들도록 함께 학습한다.</p><p><strong>다른 점.</strong> 코드와 검사를 따로 만들고, 답 여러 개 가운데 하나를 고르는 데 쓴다.</p></li><li><a href="https://arxiv.org/abs/2507.18624">Checklists Are Better Than Reward Models For Aligning Language Models</a><small>arXiv 2507.18624</small><p><strong>같은 점.</strong> 여러 수준의 답이 어떻게 실패하는지를 보고 점검표를 쓴다.</p><p><strong>다른 점.</strong> 바깥에서 점수를 매기는 데 쓰며, 항목마다 틀린 답을 얼마나 거르는지 세어 고르지 않는다.</p></li></ul>

<h2 id="measured">지금까지 잰 것</h2>

아직 재지 않았다. 먼저 확인하고 풀게 하면 나아진다는 것은 다른 논문이 프롬프트로 보고한 값이고(2511.21734), 우리 모델에서 확인한 것은 아니다.

<h2 id="test">첫 시험과 그만둘 기준</h2>

틀린 답을 두 가지 이상 낸 200문항에서 먼저 본다. 거른 비율로 고른 검사 두 개가 맞은 답을 3% 넘게 잘못 떨어뜨리거나, 틀린 답의 30%를 거르지 못하거나, 아무렇게나 고른 두 개보다 10점 이상 더 거르지 못하면 접는다. 제 풀이를 보여 준 채로 검사하게 했을 때 거르는 비율이 절반 아래로 떨어져도 접는다. 넘으면 학습해, 여섯 벤치마크에서 QFFT보다 정답률이 높지 않으면 접는다. 비교할 값은 아래와 같다.

| 여섯 벤치마크, 문항마다 답 4개 (정답률 % / 평균 토큰) | LIMO | S1.1 |
|---|---:|---:|
| 표준 SFT | 79.8 / 4,567 | 80.9 / 4,836 |
| QFFT | 79.8 / 2,922 | 80.1 / 1,941 |

<h2 id="risk">안 될 수 있는 이유</h2>

경시대회 문제에는 값싼 검사가 드물다. 검사를 하는 순간에는 제 답이 앞에 있으므로, 통과시키기만 하는 절차가 될 수 있다. 맞은 답을 잘못 떨어뜨리면 토큰과 정답을 함께 잃는다. 검사에 실패한 뒤 새로 쓰는 풀이도 앞의 틀린 풀이에 끌린다.

<h2 id="search">찾아본 범위</h2>

이 구성은 **논문 원문 약 1,200편과 지금까지의 연구 기록에서 찾지 못했다.** 웹 검색으로는 확인하지 못했고, 같은 생각을 다른 말로 쓴 논문은 놓쳤을 수 있다. 그래서 ‘처음’이라고 쓰지 않는다. 논문으로 쓰기 전에 검색을 다시 한다.

[아직 시도된 적을 찾지 못한 방법 전체](2027-01-01-b-untried-methods.html) · [QFFT 연구 전체](../research/qfft-adaptive-reasoning.html)
