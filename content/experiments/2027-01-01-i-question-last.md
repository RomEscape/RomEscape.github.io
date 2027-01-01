---
title: 질문을 버리지 않고 풀이 뒤에 놓고 배우면 어떨까?
method_name: 질문을 풀이 뒤에 놓고 배우기
date: 2027-01-01
project: QFFT
status: 계획
idea: 후보
idea_rank: 12
published: true
rank_reason: 질문을 버리는 QFFT와 달리 질문을 풀이 뒤에 놓고 함께 가르쳐, 긴 습관이 묶일 것은 앞에 남기지 않으면서 제 풀이가 어떤 질문에 답한 글인지도 배우게 하는 방법이다. 아직 재지 않음.
summary: 질문을 버리는 QFFT와 달리 질문을 풀이 뒤에 놓고 함께 가르쳐, 긴 습관이 묶일 것은 앞에 남기지 않으면서 제 풀이가 어떤 질문에 답한 글인지도 배우게 하는 방법이다.
---

<div class="qp-note"><strong>2027년 1월 1일 기록 · 아직 재지 않음.</strong><a href="../research/qfft-adaptive-reasoning.html#idea-candidates">연구 전체 보기</a></div>

<figure class="qd-fig" id="fig-1">
<a class="qd-view" href="../uploads/qfft/figures/2027-01-01-untried/question-last.svg" target="_blank" rel="noopener" aria-label="질문을 풀이 뒤에 놓고 배우기 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2027-01-01-untried/question-last.svg" width="760" height="340" alt="질문을 풀이 뒤에 놓고 배우기"></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2027-01-01-untried/question-last.svg" width="760" height="340" alt=""></span></a>
<figcaption><strong>그림 1. 표준 SFT, QFFT, 새 방법의 학습 글.</strong> <a href="../uploads/qfft/figures/2027-01-01-untried/question-last.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

<div class="qp-example"><small>설명을 위해 만든 예</small><p><strong>문제.</strong> 한 변의 길이가 6인 정사각형의 둘레를 구하라. 정답은 24다.</p><p><strong>어긋난 풀이.</strong> 모델이 6 × 6 = 36으로 넓이를 답했다.</p><p><strong>이 방법.</strong> 이 풀이 뒤에 질문을 놓으면 ‘정사각형’은 쉽게 맞히지만 ‘둘레’는 ‘넓이’에 밀려 확률이 낮다. 그래서 ‘둘레를 구하라’를 다시 적고 6 × 4 = 24로 이어 푼다.</p></div>

<h2 id="problem">어떤 문제를 푸는가</h2>

긴 습관은 풀이 앞에 늘 붙어 있는 글에 묶인다. 지시문과 혼잣말 첫 문장이 있으면 답의 95%에서 99%가 다시 확인했고, 같은 가중치에 그것 없이 물으면 난이도에 따라 LIMO는 40%에서 86%, S1.1은 9%에서 73%였다. QFFT는 질문까지 버려 이 묶임을 피하지만, 풀이가 질문에 맞는지를 배울 기회도 함께 버린다. 조건을 잘못 읽은 답이 의심받지 않는 문제는 그대로 남는다.

<h2 id="steps">무엇을 바꾸는가</h2>

1. 풀이, 구분 표시, 질문의 차례로 학습 글을 만든다. 풀이 앞에는 아무것도 두지 않는다.
2. 그 밖의 것은 QFFT와 똑같이 학습한다. 모델은 풀이를 쓰는 법과 함께, 풀이만 보고 질문을 맞히는 법을 배운다.
3. 쓸 때는 평소처럼 질문을 주고 답 하나를 쓴다. 다 쓴 뒤 풀이만 따로 읽히고 뒤에 진짜 질문을 놓아, 풀이가 있을 때와 없을 때 구절마다 맞힐 확률이 얼마나 달라지는지를 잰다.
4. 풀이 때문에 오히려 맞히기 어려워진 구절이 기준을 넘으면, 그 구절을 글자 그대로 적고 한 번만 이어서 푼다. 기준은 정답을 보지 않는 128문항에서 5%가 걸리도록 한 번 정한다.

새 학습: 필요함. 아직 하지 않았다.

<h2 id="papers">이미 있는 논문과 무엇이 다른가</h2>

<ul class="qp-papers"><li><a href="https://arxiv.org/abs/2308.06259">Self-Alignment with Instruction Backtranslation</a><small>arXiv 2308.06259</small><p><strong>같은 점.</strong> 답을 앞에, 지시를 뒤에 놓고 그 답에 어울리는 지시를 맞히도록 학습한다.</p><p><strong>다른 점.</strong> 학습 자료를 더 만들려고 따로 둔 모델이다. 한 모델이 긴 풀이와 질문을 한 글에서 함께 배우지 않는다.</p></li><li><a href="https://arxiv.org/abs/2411.19865">Reverse Thinking Makes LLMs Stronger Reasoners</a><small>arXiv 2411.19865</small><p><strong>같은 점.</strong> 질문에서 답으로 가는 글과 답에서 거꾸로 가는 글을 한 모델에게 함께 가르친다.</p><p><strong>다른 점.</strong> 늘 질문이 앞에 있고, 거꾸로 된 질문은 따로 만든 다른 과제이다. 풀이 앞을 비워 길이를 난이도에 맡기려는 것이 아니다.</p></li><li><a href="https://arxiv.org/abs/2507.01335">LEDOM: Reverse Language Model</a><small>arXiv 2507.01335</small><p><strong>같은 점.</strong> 답에서 질문을 되맞히는 확률로 풀이가 맞는지를 가린다.</p><p><strong>다른 점.</strong> 글을 거꾸로 읽는 모델을 따로 학습하고, 여러 답 가운데 하나를 고르는 데 쓴다.</p></li><li><a href="https://arxiv.org/abs/2405.14092">Large Language Models Can Self-Correct with Key Condition Verification</a><small>arXiv 2405.14092</small><p><strong>같은 점.</strong> 질문의 핵심 조건 하나를 가리고 제 답을 넣어 그 조건을 되맞히게 해, 답이 맞는지 확인한다.</p><p><strong>다른 점.</strong> 프롬프트로 여러 번 묻고 고치는 방법이다. 질문을 풀이 뒤에 둔 글로 학습하지 않는다.</p></li><li><a href="https://arxiv.org/abs/2412.02626">Time-Reversal Provides Unsupervised Feedback to LLMs</a><small>arXiv 2412.02626</small><p><strong>같은 점.</strong> 답이 주어졌을 때 질문이 나올 확률로 답에 점수를 매긴다.</p><p><strong>다른 점.</strong> 여러 답의 차례를 다시 매기는 데 쓴다. 한 답 안에서 어긋난 구절을 찾아 이어 풀지 않는다.</p></li><li><a href="https://arxiv.org/abs/2508.14460">DuPO: Enabling Reliable LLM Self-Verification via Dual Preference Optimization</a><small>arXiv 2508.14460</small><p><strong>같은 점.</strong> 수학 풀이에서 질문의 가려진 부분을 되살리게 하고, 잘 되살아나는지를 학습의 점수로 쓴다.</p><p><strong>다른 점.</strong> 푸는 과제와 되살리는 과제를 따로 준다. 풀이 앞을 비워 둔 한 편의 글로 둘을 함께 가르치지 않는다.</p></li><li><a href="https://arxiv.org/abs/2602.06600">Echoes as Anchors: Probabilistic Costs and Attention Refocusing in LLM Reasoning</a><small>arXiv 2602.06600</small><p><strong>같은 점.</strong> 첫 풀이 뒤에 질문을 다시 놓고 이어 쓰게 한다.</p><p><strong>다른 점.</strong> 언제나 질문 전체를 놓는다. 어긋난 구절이 있는지 재지 않고, 학습 글의 차례도 바꾸지 않는다.</p></li></ul>

<h2 id="measured">지금까지 잰 것</h2>

이 학습은 아직 하지 않았다. 따로 학습하지 않은 모델로 풀이에서 질문을 되맞히게 했을 때는 맞은 풀이와 틀린 풀이를 거의 가르지 못했다. 그래서 가르쳐야 생기는 솜씨라고 보지만, 가르치면 생긴다는 증거는 아직 없다.

<h2 id="test">첫 시험과 그만둘 기준</h2>

LIMO로 한 번 학습해, 난이도 1에서 3까지의 문제에서 토큰이 QFFT의 1.15배를 넘으면 접는다. 같은 문제의 맞은 풀이와 틀린 풀이를 짝지어, 맞은 풀이에서 질문이 더 잘 되살아나는 짝이 58%에 못 미쳐도 접는다. 이때 질문을 옮겨 적은 문장은 풀이에서 빼고 잰다. 둘 다 넘으면 여섯 벤치마크에서 이어 푼 판의 정답률이 QFFT보다 0.5점 이상 높지 않으면 접는다. 비교할 값은 아래와 같다.

| 여섯 벤치마크, 문항마다 답 4개 (정답률 % / 평균 토큰) | LIMO | S1.1 |
|---|---:|---:|
| 표준 SFT | 79.8 / 4,567 | 80.9 / 4,836 |
| QFFT | 79.8 / 2,922 | 80.1 / 1,941 |

<h2 id="risk">안 될 수 있는 이유</h2>

길이는 QFFT와 비슷하고 정답률의 이득은 거의 없을 수 있다. 풀이 첫머리에는 질문을 옮겨 적은 문장이 있어, 되맞히기가 베끼기로 끝나기 쉽다. 반대로 풀이에는 질문을 되살릴 정보가 모자란 경우가 많다는 지적도 있다(2508.14460의 2쪽). 짧은 질문 천 개 안팎으로는 배울 거리가 적고, 계산만 틀린 풀이는 질문과 어긋나지 않아 걸리지 않는다.

<h2 id="search">찾아본 범위</h2>

이 구성은 **논문 원문 약 1,200편과 지금까지의 연구 기록에서 찾지 못했다.** 웹 검색으로는 확인하지 못했고, 같은 생각을 다른 말로 쓴 논문은 놓쳤을 수 있다. 그래서 ‘처음’이라고 쓰지 않는다. 논문으로 쓰기 전에 검색을 다시 한다.

[아직 시도된 적을 찾지 못한 방법 전체](2027-01-01-b-untried-methods.html) · [QFFT 연구 전체](../research/qfft-adaptive-reasoning.html)
