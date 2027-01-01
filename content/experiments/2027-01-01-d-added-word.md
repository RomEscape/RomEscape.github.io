---
title: 문제를 옮겨 적다가 보탠 말 때문에 틀렸는지 알아낼 수 있을까?
method_name: 내가 보탠 말에 계산이 매달렸는지 보기
date: 2027-01-01
project: QFFT
status: 계획
idea: 후보
idea_rank: 7
published: true
rank_reason: 모델이 질문의 조건을 제 말로 옮겨 적으면서 보탠 말이나 빠뜨린 말이 있고 바로 그 말 때문에 그런 계산이 나왔을 때에만, 질문의 원래 구절을 그대로 적고 이어서 풀게 하는 방법이다. 아직 재지 않음.
summary: 모델이 질문의 조건을 제 말로 옮겨 적으면서 보탠 말이나 빠뜨린 말이 있고 바로 그 말 때문에 그런 계산이 나왔을 때에만, 질문의 원래 구절을 그대로 적고 이어서 풀게 하는 방법이다.
---

<div class="qp-note"><strong>2027년 1월 1일 기록 · 아직 재지 않음.</strong><a href="../research/qfft-adaptive-reasoning.html#idea-candidates">연구 전체 보기</a></div>

<figure class="qd-fig" id="fig-1">
<a class="qd-view" href="../uploads/qfft/figures/2027-01-01-untried/added-word.svg" target="_blank" rel="noopener" aria-label="내가 보탠 말에 계산이 매달렸는지 보기 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2027-01-01-untried/added-word.svg" width="760" height="402" alt="내가 보탠 말에 계산이 매달렸는지 보기"></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2027-01-01-untried/added-word.svg" width="760" height="402" alt=""></span></a>
<figcaption><strong>그림 1. 보탠 말 하나가 틀린 계산을 만드는 모습과 그 말을 찾는 순서.</strong> <a href="../uploads/qfft/figures/2027-01-01-untried/added-word.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

<div class="qp-example"><small>설명을 위해 만든 예</small><p><strong>문제.</strong> 사과가 12개씩 든 상자가 5개 있고 그중 3상자를 팔았다. 남은 사과는 몇 개인가? 정답은 24개다.</p><p><strong>잘못 옮긴 풀이.</strong> 모델이 ‘상자마다 3개를 팔았다’고 옮겨 적고 12 − 3 = 9, 9 × 5 = 45라고 쓴다.</p><p><strong>찾는 법.</strong> ‘마다’를 빼고 다시 읽히면 문제의 문장은 더 잘 나오고 12 − 3이라는 계산은 나오기 어려워진다. 그러면 문제의 문장을 그대로 적고 5 − 3 = 2, 2 × 12 = 24로 이어 푼다.</p></div>

<h2 id="problem">어떤 문제를 푸는가</h2>

쉬운 문제를 잃는 두 길 가운데 하나는 앞에서 조건을 잘못 읽고 끝까지 의심하지 않는 것이다. 두 번 풀라고 말로 시켰을 때 둘째 결과는 388번 가운데 387번이 첫 결과와 같았다. 어디서 다시 확인해야 하는지를 완벽하게 안다고 해도 정답률은 LIMO에서 0점, S1.1에서 많아야 1점 오른다. 그래서 전체를 다시 푸는 대신, 조건을 옮겨 적은 문장 하나를 들여다본다.

<h2 id="steps">무엇을 바꾸는가</h2>

1. 질문에 나온 수가 계산에 처음 쓰이는 자리에서, 모델이 그 수를 넣어 앞서 적은 문장과 질문의 구절을 나란히 놓는다.
2. 적은 문장에서 낱말을 한두 개씩 빼 보며, 그 문장에서 질문의 구절이 나올 확률이 오르는지를 잰다. 오르면 그 말은 모델이 보탠 말이고, 질문 쪽의 낱말을 빼서 같은 일을 하면 빠뜨린 말을 찾는다.
3. 찾은 말을 빼면 방금 쓴 계산의 확률이 크게 떨어지는지를 잰다. 크게 떨어지면 그 계산은 보탠 말에 매달려 있다.
4. 둘 다 걸릴 때에만 질문의 구절을 글자 그대로 계산 뒤에 적고 이어서 푼다. 기준은 정답을 보지 않는 128문항에서 답의 5%가 걸리도록 모델마다 한 번 정한다.

새 학습: 필요 없음.

<h2 id="papers">이미 있는 논문과 무엇이 다른가</h2>

<ul class="qp-papers"><li><a href="https://arxiv.org/abs/2203.01927">As Little as Possible, as Much as Necessary: Detecting Over- and Undertranslations with Contrastive Conditioning</a><small>arXiv 2203.01927</small><p><strong>같은 점.</strong> 낱말을 빼고 반대쪽 글의 확률이 오르는지를 보아, 번역에서 보탠 말과 빠뜨린 말을 찾는다. 이 방법의 두 번째 단계는 여기에서 왔다.</p><p><strong>다른 점.</strong> 번역에 쓴 것이고, 그 말이 계산을 바꾸었는지는 보지 않는다. 보탠 말이라고 찾은 것 가운데 맞은 비율이 4.0%와 1.7%로 낮았으므로, 계산이 매달렸는지를 함께 보아야 한다.</p></li><li><a href="https://arxiv.org/abs/2305.11499">RCoT: Detecting and Rectifying Factual Inconsistency in Reasoning by Reversing Chain-of-Thought</a><small>arXiv 2305.11499</small><p><strong>같은 점.</strong> 풀이에서 질문을 거꾸로 만들어 조건마다 견주고, 어긋난 조건을 알려 주어 고치게 한다.</p><p><strong>다른 점.</strong> 모델에게 여러 번 물어보는 방법이다. 낱말을 빼 보거나 계산이 그 낱말에 매달렸는지를 재지 않는다.</p></li><li><a href="https://arxiv.org/abs/2108.13134">Factual Consistency Evaluation for Text Summarization via Counterfactual Estimation</a><small>arXiv 2108.13134</small><p><strong>같은 점.</strong> 낱말을 가린 글과 그대로인 글에서 확률을 견주어, 쓴 글이 원문에 맞는지를 잰다.</p><p><strong>다른 점.</strong> 요약문에 점수를 매기는 데 쓰며, 풀이를 고치지 않는다.</p></li><li><a href="https://arxiv.org/abs/2409.00729">ContextCite: Attributing Model Generation to Context</a><small>arXiv 2409.00729</small><p><strong>같은 점.</strong> 앞글의 일부를 빼 보고, 뒤에 나온 문장의 확률이 얼마나 달라지는지로 그 문장의 근거를 찾는다.</p><p><strong>다른 점.</strong> 근거를 찾는 도구이다. 질문과 어긋나게 보탠 말을 가려내거나, 그 구절을 다시 적어 이어 풀게 하지는 않는다.</p></li></ul>

<h2 id="measured">지금까지 잰 것</h2>

아직 재지 않았다. 가까운 시험 하나는 실패했다. 질문 전체가 풀이에서 얼마나 잘 나오는지를 따로 학습하지 않은 모델로 재었더니, 맞은 풀이와 틀린 풀이를 거의 가르지 못했다. 그래서 질문 전체가 아니라 낱말 하나와 계산 하나의 관계를 본다.

<h2 id="test">첫 시험과 그만둘 기준</h2>

글을 쓰게 하지 않고 읽히기만 하는 시험부터 한다. 까닭을 적어 둔 틀린 답에서 조건을 잘못 옮긴 문장을 모으고, 같은 문제의 맞은 답에서 같은 조건을 옮긴 문장을 모아, 이 방법이 둘을 가르는지 본다. 가르는 힘(아무렇게나 고르면 0.5이고 완벽하면 1이다)이 0.70에 못 미치거나, 맞은 문장의 5%만 잘못 걸리게 했을 때 잘못 옮긴 문장의 30%도 찾지 못하면 접는다. 넘으면 벤치마크 밖 1,000문항에서 이어 풀게 하여, 정답률이 0.3점 이상 오르지 않으면 접는다. 비교할 값은 아래와 같다.

| 여섯 벤치마크, 문항마다 답 4개 (정답률 % / 평균 토큰) | LIMO | S1.1 |
|---|---:|---:|
| 표준 SFT | 79.8 / 4,567 | 80.9 / 4,836 |
| QFFT | 79.8 / 2,922 | 80.1 / 1,941 |

<h2 id="risk">안 될 수 있는 이유</h2>

잘못 읽은 모델은 제가 쓴 문장을 자연스럽게 여기므로, 확률에 틀림이 드러나지 않을 수 있다. 조건 두 개의 관계나 그림을 잘못 읽은 경우는 찾지 못한다. 잘못 걸린 답에서 맞던 풀이가 흔들리면 이득이 사라진다.

<h2 id="search">찾아본 범위</h2>

이 구성은 **논문 원문 약 1,200편과 지금까지의 연구 기록에서 찾지 못했다.** 웹 검색으로는 확인하지 못했고, 같은 생각을 다른 말로 쓴 논문은 놓쳤을 수 있다. 그래서 ‘처음’이라고 쓰지 않는다. 논문으로 쓰기 전에 검색을 다시 한다.

[아직 시도된 적을 찾지 못한 방법 전체](2027-01-01-b-untried-methods.html) · [QFFT 연구 전체](../research/qfft-adaptive-reasoning.html)
