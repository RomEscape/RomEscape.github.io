---
title: 12월 28일 QFFT 연구 회의록 — 사람이 단어를 고르지 않아도 되는 방법은 무엇인가?
date: 2026-12-28
event: QFFT 연구 회의
summary: CueUnbind가 QFFT를 줄이지 못하는 까닭, 모델마다 단어와 부품을 다시 찾아야 하는 문제, 128문항 안에서 자동으로 찾는 과제를 논의했다. 회의 뒤 12월 30일까지 새로 설계한 방법과 결과, 아직 풀지 못한 문제를 그림으로 정리했다.
published: true
---

**회의에서 남긴 질문은 “어떤 모델이 와도 같은 절차로 긴 풀이를 줄일 수 있는가, 그리고 왜 되는지 한 가지 이유로 설명할 수 있는가?”였다.** 이날까지의 방법인 CueUnbind는 표준 SFT의 토큰을 절반 넘게 줄였다. 그러나 단어 쌍은 사람이 출력에서 골랐고, 단서마다 헤드와 MLP를 따로 고쳤다. 새 모델이 오면 처음부터 다시 찾아야 한다.

| 12월 28일 논점 | 발표에서 확인한 것 | 회의에서 남긴 질문 |
|---|---|---|
| [1. QFFT에는 효과가 없다](#qfft) | 표준 SFT의 토큰은 절반 넘게 줄었지만 QFFT는 거의 그대로였다. | QFFT에도 줄일 부분이 있다면 어디에 있을까? |
| [2. 단어를 사람이 고른다](#words) | 시스템 지시에는 I/we, 답의 첫 단어에는 Okay/To를 썼다. | 쓰는 단어가 다른 모델에서도 같은 절차로 찾을 수 있을까? |
| [3. 조각을 이어 붙였다](#patchwork) | 지시문은 헤드 20개, 첫 단어는 MLP 뉴런 64개를 고쳤다. | 왜 그 부품인지 한 가지 이유로 설명할 수 있을까? |
| [4. 12,000문항은 많다](#questions) | 고칠 곳을 찾는 데 MATH 12,000문항을 썼다. | 추가 학습이 없는 방법이라고 말하려면 128문항으로 되는가? |

**자료와 조건.** 기반 모델은 Qwen2.5-7B-Instruct(Base)다. SFT는 LIMO나 S1.1의 질문과 긴 풀이로 학습한 모델이고, QFFT는 같은 자료에서 질문과 시스템 지시를 빼고 풀이만 학습한 모델이다. 벤치마크는 GSM8K, MATH500, AIME25, AIME24, AMC, Minerva의 2,191문항이며 생성 온도는 0.6이다. 논점 1~4는 회의에서 논의한 내용이고, ‘회의 뒤에 바뀐 것’부터는 12월 30일까지 이어서 한 작업이다.

<h2 id="qfft">논점 1. 왜 QFFT는 짧아지지 않았는가?</h2>

<figure class="qd-fig" id="fig-oldresult">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/oldresult.svg" target="_blank" rel="noopener" aria-label="SFT는 LIMO 4,573에서 2,184토큰, S1.1 4,836에서 1,996토큰으로 줄었지만 QFFT는 2,939에서 2,665, 1,911에서 1,873으로 거의 그대로다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/oldresult.svg" width="760" height="370" alt="SFT는 LIMO 4,573에서 2,184토큰, S1.1 4,836에서 1,996토큰으로 줄었지만 QFFT는 2,939에서 2,665, 1,911에서 1,873으로 거의 그대로다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/oldresult.svg" width="760" height="370" alt=""></span></a>
<figcaption><strong>그림 1. 이전 방법의 결과.</strong> 여섯 벤치마크 2,191문항을 16회 생성한 평균이다. 회색이 고치기 전, 빨간색이 고친 뒤다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/oldresult.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

**표준 SFT에서는 줄었고 QFFT에서는 줄지 않았다.** CueUnbind는 두 가지를 고친다. 시스템 지시를 읽고 I로 시작하게 만드는 헤드를 고치고, 답의 첫 단어를 Okay로 만드는 뉴런을 고친다. QFFT는 이미 To와 we로 시작하므로 고칠 것이 없었다.

회의에서는 잘된 SFT만 볼 것이 아니라 QFFT와 Base에서도 좋은 결과를 내야 한다는 의견이 나왔다. QFFT도 Base보다 훨씬 길게 풀기 때문에 줄일 부분은 어딘가에 남아 있어야 한다.

<h2 id="words">논점 2. 단어를 사람이 골라도 되는가?</h2>

**I/we와 Okay/To는 이 모델들에서 눈에 띈 단어다.** 다른 모델은 다른 말투로 풀이를 시작한다. 모델이 올 때마다 출력을 읽고 단어를 고르면 방법이라기보다 사례별 조정에 가깝다. 두 갈래의 해결책이 나왔다.

1. 지금까지 손으로 찾은 단어를 모아 공통점을 찾는다. 모델의 내부 표현이나 다음 단어를 정할 때의 불확실성을 볼 수 있다.
2. 보정 문항 안에서 자동으로 찾는다. 단어를 넣지 않고도 I/we와 Okay/To가 다시 나와야 한다.

<h2 id="patchwork">논점 3. 왜 어떤 단서는 헤드이고 어떤 단서는 MLP인가?</h2>

**방법이 커질수록 설명이 어려워졌다.** 새 단서가 나오면 먼저 MLP를 고쳐 보고, 안 되면 헤드를 고쳐 본다. 이렇게 하면 결과가 좋아도 왜 되는지 말할 수 없다. 논문이 되려면 해 보니 잘됐다는 보고가 아니라, 한 가지 관찰에서 방법이 나오고 안 되는 경우까지 그 관찰로 설명되어야 한다.

<h2 id="questions">논점 4. 몇 문항이면 충분한가?</h2>

**12,000문항은 LIMO의 학습 문항 817개보다도 많다.** 추가 학습이 없다고 말하려면 무작위로 뽑은 128문항 정도로 되어야 하고, 많아도 1,000문항을 넘지 않아야 한다. 설정값은 방법을 정한 뒤에 맞춘다.

## 회의에서 남긴 과제

1. QFFT와 Base에서도 결과가 나오는 방법을 찾는다.
2. 단어를 사람이 고르지 않는 절차로 바꾼다.
3. 무작위 128문항으로 끝낸다.
4. 왜 되는지, 안 되면 왜 안 되는지 설명한다.

<h2 id="after">회의 뒤에 바뀐 것 (12월 30일까지)</h2>

### QFFT에 남은 차이는 뒤 문장의 시작에 있었다

단어를 정하지 않고, 고칠 모델과 학습 전 모델에 같은 글을 읽혔다. 토큰마다 다음 단어를 얼마나 다르게 예측하는지 재자 논점 1의 답이 나왔다.

<figure class="qd-fig" id="fig-where">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/where.svg" target="_blank" rel="noopener" aria-label="SFT는 답의 시작 15.21, 첫 문장 2.98, 뒤 문장의 시작 4.77, 문장 안 1.94이고, QFFT는 0.09, 0.22, 3.86, 0.85다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/where.svg" width="760" height="372" alt="SFT는 답의 시작 15.21, 첫 문장 2.98, 뒤 문장의 시작 4.77, 문장 안 1.94이고, QFFT는 0.09, 0.22, 3.86, 0.85다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/where.svg" width="760" height="372" alt=""></span></a>
<figcaption><strong>그림 2. 자리별로 갈리는 정도.</strong> 행렬을 구할 때 쓰지 않은 32문항에서, 고칠 모델이 쓴 풀이를 두 모델이 읽었다. 토큰 하나당 KL의 평균이다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/where.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

SFT는 답의 시작부터 다르고, QFFT는 답의 시작이 이미 같다. QFFT에 남은 차이는 뒤 문장의 시작에 있다. 거기서 QFFT는 Wait과 But을, 학습 전 모델은 So와 Therefore를 고른다. 답을 구한 뒤의 재검토가 이 자리에서 시작된다.

### 회의 뒤에 시험한 CueRevert (확인 도구로만 쓴다)

**12월 30일 판정.** 토큰은 줄었지만 쉬운 문제와 어려운 문제를 똑같이 줄여 정답률을 올리지 못했다. 긴 추론이 필요한 곳은 길게 남기고 정답률과 토큰을 함께 개선한다는 목표에 맞지 않아 방법으로 채택하지 않고 확인과 검증에만 쓴다([까닭과 표](../research/qfft-adaptive-reasoning.html#verdict)). 아래는 회의 뒤에 시험한 내용의 기록이다.

<figure class="qd-fig" id="fig-oldnew">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/oldnew.svg" target="_blank" rel="noopener" aria-label="이전 방법은 I/we로 헤드 20개, Okay/To로 뉴런 64개를 골랐고, 새 방법은 같은 글을 두 모델에 읽혀 MLP 출력 행렬 하나를 고친다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/oldnew.svg" width="760" height="440" alt="이전 방법은 I/we로 헤드 20개, Okay/To로 뉴런 64개를 골랐고, 새 방법은 같은 글을 두 모델에 읽혀 MLP 출력 행렬 하나를 고친다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/oldnew.svg" width="760" height="440" alt=""></span></a>
<figcaption><strong>그림 3. 이전 방법과 새 방법의 구성.</strong> 왼쪽은 단서마다 기준과 부품을 따로 찾고, 오른쪽은 한 가지 계산으로 끝난다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/oldnew.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

문장이 시작되는 자리에서 두 모델의 내부 상태가 벌어진 만큼을 구하고, 그 차이를 되돌리도록 MLP 출력 행렬 하나를 한 번에 계산한다. 단어 목록과 정답은 쓰지 않고, 무작위 MATH 128문항만 쓴다. 자세한 과정은 [시험 기록](../research/qfft-adaptive-reasoning.html#cue-revert)에 있다.

헤드인지 MLP인지는 고르지 않는다. 둘은 같은 내부 상태에 값을 더하고, 학습이 만든 차이는 여러 부품에 퍼져 있었다. 이전 방법의 헤드 20개와 뉴런 64개를 학습 전 값으로 바꾸면 문장 시작의 차이가 9%만 없어졌다.

### 지금까지의 결과

<figure class="qd-fig" id="fig-newresult">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/newresult.svg" target="_blank" rel="noopener" aria-label="QFFT (LIMO)는 2,922에서 1,719토큰, QFFT (S1.1)는 1,941에서 1,077토큰이 됐다. 경시 문항의 정답률은 33.0%에서 30.2%, 34.0%에서 29.0%로 낮아졌다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/newresult.svg" width="760" height="370" alt="QFFT (LIMO)는 2,922에서 1,719토큰, QFFT (S1.1)는 1,941에서 1,077토큰이 됐다. 경시 문항의 정답률은 33.0%에서 30.2%, 34.0%에서 29.0%로 낮아졌다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/newresult.svg" width="760" height="370" alt=""></span></a>
<figcaption><strong>그림 4. 여섯 벤치마크의 결과.</strong> 절반을 되돌린 판을 한 번 생성했다. 경시 문항 가운데 QFFT (LIMO)만 4회 평균이다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/newresult.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

되돌리는 정도를 정하기 전에 절반으로 한 번 생성한 결과다. QFFT에서도 토큰이 줄었지만 경시 문항의 정답률은 낮아졌다. 그래서 벤치마크에 없는 MATH 771문항에서 되돌리는 정도를 정했다. 미리 적어 둔 규칙(정답률 손실 평균 1%p 이내에서 토큰이 가장 적은 값)으로 차이의 4분의 1이 골라졌다.

| MATH 771문항, 정답률 / 평균 토큰 | 고치기 전 | 4분의 1을 되돌린 뒤 |
|---|---:|---:|
| QFFT (LIMO) | 77.7% / 5,046 | 77.1% / 4,106 |
| QFFT (LIMO), Level 5 | 65.4% / 7,983 | 63.6% / 6,594 |
| QFFT (S1.1) | 76.7% / 3,313 | 77.4% / 2,690 |
| QFFT (S1.1), Level 5 | 63.3% / 5,407 | 64.1% / 4,297 |

| 논점 | 12월 30일 현재 |
|---|---|
| 1. QFFT에 효과가 없다 | **일부 해결.** 정답률이 비슷한 채로 토큰이 약 19% 줄었다. 정답률은 오르지 않았다 |
| 1. Base에서도 좋은 결과 | **해결하지 못했다.** Base는 이미 짧아서 줄일 것이 거의 없다. 긴 풀이 쪽으로 민 시험에서도 정답률은 오르지 않았다 |
| 2. 단어를 사람이 고른다 | **확인한 모델에서는 해결.** 단어를 넣지 않아도 Okay/To와 I/we가 다시 나왔고, GPT-OSS에서는 But/Thus 같은 다른 짝이 나왔다. 다른 계열은 확인 전이다 |
| 3. 조각을 이어 붙였다 | **일부 해결.** 기준과 고치는 곳은 하나가 됐다. 층, 되돌리는 정도, 기준 모델을 정하는 규칙은 모델마다 달랐다 |
| 4. 12,000문항은 많다 | **해결.** 128문항으로 바꿨다. 32문항만 써도 효과가 비슷했다(차이가 없어진 비율 30%와 28%) |

### 시험하고 버린 생각

- **재검토가 다음 재검토를 부른다는 가설.** 앞서 쓴 재검토 문장을 가려도 재검토를 시작할 확률은 거의 그대로였다.
- **맞은 답 뒤의 재검토만 줄이는 방법.** 고칠 자리의 상태에서는 답이 맞았는지가 거의 읽히지 않았다.
- **모든 토큰을 학습 전으로 되돌리는 방법.** QFFT (LIMO)의 정답률이 MATH 500문항에서 88.0%에서 84.0%로 떨어졌다.

## 아직 풀지 못한 문제

1. **선행연구와의 구별.** 같은 글에서 두 모델의 다음 단어 분포를 견주는 것도, 문장의 시작에서 갈린다는 관찰도 이미 발표됐다([Sparse but Critical](https://arxiv.org/abs/2603.22446), [Reasoning Can Be Restored](https://arxiv.org/abs/2605.16874), [FoReaL-Decoding](https://arxiv.org/abs/2506.06998)). CueRevert의 새로움은 부분을 합친 데 머물렀다. 겹치지 않는 원리를 찾는 일이 가장 먼저다.
2. **필요한 재검토를 남기기.** 세게 되돌리면 어려운 문항부터 틀린다.
3. **다른 계열과 다른 학습 방식.** Llama 계열과 강화학습만으로 만든 모델은 아직 시험하지 않았다.

## 다음 실행 순서

1. 긴 추론이 필요한 문제와 자리를 가려내는 방법을 찾는다.
2. 표준 SFT와 QFFT의 정답률, 토큰을 늘 함께 놓고 난이도별로 비교한다.
3. 짧은 풀이 두 개의 답이 같으면 끝내는 규칙 같은 간단한 방법보다 나은지 확인한다.
4. Llama 계열과 GPT-OSS-20B에 같은 규칙을 적용한다.

**12월 31일 추가.** 3번에서 말한 간단한 방법을 저장해 둔 답으로 계산해 [비교 기준](../experiments/2026-12-31-a-short-first-then-long.html)을 만들었다. 1번의 방법은 이 기준을 넘어야 한다.

*기록 근거는 2026년 12월 28일 회의와 발표자료, 12월 30일까지의 보관 평가다.* [CueRevert 시험 기록](../research/qfft-adaptive-reasoning.html#cue-revert) · [QFFT 연구 개요](../research/qfft-adaptive-reasoning.html)
