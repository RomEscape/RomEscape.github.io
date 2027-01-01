---
title: 옮겨 적은 숫자를 읽을 때 문제의 원래 문장도 함께 읽게 하면?
method_name: 옮겨 적은 숫자를 읽을 때 문제의 원래 문장도 함께 읽기
date: 2027-01-01
project: QFFT
status: 계획
idea: 후보
idea_rank: 9
published: true
rank_reason: 모델이 문제에서 옮겨 적은 숫자를 다시 읽을 때, 읽는 힘의 절반을 그 숫자가 나온 문제의 원래 구절로 넘겨 주는 방법이다. 아직 재지 않음.
summary: 모델이 문제에서 옮겨 적은 숫자를 다시 읽을 때, 읽는 힘의 절반을 그 숫자가 나온 문제의 원래 구절로 넘겨 주는 방법이다.
---

<div class="qp-note"><strong>2027년 1월 1일 기록 · 아직 재지 않음.</strong><a href="../research/qfft-adaptive-reasoning.html#idea-candidates">연구 전체 보기</a></div>

<figure class="qd-fig" id="fig-1">
<a class="qd-view" href="../uploads/qfft/figures/2027-01-01-untried/source-linked.svg" target="_blank" rel="noopener" aria-label="옮겨 적은 숫자를 읽을 때 문제의 원래 문장도 함께 읽기 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2027-01-01-untried/source-linked.svg" width="760" height="402" alt="옮겨 적은 숫자를 읽을 때 문제의 원래 문장도 함께 읽기"></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2027-01-01-untried/source-linked.svg" width="760" height="402" alt=""></span></a>
<figcaption><strong>그림 1. 숫자를 제 글에서만 읽는 모습과 문제의 구절까지 함께 읽는 모습.</strong> <a href="../uploads/qfft/figures/2027-01-01-untried/source-linked.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

<div class="qp-example"><small>설명을 위해 만든 예</small><p><strong>문제.</strong> 30달러짜리 물건에서 회원에게 20%를 깎아 준다. 회원은 얼마를 내는가? 정답은 24달러다.</p><p><strong>잘못 옮긴 풀이.</strong> 모델이 ‘회원 값은 20%이다’라고 옮겨 적고 30 × 0.2 = 6으로 가려 한다.</p><p><strong>이 방법.</strong> 제가 적은 20%를 읽을 때 문제의 ‘20%를 깎아 준다’도 함께 읽게 되어, 30 × 0.8 = 24로 갈 기회가 생긴다.</p></div>

<h2 id="problem">어떤 문제를 푸는가</h2>

쉬운 문제를 잃는 길 가운데 하나는 앞에서 조건을 잘못 옮겨 적고 뒤의 확인이 그것을 의심하지 않는 것이다. 모델은 제가 쓴 글에 특히 끌린다. 처음에 틀렸을 때 같은 틀린 결과를 다시 내는 비율은 다른 모델의 글보다 제 글을 보여 줄 때 18점 높았다(95% 구간은 11점에서 26점이다). 잘못 옮긴 문장을 다시 읽는 한, 몇 번을 확인해도 같은 곳에서 틀리기 쉽다.

<h2 id="steps">무엇을 바꾸는가</h2>

1. 문제에 한 번만 나온 숫자를 모델이 제 글에 적으면, 그 자리와 문제에서 그 숫자가 나온 구절을 잇는다. 같은 숫자가 여러 번 나오면 앞뒤 낱말까지 같을 때만 잇는다.
2. 그 뒤로 모델이 옮겨 적은 숫자를 읽을 때마다, 그 숫자에 쏠린 주의(어느 글자를 얼마나 볼지 정하는 값)의 절반을 이어진 구절로 넘긴다. 구절 안에서 어느 낱말을 얼마나 볼지는 모델이 스스로 매기던 점수를 따른다.
3. 적은 지 열여섯 토큰이 지난 숫자에만 적용해, 지금 쓰고 있는 계산은 건드리지 않는다. 적힌 글은 바뀌지 않고 학습도 하지 않는다.
4. 엉뚱한 구절로 이은 판을 함께 잰다. 그 판도 똑같이 좋아지면 원래 구절을 읽은 덕분이 아니다.

새 학습: 필요 없음.

<h2 id="papers">이미 있는 논문과 무엇이 다른가</h2>

<ul class="qp-papers"><li><a href="https://arxiv.org/abs/2609.38866">When Context Changes: Understanding Update Failures in LLMs</a><small>arXiv 2609.38866</small><p><strong>같은 점.</strong> 옛 값에 쏠린 주의를 지금 값으로 옮겨, 학습 없이 틀린 답을 바로잡는다.</p><p><strong>다른 점.</strong> 두 값이 모두 주어진 글에 있다. 모델이 제 글에 옮겨 적은 숫자와 문제의 구절을 잇지 않는다.</p></li><li><a href="https://arxiv.org/abs/2503.08342">Attention Reallocation: Towards Zero-cost and Controllable Hallucination Mitigation of MLLMs</a><small>arXiv 2503.08342</small><p><strong>같은 점.</strong> 제가 쓴 글에 쏠린 주의를 거두어 원래 자료인 그림으로 돌린다.</p><p><strong>다른 점.</strong> 거둔 주의를 그림 전체에 고르게 나누어 준다. 숫자 하나하나를 그 출처와 잇지 않는다.</p></li><li><a href="https://arxiv.org/abs/2602.02004">ClueTracer: Question-to-Vision Clue Tracing for Training-Free Hallucination Suppression in Multimodal Reasoning</a><small>arXiv 2602.02004</small><p><strong>같은 점.</strong> 질문의 낱말이 모델의 글을 거쳐 그림의 어디로 이어지는지를 따라간다.</p><p><strong>다른 점.</strong> 찾은 자리를 남기고 상관없는 자리를 덜 보게 하는 방법이다. 글을 쓰는 동안 숫자마다 주의를 넘겨 주지 않는다.</p></li><li><a href="https://arxiv.org/abs/2311.09188">Towards verifiable text generation with symbolic references</a><small>arXiv 2311.09188</small><p><strong>같은 점.</strong> 글 속의 값마다 출처를 달아 준다.</p><p><strong>다른 점.</strong> 사람이 확인하기 쉽도록 글에 표시하는 것이고, 모델이 읽는 방식을 바꾸지 않는다.</p></li><li><a href="https://arxiv.org/abs/2602.06600">Echoes as Anchors: Probabilistic Costs and Attention Refocusing in LLM Reasoning</a><small>arXiv 2602.06600</small><p><strong>같은 점.</strong> 모델이 문제의 원문과 제가 되풀이한 글을 각각 얼마나 보는지를 재어 정답과 견준다.</p><p><strong>다른 점.</strong> 주의를 숫자마다 옮기지 않는다. 맞은 풀이와 틀린 풀이가 원문을 보는 정도는 거의 같았고 맞은 풀이는 제가 되풀이한 글을 더 보았다고 보고하므로, 이 방법에는 불리한 증거이다.</p></li></ul>

<h2 id="measured">지금까지 잰 것</h2>

아직 재지 않았다. 문제의 조건 전체를 더 세게 읽게 한 아주 작은 시험에서는 틀린 답이 하나도 고쳐지지 않았다. 그래서 조건 전체가 아니라 숫자 하나와 그 출처를 잇는 것으로 좁혔다. 맞은 풀이가 문제의 원문보다 제가 되풀이한 글을 더 본다는 다른 논문의 보고(2602.06600)도 이 방법에 불리하다.

<h2 id="test">첫 시험과 그만둘 기준</h2>

조건을 잘못 옮긴 틀린 답 300개와 맞은 답 300개를 앞의 15%에서 자른 뒤, 잇지 않은 판과 원래 구절로 이은 판과 엉뚱한 구절로 이은 판으로 네 번씩 이어 쓴다. 틀린 답에서 4점 이상 더 맞히지 못하거나, 엉뚱한 구절로 이은 판도 똑같이 오르거나, 맞은 답에서 1점 넘게 잃으면 접는다. 비교할 값은 아래와 같다.

| 여섯 벤치마크, 문항마다 답 4개 (정답률 % / 평균 토큰) | LIMO | S1.1 |
|---|---:|---:|
| 표준 SFT | 79.8 / 4,567 | 80.9 / 4,836 |
| QFFT | 79.8 / 2,922 | 80.1 / 1,941 |

<h2 id="risk">안 될 수 있는 이유</h2>

처음 읽을 때 이미 잘못 읽었다면, 원래 구절을 다시 읽어도 또 잘못 읽는다. 그림을 읽는 모델에서 고르지 않고 모든 곳의 주의를 옮겼더니 답을 아예 쓰지 못했다는 보고가 있다(2503.03321의 10쪽). 숫자가 없는 문제에는 쓸 수 없고, 토큰은 줄지 않는다.

<h2 id="search">찾아본 범위</h2>

이 구성은 **논문 원문 약 1,200편과 지금까지의 연구 기록에서 찾지 못했다.** 웹 검색으로는 확인하지 못했고, 같은 생각을 다른 말로 쓴 논문은 놓쳤을 수 있다. 그래서 ‘처음’이라고 쓰지 않는다. 논문으로 쓰기 전에 검색을 다시 한다.

[아직 시도된 적을 찾지 못한 방법 전체](2027-01-01-b-untried-methods.html) · [QFFT 연구 전체](../research/qfft-adaptive-reasoning.html)
