---
title: 말투와 다시 확인을 떼어 가르치면 필요할 때만 확인할까?
method_name: 말투와 다시 확인을 엇갈리게 섞어 배우기
date: 2027-01-01
project: QFFT
status: 계획
idea: 후보
idea_rank: 8
published: true
rank_reason: 혼잣말로 쓴 풀이와 설명하듯 쓴 풀이에 다시 확인하는 글과 그렇지 않은 글을 같은 비율로 섞어, 말투만 보고는 다시 확인할지를 알 수 없게 가르치는 방법이다. 아직 재지 않음.
summary: 혼잣말로 쓴 풀이와 설명하듯 쓴 풀이에 다시 확인하는 글과 그렇지 않은 글을 같은 비율로 섞어, 말투만 보고는 다시 확인할지를 알 수 없게 가르치는 방법이다.
---

<div class="qp-note"><strong>2027년 1월 1일 기록 · 아직 재지 않음.</strong><a href="../research/qfft-adaptive-reasoning.html#idea-candidates">연구 전체 보기</a></div>

<figure class="qd-fig" id="fig-1">
<a class="qd-view" href="../uploads/qfft/figures/2027-01-01-untried/crossed-voices.svg" target="_blank" rel="noopener" aria-label="말투와 다시 확인을 엇갈리게 섞어 배우기 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2027-01-01-untried/crossed-voices.svg" width="760" height="350" alt="말투와 다시 확인을 엇갈리게 섞어 배우기"></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2027-01-01-untried/crossed-voices.svg" width="760" height="350" alt=""></span></a>
<figcaption><strong>그림 1. 말투만 보아도 확인할지 알 수 있는 자료와 그렇지 않은 자료.</strong> <a href="../uploads/qfft/figures/2027-01-01-untried/crossed-voices.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

<div class="qp-example"><small>설명을 위해 만든 예</small><p><strong>엇갈리게 섞은 자료.</strong> 1번 문제에는 혼잣말이면서 확인이 있는 글, 2번에는 혼잣말인데 확인이 없는 글, 3번에는 설명하는 글인데 확인이 있는 글, 4번에는 설명하면서 확인이 없는 글을 둔다.</p><p><strong>견주는 자료.</strong> 1번과 4번 같은 글만 넣는다. 두 자료의 분량은 같고, 말투가 확인을 미리 알려 주는지만 다르다.</p></div>

<h2 id="problem">어떤 문제를 푸는가</h2>

지시문과 혼잣말 첫 문장이 함께 있으면 답의 95%에서 99%가 난이도와 상관없이 다시 확인했다. 그런데 설명만 하는 첫 풀이 뒤에서는 S1.1 모델의 13.5%, LIMO 모델의 44.8%만 다시 확인했다. 말투가 다시 확인을 켜고 끄는 스위치가 되어 있다면, 쉬운 문제에서는 쓸데없이 확인하고 정작 확인이 필요한 답은 지나칠 수 있다.

<h2 id="steps">무엇을 바꾸는가</h2>

1. 같은 1,000문제를 한 모델은 혼잣말로, 다른 모델은 설명하듯 길게 푼 공개 자료에서 두 글이 모두 정답인 문제만 남긴다.
2. 글마다 제 결과가 처음 나오는 곳에서 자르고 마무리 문장만 붙인 글과 자르지 않은 글을 만든다. 말투 두 가지와 다시 확인의 있고 없음을 짝지으면 네 가지 글이 된다.
3. 문제마다 네 가지 가운데 하나를 제비로 뽑는다. 그러면 말투를 보아도 뒤에 다시 확인이 있을지 알 수 없다.
4. 질문과 지시문 없이 QFFT처럼 학습한다. 혼잣말은 늘 다시 확인하고 설명은 늘 하지 않는 글도 같은 분량으로 만들어 한 번 더 학습하고, 둘을 견준다.

새 학습: 필요함. 아직 하지 않았다.

<h2 id="papers">이미 있는 논문과 무엇이 다른가</h2>

<ul class="qp-papers"><li><a href="https://arxiv.org/abs/2601.06002">The Molecular Structure of Thought: Mapping the Topology of Long Chain-of-Thought Reasoning</a><small>arXiv 2601.06002</small><p><strong>같은 점.</strong> 긴 풀이의 낱말을 지우거나 바꾸어 학습해도 되돌아보는 행동이 남아 있으면 성적이 비슷하다고 보고한다. 겉의 말과 행동을 떼어 보는 점이 같다.</p><p><strong>다른 점.</strong> 낱말을 바꾼 글과 그대로인 글로 따로 학습해 견준다. 한 학습 자료 안에서 말투와 다시 확인을 네 가지로 고르게 섞지 않는다.</p></li><li><a href="https://arxiv.org/abs/2612.10488">Style, Not Capability: Question-Type Invariance Reveals What Distillation Transfers</a><small>arXiv 2612.10488</small><p><strong>같은 점.</strong> 풀이를 쓴 모델과 답을 쓴 모델을 엇갈리게 짝지어 학습하고, 능력보다 글의 꾸밈새가 옮겨 갔다고 보고한다.</p><p><strong>다른 점.</strong> 칸마다 따로 학습한 모델을 채점이 무엇에 속는지 보려고 견준다. 다시 확인하는 버릇이나 답의 길이를 다루지 않는다.</p></li><li><a href="https://arxiv.org/abs/2505.03469">Long-Short Chain-of-Thought Mixture Supervised Fine-Tuning Eliciting Efficient Reasoning in Large Language Models</a><small>arXiv 2505.03469</small><p><strong>같은 점.</strong> 긴 글과 짧은 글을 섞어 학습해 답의 길이를 줄인다.</p><p><strong>다른 점.</strong> 짧은 글은 긴 글을 고쳐 쓴 것이다. 말투와 다시 확인이 함께 다니지 않게 맞추지는 않는다.</p></li><li><a href="https://arxiv.org/abs/2604.01702">On the Role of Reasoning Patterns in the Generalization Discrepancy of Long Chain-of-Thought Supervised Fine-Tuning</a><small>arXiv 2604.01702</small><p><strong>같은 점.</strong> 같은 문제를 두 모델이 푼 글로 따로 학습해, 글을 쓰는 방식이 성적을 바꾼다는 것을 보인다.</p><p><strong>다른 점.</strong> 곁가지가 많은 글을 걸러 내는 방법이며, 두 글쓴이의 말투를 섞지 않는다.</p></li><li><a href="https://arxiv.org/abs/2110.14503">Simple data balancing achieves competitive worst-group-accuracy</a><small>arXiv 2110.14503</small><p><strong>같은 점.</strong> 겉모습과 답이 함께 다니지 않도록 자료를 고르게 맞추는 원리이다.</p><p><strong>다른 점.</strong> 그림과 짧은 글을 분류하는 문제에서 쓴 것이고, 긴 풀이의 말투에는 쓰지 않았다.</p></li></ul>

<h2 id="measured">지금까지 잰 것</h2>

이 학습은 아직 하지 않았다. 근거는 위에 적은 다시 확인 비율이며, 이 연결이 학습 글에서 왔다는 증명은 아니다. 같은 글로 배운 다른 공개 모델에서는 혼잣말이 없는 답도 적지 않게 다시 확인해, 근거가 처음 생각보다 약하다.

<h2 id="test">첫 시험과 그만둘 기준</h2>

학습 없이 먼저 본다. S1.1 모델이 설명하듯 썼지만 틀린 첫 풀이 뒤에 같은 뜻의 확인 문장을 한 번은 설명하는 말투로, 한 번은 혼잣말로 넣고 이어 쓰게 한다. 설명하는 말투가 혼잣말의 절반만큼도 고치지 못하면 접는다. 넘으면 엇갈리게 섞은 학습과 짝지은 학습을 견주어, 같은 토큰에서 정답률이 0.5점 이상 높지도 않고 같은 정답률에서 토큰이 0.8배 아래로 내려가지도 않으면 접는다. 비교할 값은 아래와 같다.

| 여섯 벤치마크, 문항마다 답 4개 (정답률 % / 평균 토큰) | LIMO | S1.1 |
|---|---:|---:|
| 표준 SFT | 79.8 / 4,567 | 80.9 / 4,836 |
| QFFT | 79.8 / 2,922 | 80.1 / 1,941 |

<h2 id="risk">안 될 수 있는 이유</h2>

말투가 쓸모 있는 신호였다면 이 방법은 그 신호를 망가뜨린다. 난이도와 상관없이 절반만 확인하는 버릇을 가르칠 수도 있다. 첫 결과에서 자른 글로 배우면 첫 답 자체가 약해진다는 보고도 있다(2510.08308의 5쪽). 말투와 글쓴이의 실력도 나눌 수 없다. 다른 논문의 값에서 설명하듯 쓴 글로 배운 모델과 혼잣말 글로 배운 모델은 AIME24에서 56.7%로 같았지만, AIME25에서는 26.7%와 60.0%로 갈렸다(2506.04178의 33쪽).

<h2 id="search">찾아본 범위</h2>

이 구성은 **논문 원문 약 1,200편과 지금까지의 연구 기록에서 찾지 못했다.** 웹 검색으로는 확인하지 못했고, 같은 생각을 다른 말로 쓴 논문은 놓쳤을 수 있다. 그래서 ‘처음’이라고 쓰지 않는다. 논문으로 쓰기 전에 검색을 다시 한다.

[아직 시도된 적을 찾지 못한 방법 전체](2027-01-01-b-untried-methods.html) · [QFFT 연구 전체](../research/qfft-adaptive-reasoning.html)
