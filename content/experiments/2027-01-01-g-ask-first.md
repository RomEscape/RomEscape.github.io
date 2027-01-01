---
title: 새로 학습하기 전에 그 결과를 미리 알 수 있을까?
method_name: 새로 학습하기 전에 이미 배운 모델에게 먼저 묻기
date: 2027-01-01
project: QFFT
status: 진행 중
idea: 후보
idea_rank: 10
published: true
rank_reason: 학습 글에서 어떤 부분을 빼면 답이 얼마나 짧아지는지를, 새로 학습하지 않고 이미 배운 모델에게 그 부분 없이 물어서 미리 알아내는 방법이다. 이미 아는 결과 열두 개와 토큰 비가 0.12 이하로 맞음.
summary: 학습 글에서 어떤 부분을 빼면 답이 얼마나 짧아지는지를, 새로 학습하지 않고 이미 배운 모델에게 그 부분 없이 물어서 미리 알아내는 방법이다.
---

<div class="qp-note"><strong>2027년 1월 1일 기록 · 이미 아는 결과 열두 개와 토큰 비가 0.12 이하로 맞음.</strong><a href="../research/qfft-adaptive-reasoning.html#idea-candidates">연구 전체 보기</a></div>

<figure class="qd-fig" id="fig-1">
<a class="qd-view" href="../uploads/qfft/figures/2027-01-01-untried/ask-first.svg" target="_blank" rel="noopener" aria-label="새로 학습하기 전에 이미 배운 모델에게 먼저 묻기 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2027-01-01-untried/ask-first.svg" width="760" height="482" alt="새로 학습하기 전에 이미 배운 모델에게 먼저 묻기"></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2027-01-01-untried/ask-first.svg" width="760" height="482" alt=""></span></a>
<figcaption><strong>그림 1. 묻는 순서와, 묻기만 해서 얻은 예측이 실제와 맞은 정도.</strong> <a href="../uploads/qfft/figures/2027-01-01-untried/ask-first.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

<div class="qp-example"><small>실제로 잰 예</small><p><strong>LIMO.</strong> 표준 SFT는 답 하나에 평균 4,567토큰을 쓴다. 지시문과 혼잣말 첫 문장 없이 물으면 2,814토큰이고, 비는 0.62다. 새로 학습한 QFFT는 2,922토큰으로 비가 0.64다.</p><p><strong>S1.1.</strong> 묻기만 해서 얻은 비는 0.48이고 QFFT의 비는 0.40이다. LIMO보다 더 어긋났다.</p></div>

<h2 id="problem">어떤 문제를 푸는가</h2>

무엇을 빼고 가르칠지 정하려면 지금은 경우마다 새로 학습해야 한다. LIMO로 한 여덟 학습에서는 질문, 지시문, 첫 단어 가운데 둘 이상이 들어 있으면 답이 늘 길었고, 하나 이하면 길이가 난이도를 따랐다. 그런데 표준 SFT(LIMO 79.8%에 4,567토큰, S1.1 80.9%에 4,836토큰)에게 지시문과 혼잣말 첫 문장 없이 묻기만 해도 80.8%에 2,814토큰과 80.3%에 2,303토큰이 나왔다. 이 값은 새로 학습한 QFFT의 79.8%에 2,922토큰, 80.1%에 1,941토큰과 가깝다.

<h2 id="steps">무엇을 바꾸는가</h2>

1. 학습 글의 모든 부분을 넣고 한 번 학습한 모델을 둔다.
2. 정답을 쓰지 않는 128문항에서 한 부분씩 빼고 물어, 난이도마다 토큰과 다시 확인하는 비율을 센다. 답을 상자에 쓰라는 문장은 늘 남기는데, 이것까지 빼면 예측이 맞지 않았다.
3. 어떤 형식을 고를지 정하는 규칙과 예측한 토큰을 학습하기 전에 적어 둔다.
4. 고른 형식으로 한 번만 학습해 예측과 견준다.
5. 더 나아가 글의 종류마다 뜻 없는 꼬리표를 붙여 한 번에 학습한 뒤, 꼬리표를 바꾸어 물어 종류마다 따로 학습한 결과를 미리 읽는다. 이 부분은 아직 시험하지 않았다.

새 학습: 필요 없음.

<h2 id="papers">이미 있는 논문과 무엇이 다른가</h2>

<ul class="qp-papers"><li><a href="https://arxiv.org/abs/1806.10758">A Benchmark for Interpretability Methods in Deep Neural Networks</a><small>arXiv 1806.10758</small><p><strong>같은 점.</strong> 입력의 한 부분을 뺀 효과를 어떻게 재야 하는지를 다룬다.</p><p><strong>다른 점.</strong> 뺀 뒤에 다시 학습해야만 믿을 수 있다고 반대쪽을 주장한다. 그림 분류에서 쟀다.</p></li><li><a href="https://arxiv.org/abs/2510.05024">Inoculation Prompting: Instructing LLMs to misbehave at train-time improves test-time alignment</a><small>arXiv 2510.05024</small><p><strong>같은 점.</strong> 학습하기 전에 모델에게 물어본 값으로 학습에 넣을 프롬프트를 고른다.</p><p><strong>다른 점.</strong> 원하지 않는 행동을 끌어내는 세기로 고른다. 새 학습이 낼 답의 길이를 미리 말하지 않는다.</p></li><li><a href="https://arxiv.org/abs/1708.05344">SMASH: One-Shot Model Architecture Search through HyperNetworks</a><small>arXiv 1708.05344</small><p><strong>같은 점.</strong> 한 번 학습해 여러 후보를 견준 뒤 고른 하나만 제대로 학습한다.</p><p><strong>다른 점.</strong> 신경망의 구조를 고르는 일이며, 학습 글의 형식을 고르지 않는다.</p></li><li><a href="https://arxiv.org/abs/2410.15661">Scalable Data Ablation Approximations for Language Models through Modular Training and Merging</a><small>arXiv 2410.15661</small><p><strong>같은 점.</strong> 어떤 자료를 뺀 학습의 결과를 모두 학습하지 않고 어림한다.</p><p><strong>다른 점.</strong> 자료 묶음마다 모델을 따로 학습해 가중치를 평균한다. 이미 배운 모델에게 묻지 않는다.</p></li></ul>

<h2 id="measured">지금까지 잰 것</h2>

두 자료와 여섯 벤치마크로 이루어진 열두 칸에서, 묻기만 해서 얻은 토큰 비와 발표된 QFFT의 토큰 비가 모두 0.12 안에서 맞았다. 다만 이미 아는 결과를 나중에 맞추어 본 것이고, 아직 하지 않은 학습을 미리 맞힌 적은 없다. 꼬리표 부분은 재지 않았다.

<h2 id="test">첫 시험과 그만둘 기준</h2>

아직 하지 않은 S1.1의 두 학습(지시문만 뺀 것과 첫 단어만 뺀 것)의 토큰 비를 먼저 적어 두고 학습한다. 적어 둔 비와 실제 비의 차이가 0.12를 넘으면 접는다. 꼬리표는 LIMO 글과 S1.1 글에 서로 다른 꼬리표를 붙여 한 번 학습하고, 꼬리표를 바꾸어 물은 토큰의 비가 두 QFFT의 비인 0.66에서 0.10 넘게 벗어나면 접는다. 비교할 값은 아래와 같다.

| 여섯 벤치마크, 문항마다 답 4개 (정답률 % / 평균 토큰) | LIMO | S1.1 |
|---|---:|---:|
| 표준 SFT | 79.8 / 4,567 | 80.9 / 4,836 |
| QFFT | 79.8 / 2,922 | 80.1 / 1,941 |

<h2 id="risk">안 될 수 있는 이유</h2>

정답률이나 토큰을 바꾸는 방법이 아니라 학습 횟수를 아끼는 도구이다. 질문은 물을 때 뺄 수 없으므로, 질문을 빼는 효과는 미리 알 수 없다. 습관이 남아 있는 다른 부분으로 옮겨 가면 예측이 빗나간다. 꼬리표 자체가 긴 답을 켜는 스위치가 되면 모든 꼬리표에서 답이 길게 나온다.

<h2 id="search">찾아본 범위</h2>

이 구성은 **논문 원문 약 1,200편과 지금까지의 연구 기록에서 찾지 못했다.** 웹 검색으로는 확인하지 못했고, 같은 생각을 다른 말로 쓴 논문은 놓쳤을 수 있다. 그래서 ‘처음’이라고 쓰지 않는다. 논문으로 쓰기 전에 검색을 다시 한다.

[아직 시도된 적을 찾지 못한 방법 전체](2027-01-01-b-untried-methods.html) · [QFFT 연구 전체](../research/qfft-adaptive-reasoning.html)
