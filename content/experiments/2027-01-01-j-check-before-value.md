---
title: 값을 적기 전에 확인하면 덜 틀릴까?
method_name: 값을 적기 전에 확인하기
date: 2027-01-01
project: QFFT
status: 보류
idea: 후보
idea_rank: 13
published: true
rank_reason: 긴 학습 글에서 값을 적은 뒤에 되돌아가 확인하던 문장을 그 값을 처음 적는 자리 앞으로 옮겨, 따라 적을 값이 아직 없을 때 확인하도록 가르치는 방법이다. 첫 시험이 기준에 못 미쳐 보류.
summary: 긴 학습 글에서 값을 적은 뒤에 되돌아가 확인하던 문장을 그 값을 처음 적는 자리 앞으로 옮겨, 따라 적을 값이 아직 없을 때 확인하도록 가르치는 방법이다.
---

<div class="qp-note"><strong>2027년 1월 1일 기록 · 첫 시험이 기준에 못 미쳐 보류.</strong><a href="../research/qfft-adaptive-reasoning.html#idea-candidates">연구 전체 보기</a></div>

<figure class="qd-fig" id="fig-1">
<a class="qd-view" href="../uploads/qfft/figures/2027-01-01-untried/check-before-value.svg" target="_blank" rel="noopener" aria-label="값을 적기 전에 확인하기 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2027-01-01-untried/check-before-value.svg" width="760" height="322" alt="값을 적기 전에 확인하기"></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2027-01-01-untried/check-before-value.svg" width="760" height="322" alt=""></span></a>
<figcaption><strong>그림 1. 값을 적은 뒤의 확인과 값을 적기 전의 확인.</strong> <a href="../uploads/qfft/figures/2027-01-01-untried/check-before-value.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

<div class="qp-example"><small>설명을 위해 만든 예</small><p><strong>문제.</strong> 200쪽짜리 책을 어제 40쪽 읽었고 오늘은 남은 쪽의 4분의 1을 읽었다. 오늘 읽은 쪽수는 몇 쪽인가? 정답은 40쪽이다.</p><p><strong>보통의 글.</strong> 200 ÷ 4 = 50이라고 적고 나서 되돌아가 확인한다.</p><p><strong>바꾼 글.</strong> ‘남은 쪽은 200에서 40을 뺀 수이므로 값은 50보다 작아야 한다’를 먼저 적고, 그다음에 160 ÷ 4 = 40을 적는다.</p></div>

<h2 id="problem">어떤 문제를 푸는가</h2>

긴 모델은 값을 먼저 적고 나서 확인하는데, 뒤에 쓰는 글은 이미 적힌 제 풀이에 끌린다. 첫 결과가 틀렸을 때 같은 틀린 결과를 다시 내는 비율은 LIMO QFFT에서 제 풀이가 보이면 54%, 보이지 않으면 17%이고, S1.1 QFFT에서는 54%와 19%이다. 확인을 값보다 먼저 하면 따라 적을 값이 아직 없으므로 이 끌림도 줄어들 것이라는 생각이다.

<h2 id="steps">무엇을 바꾸는가</h2>

1. 맞은 긴 풀이에서, 값을 적은 뒤 다른 계산을 하다가 그 값으로 되돌아오는 곳을 프로그램으로 찾는다.
2. 다른 큰 모델에게 질문과 그 값 앞까지의 글만 보여 주고, 어떤 계산이 그 값을 주는지와 수마다 어디에서 왔는지와 결과의 크기가 어떠해야 하는지를 60토큰 안에 쓰게 한다. 값은 보여 주지 않으므로 답을 보고 꾸민 확인이 되지 않는다.
3. 그 문장을 값 바로 앞에 넣고, 뒤에서 되돌아가던 부분은 지운다. 미리 말한 크기가 실제 값과 어긋나는 글은 버린다.
4. 확인을 앞에 둔 글, 같은 문장을 뒤에 둔 글, 모두 뺀 글로 한 번씩 학습한다. 앞과 뒤의 차이만을 이 방법의 효과로 본다.

새 학습: 필요함. 아직 하지 않았다.

<h2 id="papers">이미 있는 논문과 무엇이 다른가</h2>

<ul class="qp-papers"><li><a href="https://arxiv.org/abs/2405.16334">Devil's Advocate: Anticipatory Reflection for LLM Agents</a><small>arXiv 2405.16334</small><p><strong>같은 점.</strong> 행동을 하기 전에 무엇이 잘못될 수 있는지를 먼저 생각하게 한다.</p><p><strong>다른 점.</strong> 웹에서 일을 시키는 프롬프트 방법이며, 학습 글의 확인 문장을 옮기지 않는다.</p></li><li><a href="https://arxiv.org/abs/2602.07187">PreFlect: From Retrospective to Prospective Reflection in Large Language Model Agents</a><small>arXiv 2602.07187</small><p><strong>같은 점.</strong> 일이 끝난 뒤가 아니라 실행하기 전에 계획을 따져 고친다.</p><p><strong>다른 점.</strong> 여러 단계로 나누어 시키는 방법이고 학습이 없다.</p></li><li><a href="https://arxiv.org/abs/2505.00031">Learning to Plan Before Answering: Self-Teaching LLMs to Learn Abstract Plans for Problem Solving</a><small>arXiv 2505.00031</small><p><strong>같은 점.</strong> 풀이 앞에 먼저 적을 글을 만들어 함께 배우게 하고, 제 틀린 풀이를 돌아보며 그 글을 고친다.</p><p><strong>다른 점.</strong> 앞에 적는 것이 풀이 전체의 계획이고, 값 하나하나의 확인이 아니다.</p></li><li><a href="https://arxiv.org/abs/2404.09170">Distilling Reasoning Ability from Large Language Models with Adaptive Thinking</a><small>arXiv 2404.09170</small><p><strong>같은 점.</strong> 같은 내용을 답 앞에 둔 글과 답 뒤에 둔 글로 학습해 차례의 효과를 본다.</p><p><strong>다른 점.</strong> 차례를 바꾸는 것이 풀이 전체와 답이고, 확인 문장과 값이 아니다.</p></li><li><a href="https://arxiv.org/abs/2505.14582">Can Pruning Improve Reasoning? Revisiting Long-CoT Compression with Capability in Mind for Better Reasoning</a><small>arXiv 2505.14582</small><p><strong>같은 점.</strong> 학습 글에서 확인하는 부분을 손본다. 확인을 모두 지운 글로 배운 7B 모델의 정답률이 57.0%에서 63.0%로 오르고 토큰은 9.51% 줄었다고 보고한다.</p><p><strong>다른 점.</strong> 확인을 지울 뿐, 값 앞으로 옮기지 않는다.</p></li><li><a href="https://arxiv.org/abs/2607.14552">Answer-Conditioned Chains of Thought Degrade Verifiable-Reasoning Distillation in Large Language Models</a><small>arXiv 2607.14552</small><p><strong>같은 점.</strong> 풀이를 쓰는 모델에게 정답을 보여 주면, 그 글로 배운 모델이 MATH-500에서 16.2점 약해진다고 보고한다.</p><p><strong>다른 점.</strong> 확인하는 자리를 다루지 않는다. 이 보고 때문에 확인 문장을 쓰는 모델에게 값을 보여 주지 않는다.</p></li></ul>

<h2 id="measured">지금까지 잰 것</h2>

학습은 하지 않았고, 학습 전 모델에게 말로 시키는 첫 시험만 끝났다. 틀린 풀이를 처음으로 틀린 값이 나오기 바로 앞에서 잘라 이어 쓰게 했다. 틀린 풀이 182개를 여덟 번씩 이어 쓰게 하자 그냥 이어 쓰면 8.1%, 값 앞에 확인 문장을 넣으면 10.3%, 같은 문장을 틀린 값 뒤에 넣으면 5.6%가 맞는 답으로 끝났다. 앞에 넣은 것과 그냥 이어 쓴 것의 차이는 +2.2점(95% 구간 +0.2에서 +4.3)으로, 미리 정한 기준인 5점에 못 미쳤다. 맞은 풀이 182개에서는 94.8%가 93.6%로 바뀌어 잃은 것이 거의 없었다. 모델은 확인하자는 문장을 두고도 대개 하던 계산을 그대로 이었으므로, 가르쳤을 때의 효과는 아직 모른다.

<h2 id="test">첫 시험과 그만둘 기준</h2>

첫 시험이 기준에 못 미쳤으므로 지금은 학습 차례에 올리지 않는다. 다만 첫 시험에서 글을 자른 자리는 이미 늦은 곳이어서, 그냥 이어 써도 대부분 같은 틀린 값이 나왔다. 새 문항에서 여러 번 이어 써 보아 맞을 가능성이 크게 떨어지는 줄을 찾고, 그 앞에 확인을 두는 시험을 한 번만 더 해 볼 수 있다. 여기서도 5점을 넘지 못하면 완전히 접는다. 넘으면 확인을 앞에 둔 글과 뒤에 둔 글로 한 번씩 학습해, 앞에 둔 쪽의 정답률이 1점 이상 높지 않으면 접는다. 비교할 값은 아래와 같다.

| 여섯 벤치마크, 문항마다 답 4개 (정답률 % / 평균 토큰) | LIMO | S1.1 |
|---|---:|---:|
| 표준 SFT | 79.8 / 4,567 | 80.9 / 4,836 |
| QFFT | 79.8 / 2,922 | 80.1 / 1,941 |

<h2 id="risk">안 될 수 있는 이유</h2>

값 앞에는 확인할 것이 아직 없어, 그저 더 자세한 풀이가 될 수 있다. 첫 시험의 답을 보면 틀린 길은 틀린 숫자가 나오기 전에 이미 정해져 있는 경우가 많았다. 첫 답 뒤에 되돌아보는 글이 많은 자료로 배울수록 첫 답이 더 정확해진다는 보고가 있어(2510.08308의 5쪽), 뒤의 확인을 옮기면 이 이득을 잃을 수 있다. 큰 모델이 쓴 문장 자체가 실력을 보태는 효과도 섞인다.

<h2 id="search">찾아본 범위</h2>

이 구성은 **논문 원문 약 1,200편과 지금까지의 연구 기록에서 찾지 못했다.** 웹 검색으로는 확인하지 못했고, 같은 생각을 다른 말로 쓴 논문은 놓쳤을 수 있다. 그래서 ‘처음’이라고 쓰지 않는다. 논문으로 쓰기 전에 검색을 다시 한다.

[아직 시도된 적을 찾지 못한 방법 전체](2027-01-01-b-untried-methods.html) · [QFFT 연구 전체](../research/qfft-adaptive-reasoning.html)
