---
title: 질문 없는 학습과 적응형 추론, 문제마다 필요한 만큼만 생각하는 모델
project: QFFT
order: 1
status: 진행 중
summary: 긴 풀이를 학습한 모델이 문제마다 필요한 만큼만 생각하게 만드는 연구다. 학습 조건을 바꾼 QF-free와 SF-free, 학습이 끝난 가중치를 고치는 CueUnbind, 풀이가 길어지는 신호를 모델 안에서 찾는 분석, 확인과 검증에 쓰는 CueRevert를 한 글에 모으고 날짜별 결과와 남은 문제를 적었다.
published: true
---

<div class="qp-note"><strong>2027년 1월 1일 갱신</strong><span>Qwen2.5-7B-Instruct · LIMO / S1.1</span></div>

## 짧은 풀이와 적응형 추론을 어떻게 구분할까?

같은 수학 문제라도 첫 계산으로 답이 나올 때가 있고, 한 번 더 계산해야 정답이 되는 때가 있다. 우리의 목표는 **길게 추론해야 하는 곳은 길게 남기고 짧아도 되는 곳은 짧게 풀어, 정답률을 올리면서 토큰을 줄이는 것**이다. 토큰만 줄고 정답률이 떨어지면 목표에서 벗어난다. 그래서 모든 결과를 표준 SFT와 QFFT의 정답률, 토큰과 함께 보고 난이도별로 나눠 확인한다.

<nav class="qp-nav" aria-label="이 글의 목차"><a href="#methods">방법론 정리</a><a href="#timeline">날짜별 결과</a><a href="#benchmarks">여섯 벤치마크</a><a href="#short-first">비교 기준</a><a href="#now">남은 일</a><a href="#training">학습 조건</a><a href="#cue-result">CueUnbind</a><a href="#signal">풀이가 길어지는 신호</a><a href="#cue-revert">CueRevert</a><a href="#priorities">연구 가능성 순위</a><a href="#history">기존 실험 13절</a><a href="#terms">용어 풀이</a></nav>

<h2 id="methods">방법론 정리</h2>

학습 조건, 가중치를 고치는 방법, 원인 분석을 이 글 하나에 모았다. 긴 풀이를 줄이는 방법은 세 단계를 거쳤다. 처음에는 학습할 때 넣는 입력을 바꿨고, 다음에는 학습이 끝난 모델에서 사람이 고른 단서를 지웠다. 그다음에는 학습 전 모델과 같은 글을 읽혀 둘이 갈리는 자리를 되돌려 보았다(CueRevert). 토큰은 줄었지만 쉬운 문제와 어려운 문제를 똑같이 줄여 정답률을 올리지 못했다. **그래서 12월 30일부터 CueRevert는 방법이 아니라 현재 모델을 확인하고 검증하는 도구로만 쓴다.** 지금은 긴 추론이 필요한 문제와 자리를 가려내는 새 방법을 찾고 있다. 새 방법은 이미 발표된 간단한 순서로 얻은 [비교 기준](#short-first)을 넘어야 한다. 논문에서 같은 것을 찾지 못한 방법 아홉 가지를 [목록](../experiments/2027-01-01-b-untried-methods.html)으로 모았고, 그중 [늘 같은 글만 고치기](../experiments/2027-01-01-a-constant-input-edit.html)를 재고 있다.

<figure class="qd-fig" id="methods-figure">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/methods.svg" target="_blank" rel="noopener" aria-label="QF-free와 SF-free는 학습 조건을 바꿨고, CueUnbind는 사람이 고른 단어 쌍으로 헤드 20개와 뉴런 64개를 고쳤으며, CueRevert는 학습 전 모델과 갈리는 자리를 MLP 출력 행렬 하나로 되돌린다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/methods.svg" width="760" height="480" alt="QF-free와 SF-free는 학습 조건을 바꿨고, CueUnbind는 사람이 고른 단어 쌍으로 헤드 20개와 뉴런 64개를 고쳤으며, CueRevert는 학습 전 모델과 갈리는 자리를 MLP 출력 행렬 하나로 되돌린다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/methods.svg" width="760" height="480" alt=""></span></a>
<figcaption><strong>그림 1. 12월 30일까지 방법이 바뀌어 온 순서.</strong> A는 각 방법이 바꾸는 것, B는 그 방법으로 나아진 점과 남은 문제다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/methods.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

| | QF-free, SF-free | CueUnbind | CueRevert (확인 도구) |
|---|---|---|---|
| 기간 | 11월 ~ 12월 15일 | 11월 26일 ~ 12월 28일 | 12월 28일 ~ 30일 |
| 바꾸는 것 | 학습 입력과 첫 토큰의 손실 | 어텐션 헤드 20개, MLP 뉴런 64개 | MLP 출력 행렬 하나 |
| 고칠 자리를 찾는 기준 | 고치지 않고 새로 학습한다 | 사람이 고른 단어 쌍 I/we, Okay/To | 학습 전 모델과 다음 단어 예측이 다른 정도 |
| 자리를 찾는 데 쓴 문항 | 해당 없음 | MATH 12,000개 | MATH 128개 |
| 추가 학습 | 필요하다 | 필요 없다 | 필요 없다 |
| 남은 문제 | 모델마다 다시 학습해야 한다 | QFFT에서 거의 줄지 않고, 모델마다 단어를 찾아야 한다 | 모든 문제를 같은 세기로 줄여 정답률이 오르지 않고, 세게 고치면 어려운 문항부터 틀린다 |
| 자세한 글 | [학습 조건](#training) | [편집 위치와 결과](#cue-result) | [시험 기록](#cue-revert) |

방법을 바꾼 까닭은 [12월 28일 연구 회의록](../meetings/2026-12-28-qfft-research-meeting.html)에 정리했다. 방법마다 겹치는 선행연구와 지금 읽을 논문은 [논문 정리](../experiments/2026-12-30-b-methods-and-papers.html)에 모았다.

<h2 id="timeline">날짜별 결과</h2>

| 날짜 | 무엇을 확인했나 | 결과 |
|---|---|---|
| <span style="white-space:nowrap">12월 8일</span> | 표준 SFT와 QF-free의 가중치를 부분별로 바꿔 끼웠다 | 길이 차이는 주로 MLP를 따라 옮겨 갔다. [기존 실험 12절](#history) |
| <span style="white-space:nowrap">12월 15일</span> | QF-free와 SF-free로 GSM8K를 16회씩 풀었다 | LIMO에서 평균 2,060토큰이 888, 760토큰으로 줄었다. 정답률은 91.5%에서 91.5%, 92.4%였다. [학습 조건](#training) |
| <span style="white-space:nowrap">12월 22일</span> | MLP의 교차항을 빼고 168문항을 풀었다 | QF-free 가중치에서 정답이 74개에서 86개로 늘었다. 표준 SFT는 81개였다. 다시 생성하니 78개와 81개로 차이가 줄었다. [신호 분석](#signal) |
| <span style="white-space:nowrap">12월 27일</span> | CueUnbind의 자리를 MATH 12,000문항으로 다시 고르고 여섯 벤치마크를 16회 풀었다 | 표준 SFT의 토큰은 절반 아래가 됐고 정답률은 0.1~0.8%p 낮아졌다. QFFT와 기반 모델은 거의 줄지 않았다. [여섯 벤치마크](#benchmarks) |
| <span style="white-space:nowrap">12월 29일</span> | CueRevert로 차이의 절반을 되돌리고 여섯 벤치마크를 한 번 풀었다 | QFFT의 토큰이 LIMO에서 41%, S1.1에서 45% 줄었다. 전체 정답률은 비슷했고 경시 100문항은 낮아졌다. [결과 기록](../experiments/2026-12-30-a-cue-revert-results.html#bench) |
| <span style="white-space:nowrap">12월 30일</span> | 벤치마크에 없는 MATH 771문항에서 되돌리는 정도를 골랐다 | 미리 적어 둔 규칙으로 4분의 1을 골랐다. QFFT 두 모델의 토큰이 평균 19% 줄고 정답률은 비슷했다. [난이도별 결과](../experiments/2026-12-30-a-cue-revert-results.html#level) |
| <span style="white-space:nowrap">12월 30일</span> | CueRevert를 다섯 모델의 여러 깊이에 적용해 어느 층이 잘 고쳐지는지 쟀다 | 모두에게 가장 좋은 층은 없었다. 긴 풀이를 따로 학습한 모델은 3/4부터, 기반 모델과 GPT-OSS는 5/8이 좋았다. [층의 깊이](../experiments/2026-12-30-a-cue-revert-results.html#depth) |
| <span style="white-space:nowrap">12월 30일</span> | CueRevert를 난이도별로 표준 SFT, QFFT와 비교했다 | 정답률을 올리지 못했다. 필요한 재검토까지 사라진 예도 확인했다. **방법으로 채택하지 않고 확인과 검증에만 쓴다.** [까닭과 쓰는 곳](#cue-revert) |
| <span style="white-space:nowrap">12월 31일</span> | 이미 발표된 순서(짧게 두 번, 답이 갈릴 때만 길게)를 저장해 둔 답으로 계산해 비교 기준을 만들었다 | 여섯 벤치마크에서 QFFT보다 정답률이 LIMO 2.8%p, S1.1 2.2%p 높았고 토큰은 1.01배와 0.96배였다. 가장 어려운 270문항에서는 낮아졌다. [비교 기준](#short-first) |
| <span style="white-space:nowrap">1월 1일</span> | 학습 자료에 늘 똑같이 붙어 있던 글에 대한 반응만 학습 전으로 되돌리고, 벤치마크에 없는 MATH 771문항을 한 번씩 풀었다 | LIMO는 표준 SFT 73.8% / 5,678토큰이 78.2% / 2,714토큰이 됐다(QFFT 76.5% / 4,009). S1.1은 75.7% / 6,071이 75.9% / 2,896이 됐고 QFFT(77.0% / 2,599)를 넘지 못했다. [새 방법의 기록](../experiments/2027-01-01-a-constant-input-edit.html) |
| <span style="white-space:nowrap">1월 1일</span> | 새 방법 후보를 논문 원문 약 1,200편과 견주었다 | 같은 것을 찾지 못한 아홉 가지를 남겼다. 하나는 재고 있고, 하나는 첫 시험에서 기준에 못 미쳤다. [아홉 방법의 목록](../experiments/2027-01-01-b-untried-methods.html) |

<h2 id="benchmarks">여섯 벤치마크의 결과</h2>

GSM8K, MATH500, AIME25, AIME24, AMC, Minerva의 2,191문항을 합친 값이다.

<figure class="qd-fig" id="benchmarks-figure">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-30-cue-revert/benchmarks.svg" target="_blank" rel="noopener" aria-label="SFT (LIMO)는 4,573토큰에서 CueUnbind 2,184, CueRevert 2,378토큰이 됐다. QFFT (LIMO)는 2,939토큰에서 2,665와 1,719, QFFT (S1.1)는 1,911토큰에서 1,873과 1,077토큰이 됐다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-30-cue-revert/benchmarks.svg" width="760" height="404" alt="SFT (LIMO)는 4,573토큰에서 CueUnbind 2,184, CueRevert 2,378토큰이 됐다. QFFT (LIMO)는 2,939토큰에서 2,665와 1,719, QFFT (S1.1)는 1,911토큰에서 1,873과 1,077토큰이 됐다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-30-cue-revert/benchmarks.svg" width="760" height="404" alt=""></span></a>
<figcaption><strong>그림 2. 같은 문항에서 비교한 두 편집 방법.</strong> 고치기 전과 CueUnbind는 16회 평균, CueRevert는 절반을 되돌려 한 번 생성한 값이다. <a href="../uploads/qfft/figures/2026-12-30-cue-revert/benchmarks.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

| 모델 | 고치기 전 (16회) | CueUnbind (16회) | CueRevert, 절반 (1회) |
|---|---:|---:|---:|
| SFT (LIMO) | 79.8% / 4,573 | 79.7% / 2,184 | 79.5% / 2,378 |
| QFFT (LIMO) | 80.3% / 2,939 | 79.9% / 2,665 | 79.4% / 1,719 |
| SFT (S1.1) | 80.9% / 4,836 | 80.1% / 1,996 | 생성 전 |
| QFFT (S1.1) | 80.3% / 1,911 | 79.7% / 1,873 | 80.0% / 1,077 |
| 기반 모델 | 78.9% / 459 | 78.5% / 435 (LIMO의 자리), 78.5% / 445 (S1.1의 자리) | 생성 전 |

칸은 정답률 / 평균 토큰이다. CueRevert는 채택하지 않았으므로 16회 생성은 하지 않는다. 경시 문항의 손실과 벤치마크별 값은 [12월 30일 결과 기록](../experiments/2026-12-30-a-cue-revert-results.html#bench)에 있다. 거기의 ‘고치기 전’은 4회 평균이라 이 표와 조금 다르다.

<h2 id="short-first">새 방법이 넘어야 할 비교 기준</h2>

학습 전 모델이 짧게 두 번 풀어 답이 같으면 끝내고, 다르면 QFFT가 이어 푼다. 같은 답이 두 번 나오면 멈춘다. **이 순서는 우리의 새 방법이 아니다.** [DART](https://arxiv.org/abs/2606.23181)와 [SAND](https://arxiv.org/abs/2612.35187), [F2R](https://arxiv.org/abs/2612.08857)이 이미 발표한 순서를 우리 모델에 적용한 것이다. 간단한 순서만으로 어디까지 가는지 알아야 새 방법의 값을 판단할 수 있어서 쟀다.

| 여섯 벤치마크 전체 | 표준 SFT | QFFT | 짧게 두 번, 갈리면 길게 |
|---|---:|---:|---:|
| LIMO | 79.8% / 4,567 | 79.8% / 2,922 | **82.6% / 2,957** |
| S1.1 | 80.9% / 4,836 | 80.1% / 1,941 | **82.3% / 1,858** |

칸은 정답률 / 평균 토큰이다. 새로 생성하지 않고 저장해 둔 답으로 계산했으며, SFT와 QFFT는 4회 평균이라 위의 16회 표와 조금 다르다. 벤치마크에 없는 MATH 3,000문항에서는 LIMO가 다섯 난이도 모두에서 QFFT보다 정답률이 높고 토큰이 적었다.

**이 순서가 잃는 곳도 있다.** 학습 전 모델이 여덟 번 풀어 한 번도 못 맞힌 270문항에서는 정답률이 LIMO 9.2%에서 3.6%로, S1.1 10.6%에서 5.3%로 낮아졌다. 실제 예시와 난이도별 결과, 가까운 연구와의 비교는 [따로 쓴 기록](../experiments/2026-12-31-a-short-first-then-long.html)에 있다.

<h2 id="now">남은 일</h2>

1. **긴 추론이 필요한 문제와 자리를 가려내는 방법을 찾는다.** 모든 문제를 같은 세기로 줄이는 방법은 더 시험하지 않는다. 이미 발표된 방법과 겹치지 않는지 먼저 대조한다.
2. **세 가지로 판정한다.** 쉬운 문제에서 정답률을 잃지 않고 짧아지는가, 어려운 문제에서 정답률이 오르는가, 전체로 정답률은 높고 토큰은 적은가. 비교 기준은 늘 표준 SFT와 QFFT다.
3. **간단한 순서보다 나아야 한다.** 짧은 풀이 두 개의 답이 같으면 끝내는 [DART](https://arxiv.org/abs/2606.23181) 같은 순서를 저장해 둔 답으로 계산해 [비교 기준](#short-first)으로 삼았다.
4. **다른 계열에서도 확인한다.** Llama(DeepSeek-R1-Distill-Llama-8B)와 GPT-OSS-20B에 같은 규칙을 쓴다.

<h2 id="training">학습 때 무엇을 바꿨나</h2>

**Q**는 질문, **S**는 시스템 프롬프트, **F**는 첫 응답 토큰을 맞히는 학습 손실을 뜻한다. 예를 들어 풀이가 “Okay, …”로 시작하면 F를 제외한 모델은 첫 토큰을 예측한 오차로 학습하지 않는다. 그 토큰은 뒤의 풀이를 예측할 때 문맥으로 남는다. 평가할 때에는 모두 같은 시스템 프롬프트와 질문을 받았다.

<figure class="qd-fig" id="training-figure">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-22-pathways/input.svg" target="_blank" rel="noopener" aria-label="QF-free는 질문을, SF-free는 시스템 지시를 뺀다. 두 모델 모두 첫 토큰을 문맥에 남기고 그 토큰의 예측 손실을 뺀다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-22-pathways/input.svg" width="760" height="418" alt="QF-free는 질문을, SF-free는 시스템 지시를 뺀다. 두 모델 모두 첫 토큰을 문맥에 남기고 그 토큰의 예측 손실을 뺀다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-22-pathways/input.svg" width="760" height="418" alt=""></span></a>
<figcaption><strong>그림 3. 학습 입력과 손실의 차이.</strong> 각 열을 위에서 아래로 읽는다. 파란 점선은 빠진 입력이고, 빨간 테두리는 다음 토큰을 예측할 때도 읽을 수 있는 첫 토큰이다. 문구는 설명용 예시다. <a href="../uploads/qfft/figures/2026-12-22-pathways/input.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

다음 표는 한 가지 요소만 뺀 대조군까지 포함한 **학습 조건**이다.

| 학습 모델 | 질문 Q | 시스템 S | 첫 토큰 손실 F |
|---|---|---|---|
| 표준 SFT | 유지 | 유지 | 유지 |
| Q-free (A1) | 제거 | 유지 | 유지 |
| S-free (QNOSYS) | 유지 | 제거 | 유지 |
| F-free (FTMASK) | 유지 | 유지 | 제외 |
| **QF-free (A2)** | **제거** | 유지 | **제외** |
| **SF-free (QNFM)** | 유지 | **제거** | **제외** |

[QFFT 원 논문](https://arxiv.org/abs/2506.12860)의 재현 모델은 풀이만으로 학습했다. 이 구현에서는 채팅 형식과 종료 표지의 학습도 달라진다. 그래서 QFFT를 두 단서의 동시 제거 효과를 분리하는 대조군으로 쓰면 해석이 섞인다. 아래의 기존 기록에서 ‘빈 칸 학습’은 SF-free를 가리킨다.

### LIMO에서 확인한 차이

GSM8K에서 같은 문제를 각 모델이 16회씩 풀었다. 평균 출력 토큰은 풀이와 최종 답을 합한 값이다.

<div class="qp-plot"><div class="qp-head"><span>학습 조건</span><span>평균 출력 토큰</span><span>정답률</span></div>
<div class="qp-bar"><b>표준 SFT</b><div><i style="--pct:100%"></i><span>2,060</span></div><strong>91.5%</strong></div>
<div class="qp-bar"><b>QFFT</b><div><i style="--pct:40.34%"></i><span>831</span></div><strong>92.0%</strong></div>
<div class="qp-bar qp-em"><b>QF-free</b><div><i style="--pct:43.11%"></i><span>888</span></div><strong>91.5%</strong></div>
<div class="qp-bar qp-em"><b>SF-free</b><div><i style="--pct:36.89%"></i><span>760</span></div><strong>92.4%</strong></div>
<p class="qp-caption">그림 4. 막대는 표준 SFT의 평균 길이를 100으로 두었다. 오른쪽은 각 모델의 정답률이다.</p></div>

질문만 뺀 A1은 표준 SFT 대비 길이가 약 0.90배였다. QF-free와 SF-free에서는 길이가 절반 아래로 줄었다. **서로 다른 단서를 제거했는데도 비슷한 변화가 나타났다.** 어느 하나의 단서를 반드시 제거해야 한다는 결론은 이 결과로 뒷받침되지 않는다.

6개 수학 평가에서 길이와 정확도 기준을 함께 통과한 횟수는 A1이 0개, QF-free가 4개, SF-free가 3개였다. 같은 기반 모델에 S1.1을 학습했을 때 SF-free가 통과한 것은 GSM8K 1개였다. 학습 자료가 바뀌면 효과도 달라졌다.

> 사전 판정 기준은 표준 SFT 대비 길이비의 95% 구간 상한이 0.90 미만이고, 정답률 차이의 하한이 −2%p 이상인 경우다. 통과는 미리 허용한 정확도 범위를 만족했다는 뜻이다.

<h2 id="cue-result">CueUnbind, 학습이 끝난 SFT의 일부를 바꾸면 어떻게 될까?</h2>

12월 28일까지 쓴 방법이다. 이어서 시험한 [CueRevert](#cue-revert)는 확인과 검증에만 쓴다.

**CueUnbind**는 풀이 시작부에 관여하는 21번 층 MLP의 뉴런 64개와, 풀이 중 지시문을 읽는 어텐션 헤드의 가중치를 편집한다. 학습이 끝난 뒤 한 번 편집하면 문제마다 같은 모델을 쓴다. 두 곳을 고를 때는 풀이를 시작하는 순간과 풀이 도중을 구분했다.

<figure class="qd-fig" id="cue-figure">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-22-pathways/cue.svg" target="_blank" rel="noopener" aria-label="CueUnbind는 11~20번 층에서 헤드 20개를 고르고 21번 층에서 뉴런 64개의 출력 가중치를 고친다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-22-pathways/cue.svg" width="760" height="430" alt="CueUnbind는 11~20번 층에서 헤드 20개를 고르고 21번 층에서 뉴런 64개의 출력 가중치를 고친다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-22-pathways/cue.svg" width="760" height="430" alt=""></span></a>
<figcaption><strong>그림 5. CueUnbind의 두 편집 위치.</strong> 왼쪽은 28개 층 중 선택된 헤드가 있는 구간을 확대한 것이다. 오른쪽 막대는 선택한 뉴런들의 평균 활성을 토큰 위치별로 보여준다. 층과 헤드 번호는 0부터 센다. <a href="../uploads/qfft/figures/2026-12-22-pathways/cue.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

- **헤드 선정** — 시스템 지시를 읽지 못하게 한 후 헤드를 하나씩 복원했다. ‘To solve this problem,’ 다음에 ‘we’보다 ‘I’를 얼마나 선호하는지로 후보를 좁혔다. 실제 생성에서는 쉬운 문제와 어려운 문제에서 ‘Wait’가 나온 비율을 따로 비교했다.
- **뉴런 선정** — 첫 응답 토큰을 고르기 직전의 평균 활성과 평소 활성 크기를 비교했다. 시작 직전에 반응이 집중되는 순서로 64개를 골랐다. 이 뉴런은 뒤의 풀이에서도 작동한다.

[헤드의 실제 좌표](../experiments/2026-11-25-b-where-adaptivity-comes-from.html#cu-headmap)와 [16·64·256개 뉴런을 비교한 과정](../experiments/2026-11-25-b-where-adaptivity-comes-from.html#cu-neuron)에서 후보를 고른 근거를 확인할 수 있다. 20개와 64개는 각각 시험한 조합에서 채택한 수다. 가능한 최소 개수인지는 확인되지 않았다.

아래는 MATH 3,000문항을 모델별로 4회씩 푼 당시 주 평가다.

<div id="math-overlap" class="qp-example"><small>12월 22일 재검산 · 과거 MATH 평가</small><p>LIMO 학습 질문 817개와 당시 MATH 평가 목록 3,000행을 대조했다. 유니코드와 대소문자를 통일하고 공백을 없애면 고유 질문 13개가 일치했다. 평가 목록에서는 한 문제가 두 번 등장해 총 14행이다. 아래 표는 이 행들을 포함한 당시 결과로, 학습 질문과 완전히 분리한 평가로 해석할 수 없다.</p><p>12월 22일의 MLP 교차항 실험은 별도로 만든 영어 문제를 사용했다. <a href="#dedup">새 문항의 대조 자료와 검사 결과</a></p></div>

| 모델 | 정답률 | 평균 토큰 | SFT 대비 토큰 절감 |
|---|---:|---:|---:|
| 표준 SFT | 80.59% | 6,209 | 기준 |
| QFFT | 81.90% | 4,351 | 29.9% |
| CueUnbind · 헤드 9개¹ | 81.12% | 3,931 | 36.7% |
| CueUnbind · 헤드 20개 | 80.75% | 3,523 | 43.3% |

¹ QF-free의 신호 없이 표준 SFT에서 직접 고른 9개다. 절감률은 각 모델의 **산술평균 토큰 수**에서 계산했다. 아래 기록에 나오는 문항별 길이비의 기하평균과는 집계 방식이 다르다.

20개를 편집한 모델은 QFFT보다 평균 828토큰을 덜 사용했고 정답률은 1.15%p 낮았다. 저장된 응답에서 중복을 제거하고 2,999문항을 다시 채점했을 때도 토큰 예산에 따라 결론이 달라졌다. 4,096토큰 안에 끝내야 할 때는 QFFT보다 1.18%p 높았고, 32,000토큰까지 허용하면 1.28%p 낮았다. 이 분석은 저장된 답이 예산 내에 끝나지 않으면 오답으로 처리했다.

<h2 id="signal">풀이가 길어지는 신호는 어디에서 생기는가?</h2>

12월 22일에 시작한 원인 분석이다. 학습 조건이 다른 두 모델이 똑같이 짧아졌을 때, 문제마다 필요한 계산도 똑같이 가려내는지부터 확인했다.

<h3 id="allocation">비슷한 문제에서 같은 양의 계산을 쓰는가?</h3>

규칙으로 만든 영어 문제 64개 상황에서 목표만 바꾼 질문을 각각 3개씩 비교했다. [보정·개발·평가 자료와 앞선 사용 이력](#reuse)을 함께 확인할 수 있다. QF-free와 SF-free가 쓴 로그 길이의 상관은 **0.655**였다. 그런데 같은 문제 유형과 같은 계산 단계의 평균을 각각 빼면 **0.024**로 낮아졌다. 두 모델 모두 특정 유형에 시간을 많이 쓸 수 있지만, 그 유형 안에서 어느 개별 문제에 시간을 더 써야 할지까지 일치하는지는 불확실하다.

<h3 id="signal-result">MLP가 만드는 신호를 하나씩 바꾸면 어떻게 되는가?</h3>

MLP는 Gate와 Up이라는 두 갈래의 값을 곱해 출력을 만든다. 두 갈래를 모두 바꿨을 때 곱하면서 새로 생기는 몫이 **교차항**이다. 표준 SFT의 6번 층에서 이 부분들을 QF-free와 SF-free의 가중치로 바꾸고 같은 168문항을 두 번 풀게 했다. 칸은 정답 수 / 평균 토큰이다.

| 표준 SFT에서 바꾼 것 | 가중치 | 1회차 | 2회차 |
|---|---|---:|---:|
| 바꾸지 않음 | 표준 SFT | 81 / 5,160 | 81 / 5,548 |
| 두 갈래 모두 | QF-free | 74 / 5,341 | 78 / 5,265 |
| 두 갈래에서 교차항 제외 | QF-free | 86 / 5,332 | 81 / 5,233 |
| 두 갈래 모두 | SF-free | 81 / 5,277 | 84 / 5,228 |
| 두 갈래에서 교차항 제외 | SF-free | 82 / 5,357 | 83 / 5,357 |

QF-free의 교차항을 빼면 1회차에서는 정답이 12개 늘었지만, 2회차에서는 3개만 늘어 표준 SFT와 같은 81개였다. 토큰도 회차에 따라 표준 SFT보다 많거나 적었다. **이 층 하나를 고쳐 정답률과 토큰을 함께 개선할 수 있다는 근거는 아직 없다.** 그래서 이 분석은 방법이 아니라 원인을 좁히는 자료로 쓴다.

<!-- part: qfft-reasoning-pathways -->

<h2 id="cue-revert">CueRevert, 학습 전 모델과 갈리는 자리를 되돌려 확인하는 도구</h2>

12월 28일부터 30일까지 방법으로 시험했다. **방법으로는 채택하지 않고, 현재 모델을 확인하고 검증하는 데만 쓴다.** 긴 풀이를 학습한 모델과 학습 전 모델에 같은 글을 읽히고, 문장이 시작되는 자리에서 둘이 벌어진 차이를 MLP 출력 행렬 하나로 되돌렸다.

<h3 id="verdict">방법으로 채택하지 않은 까닭</h3>

**목표는 학습 전으로 돌아가는 것이 아니다.** 긴 추론이 필요한 문제와 자리는 길게 남기고 짧아도 되는 곳은 짧게 풀어, **정답률을 올리면서 토큰을 줄이는 것**이 목표다. 풀이가 짧아져 정답률이 떨어지면 목표에서 벗어난다.

CueRevert는 모든 문제를 같은 세기로 되돌린다. 그래서 토큰은 줄었지만 정답률은 오르지 않았고, 세게 되돌리면 어려운 문항부터 틀렸다. 아래 표는 벤치마크에 없는 MATH 771문항을 네 번씩 푼 결과다. 칸은 정답률 / 평균 토큰이고, Level 5가 가장 어려운 402문항이다.

| LIMO로 학습한 모델 | Level 1~4 | Level 5 | 전체 |
|---|---:|---:|---:|
| 학습 전 모델 | 89.7% / 452 | 52.9% / 831 | 70.5% / 649 |
| 표준 SFT | 90.9% / 3,267 | 64.0% / 10,022 | 76.9% / 6,789 |
| QFFT | 91.1% / 1,846 | 65.4% / 7,983 | 77.7% / 5,046 |
| QFFT + CueRevert, 4분의 1 | 91.9% / 1,396 | 63.6% / 6,594 | 77.1% / 4,106 |
| QFFT + CueRevert, 절반 | 91.1% / 1,102 | 61.8% / 5,018 | 75.8% / 3,144 |

| S1.1로 학습한 모델 | Level 1~4 | Level 5 | 전체 |
|---|---:|---:|---:|
| 표준 SFT | 생성 중 | 생성 중 | 생성 중 |
| QFFT | 91.3% / 1,032 | 63.3% / 5,407 | 76.7% / 3,313 |
| QFFT + CueRevert, 4분의 1 | 91.9% / 938 | 64.1% / 4,297 | 77.4% / 2,690 |
| QFFT + CueRevert, 절반 | 91.3% / 731 | 60.5% / 3,056 | 75.2% / 1,943 |

<div class="qp-example"><small>필요한 재검토까지 사라진 예 · MATH Level 5 · QFFT (S1.1)</small><p><strong>문제.</strong> 1,000달러를 연 7.5%, 분기 복리로 2년 맡기면 얼마가 되는가? 가장 가까운 달러로 답한다(정답 1160).</p><p><strong>고치기 전.</strong> 네 번 가운데 세 번은 500~600토큰에서 끝나 틀렸다. 한 번만 1158이라고 적은 뒤 1.01875를 여덟 번 곱하는 계산을 하나씩 다시 해서, 2,441토큰으로 1160을 맞혔다.</p><p><strong>절반을 되돌린 뒤.</strong> 네 번 모두 약 500토큰에서 1158로 끝나 틀렸다.</p></div>

쉬운 문제에서 사라진 재검토는 같은 계산의 되풀이여서 없어도 됐다([그림 13](#fig-example)). 위 문제의 재검토는 틀린 답을 고쳤다. **CueRevert는 이 둘을 구분하지 못한다.** 긴 추론이 필요한 문제와 자리를 가려내는 방법은 따로 찾는다.

<h3 id="revert-use">확인과 검증에 쓰는 곳</h3>

- **긴 풀이가 어디에서 시작되는가.** 문장이 시작되는 자리의 차이만 되돌려도 재검토가 줄었다. 절반을 되돌렸을 때 줄어든 토큰의 65~72%는 처음 결과를 낸 뒤에 있었다([그림 24](#fig-saving)).
- **어느 깊이의 층이 관여하는가.** 층마다 되돌려 보고 차이가 얼마나 없어지는지 잰다. 긴 풀이를 따로 학습한 모델은 3/4 깊이부터, 기반 모델과 GPT-OSS는 5/8 깊이에서 가장 많이 없어졌다([층의 깊이](../experiments/2026-12-30-a-cue-revert-results.html#depth)).
- **어느 문제에 긴 추론이 필요한가.** 같은 문제를 되돌리기 전과 뒤에 여러 번 푼다. 되돌린 뒤에도 맞히면 짧아도 되는 문제이고, 되돌린 뒤에 틀리면 긴 추론이 필요한 문제다. 새 방법이 둘을 구분하는지 이 기준으로 검증한다.

무엇을 시험했고 무엇을 알게 됐는지는 아래에 접어 두었다.

<!-- part: qfft-general-method -->

<h2 id="priorities">연구 가능성 순위</h2>

**1~4순위는 12월 22일에 매겼다.** 5순위부터는 2027년 1월 1일에 더한 방법이다. 5순위는 지금 재고 있고, 6순위부터는 논문에서 같은 것을 찾지 못했다는 확신이 큰 차례다. 성능 순위가 아니다([아홉 방법의 목록](../experiments/2027-01-01-b-untried-methods.html)). 12월 30일에 시험한 [CueRevert](#cue-revert)는 채택하지 않아 순위에서 뺐다. 방법 여섯 가지와 겹치는 선행연구, 지금 읽을 논문은 [논문 정리](../experiments/2026-12-30-b-methods-and-papers.html)에 있다. 1~4순위는 논문에서 뒷받침할 수 있는 주장과 다음 실험의 가치를 함께 평가했다. 정답률과 토큰 비용, 다른 문항에서의 재현 여부, 기존 연구와 구별할 수 있는 가설을 기준으로 삼았다.

<!-- idea-priorities: QFFT -->

CueUnbind는 학습 조건을 바꿨을 때의 행동, 내부 위치, 편집 후 성능까지 연결해 평가한 범위가 가장 넓다. [뉴런으로 추론 길이를 조절한 연구](https://aclanthology.org/2026.findings-aacl.244/)가 있어, 학습 조건이 어떤 내부 연산을 바꿨는지가 중요하다. 당시에는 MLP 교차항 분리를 먼저 검증하기로 했다.

[문제 하나로 따라가는 방법론](../experiments/2026-12-22-c-mlp-interaction.html#gate-guide) · [같은 168문항에서의 비교](#paired-results) · [후보별 예시](#idea-candidates)

**후속 결과.** 순위를 매긴 뒤 같은 문항을 다시 생성하자 교차항을 뺀 효과가 12개에서 3개로 줄었다([위의 표](#signal-result)). [계산 단계별 분석](../experiments/2026-12-22-c-mlp-interaction.html#matched-trio)에서는 쉬운 질문과 복잡한 질문의 길이 변화가 서로 다른 이유를 살펴본다.

<h2 id="history">기존 실험 기록 · 2026년 12월 15일까지</h2>

아래 13개 절은 CueUnbind의 개발 과정과 당시의 판정이다. 1–3절은 방법, 4–10절은 성능과 대조 실험, 11–13절은 원인 분석과 한계를 다룬다. 12월 22일의 후속 실험은 위 결과와 표본이 다르다.

<details class="qp-history"><summary>초기 가설에서 12월 15일까지의 주요 관찰 펼치기</summary>
<ul>
<li><strong>문제.</strong> 어려운 수학 문제의 긴 풀이로 SFT한 모델(표준 SFT)은 쉬운 문제도 길게 풉니다. 같은 자료로 학습해도 QFFT와 QF-free(A2)는 서로 다른 학습 조건에서 쉬운 문제를 더 짧게 푸는 경향을 보였습니다.</li>
<li><strong>물음.</strong> 학습의 무엇이 이 차이를 만드는가, 그것은 모델 안의 어디에 남는가. 표준 SFT를 다시 학습하지 않고 그 부분만 고치면 난도에 맞춰 풀게 되는가.</li>
<li><strong>원인.</strong> 학습 요소 둘입니다. 질문(user 칸)을 넣고 학습하는 것과, 답의 첫 토큰(assistant의 첫 낱말)에 loss를 주는 것입니다. 하나만 빼고 학습하면 그대로 길게 풀고, 둘을 함께 빼야(A2) QFFT처럼 풉니다. 문항마다 16회로 재도 질문만 뺀 A1은 LIMO에서 표준 SFT의 0.90–0.94배 길이입니다(12-14, 실험 글 결과 59). 시스템 프롬프트만 빼거나 첫 토큰 loss만 뺀 모델도 쉬운 GSM8K에서 0.92배, 0.98배로 남습니다(12-15, 실험 글 결과 61). 다른 seed(학습의 무작위 초기값)로 다시 학습해도 다시 나왔습니다(표준 입력에서 Wait가 있는 답이 표준 SFT 98%, A1 95%, A2 28%, 2절). 질문을 남기고 시스템 프롬프트와 첫 토큰 loss를 빼도 QFFT처럼 풉니다(빈 칸 학습, 학습 seed 둘, 12-11). 그래서 첫째 요소는 질문 하나라기보다 시스템 프롬프트와 질문을 함께 넣은 입력에 가깝습니다.</li>
<li><strong>위치.</strong> 두 요소는 모델 안 두 지점에 남습니다. 답이 시작되는 자리의 값(21번 layer의 MLP)과, 풀이하는 동안 시스템 프롬프트(system 칸)의 앞 절을 읽는 head입니다. 시스템 프롬프트가 원인인 것은 아닙니다. 학습 자료에서 늘 같은 자리에 있던 문장이라 읽어 오는 단서가 된 것입니다(2절).</li>
<li><strong>두 학습이 다른 곳.</strong> 표준 SFT와 A2의 가중치를 모듈 단위로 맞바꿔 풀게 하면, 정답률을 지키며 길이가 줄어드는 변화는 주로 MLP를 따라 옮겨 갑니다. attention의 몫은 판정 불가입니다(12절).</li>
<li><strong>고치기.</strong> 두 지점의 가중치(전체의 0.06–0.12%)만 고치면 다시 학습하지 않고 길이가 0.43–0.53배로 줄고, 정답률은 표준 SFT에 못지않으며 QFFT보다는 판에 따라 0.4–1.2%p 낮습니다(같은 MATH 문항 3,000개 × 4회, 3절, 4절). QFFT 논문의 지표(RAK)로도 QFFT에 못지않습니다(7절). 두 지점 가운데 하나만 고치면 RAK가 오르지 않거나(4.4) 절반에 그칩니다(17.0, 둘 다 35.6, 7절). 답 형식 지시와 풀이를 적는 습관, 시스템 프롬프트의 다른 지시 따르기는 남습니다(5절).</li>
<li><strong>방법 이름.</strong> 이 고치기를 CueUnbind라고 부릅니다(12월 7일까지는 WaitGate). 단서(cue)와 긴 풀이의 묶임을 푼다(unbind)는 뜻입니다.</li>
<li><strong>약한 곳.</strong> 가중치를 고치지 않고 입력에서 단서 둘(시스템 프롬프트의 앞 절, 답의 첫 낱말)을 빼도 고친 판과 구분되지 않는 길이와 정답률이 나옵니다(6절). 가중치 고치기가 입력을 바꾸는 것보다 낫다는 근거는 없습니다. 고친 판도 답의 첫 낱말을 Okay로 미리 넣으면 다시 길게 풉니다(Wait가 있는 답 34% → 83%). 지금 지표로는 긴 풀이로 가는 경향이 전체로 약해진 것과 단서에 묶인 것만 풀린 것을 가르지 못합니다(11절). 기반 모델은 Qwen2.5-7B-Instruct 하나입니다.</li>
<li><strong>12월 8일 기록.</strong> 고친 방법을 다른 seed로 학습한 표준 SFT에 처음부터 다시 적용해도 미리 정한 기준을 통과했습니다. 문항 3,000개를 네 번씩 푼 값으로도 통과입니다(길이 0.46배, 정답률 차 +1.0%p [+0.2, +1.7]). 표준 SFT보다 높게 나온 정답률은 표준 SFT가 길이 상한에 걸려 답을 내지 못한 문항에서 나오므로 "정답률을 지킨다"까지만 씁니다. 고칠 후보를 head 출력 전체로 넓혀 골라도 새 head는 뽑히지 않았습니다. 다른 seed로 학습한 A1, A2는 실험 글 메인 표의 세 벤치마크까지 쟀고, 3,000문항 × 4회의 정답률 판정은 하지 않았습니다. 크기가 다른 기반 모델(Qwen2.5-3B-Instruct)에서 같은 절차를 다시 하는 실험은 12-09에 학습 전에 그만두었습니다. 이번에는 Qwen2.5-7B-Instruct 하나로 이어 갑니다.</li>
<li><strong>새 결과(12-11).</strong> 질문은 남기고 시스템 프롬프트와 첫 토큰 loss만 빼고 다시 학습해도(빈 칸 학습) 표준 SFT보다 짧고(0.58배 [0.49, 0.67]) 정답률을 지키며, 쉬운 문제를 더 줄였습니다(깨끗한 MATH 500문항, 실험 글 결과 47). 학습 seed를 바꿔 다시 학습해도 같은 판정이 나왔습니다(0.50배 [0.43, 0.58], 정답률 손실 없음, 쉬운 문제를 더 줄임). 같은 문항에서 공식 QFFT와 길이(0.98배), 정답률(88.2% 대 89.0%), Wait가 있는 답(33% 대 38%)이 거의 같습니다(같다고 닫지는 못함). 시스템 프롬프트만 빼고 학습하면 Wait가 있는 답이 97%로 남습니다. 질문을 빼는 것이 꼭 필요하지는 않고, 긴 풀이 습관이 묶일 자리(시스템 프롬프트와 첫 토큰의 감독)를 비우는 것이 핵심이라는 쪽의 증거입니다. 12-12에 깨끗한 MATH 3,000문항 × 4회로 다시 재도 두 seed 모두 표준 SFT보다 짧고(0.66배, 0.64배) 정답률 손실이 없으며 쉬운 문제를 더 줄였고, 공식 QFFT에 정답률과 적응성(RAK)이 못지않았습니다(미리 정한 판정, 실험 글 결과 51). 다른 학습 자료(S1.1)로 같은 학습을 하면 표준 SFT의 0.53배로 짧아지고 쉬운 문제를 더 줄이며 S1.1 QFFT에 정답률이 못지않습니다. 다만 표준 SFT 대비 정답률은 문항마다 4회로는 통과였다가(−0.3%p [−1.8, +1.3]) 16회로 다시 재니 판정 불가입니다(−1.1%p [−2.3, +0.2], 실험 글 결과 53). 12-14에 방법 줄을 기준 줄과 같은 16회로 맞췄습니다. LIMO 빈 칸 학습은 GSM8K, MATH500, Minerva에서 통과하고, 경시 문제는 100문항으로 모으면 통과입니다(0.74배, +0.6%p [−1.6, +2.9], QFFT에도 정답률이 못지않음). S1.1은 GSM8K에서만 통과입니다(실험 글 결과 55, 57). S1.1 빈 칸 학습은 S1.1 QFFT보다 1.12–1.36배 긴데, 짧게 끝난 답에서는 그 차이의 대부분이 답을 낸 뒤 풀이를 한 번 더 쓰는 학습 자료의 형식에서 옵니다(탐색, 실험 글 결과 58).</li>
<li><strong>새 결과(12-15).</strong> 답의 첫 토큰을 똑같이 To로 고정해도 표준 SFT는 QFFT보다 길고(3,861 대 2,542 tokens) 답의 89%를 "I"로 이어 씁니다(QFFT 0%, 실험 글 결과 62). 표준 SFT에서 찾은 head와 뉴런을 학습으로 짧아진 모델 안에서 다시 재면, 지시문이 값을 움직이는 폭이 A2 0.36배, 빈 칸 학습 0.20배, QFFT 0.46배로 줄어 있습니다(탐색, 결과 63). head 20개는 점수가 낮은 head부터 빼서 후보를 만들고, 후보마다 답을 생성해 쉬운 문제가 여전히 짧은 가장 적은 수로 정했습니다(전체 효과의 81%, 결과 64).</li>
</ul>
</details>

<figure style="margin:1em 0;overflow-x:auto"><svg viewBox="0 0 700 400" role="img" aria-label="MATH500 난도별 답 하나의 평균 길이" style="width:100%;min-width:620px;max-width:700px;height:auto;display:block;font-family:'Noto Sans KR','Malgun Gothic','Apple SD Gothic Neo',system-ui,sans-serif"><rect x="0" y="0" width="700" height="400" fill="#ffffff"/><text x="16.0" y="26.0" font-size="15" text-anchor="start" font-weight="600" fill="#0b0b0b">MATH500 난도별 답 하나의 평균 길이</text><line x1="16.0" y1="50.0" x2="38.0" y2="50.0" stroke="#52514e" stroke-width="2" /><circle cx="27" cy="50" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"/><text x="44.0" y="54.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">표준 SFT</text><line x1="128.0" y1="50.0" x2="150.0" y2="50.0" stroke="#2a78d6" stroke-width="2" /><circle cx="139" cy="50" r="4" fill="#2a78d6" stroke="#ffffff" stroke-width="2"/><text x="156.0" y="54.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">QFFT</text><line x1="214.0" y1="50.0" x2="236.0" y2="50.0" stroke="#b3261e" stroke-width="2" /><circle cx="225" cy="50" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"/><text x="242.0" y="54.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">고친 표준 SFT</text><line x1="365.0" y1="50.0" x2="387.0" y2="50.0" stroke="#9a9893" stroke-width="2" stroke-dasharray="5 4"/><circle cx="376" cy="50" r="4" fill="#9a9893" stroke="#ffffff" stroke-width="2"/><text x="393.0" y="54.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">학습 전 모델</text><line x1="70.0" y1="342.0" x2="530.0" y2="342.0" stroke="#c9c7c2" stroke-width="1" /><text x="62.0" y="346.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">0</text><line x1="70.0" y1="276.0" x2="530.0" y2="276.0" stroke="#c9c7c2" stroke-width="1" /><text x="62.0" y="280.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">3,000</text><line x1="70.0" y1="210.0" x2="530.0" y2="210.0" stroke="#c9c7c2" stroke-width="1" /><text x="62.0" y="214.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">6,000</text><line x1="70.0" y1="144.0" x2="530.0" y2="144.0" stroke="#c9c7c2" stroke-width="1" /><text x="62.0" y="148.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">9,000</text><line x1="70.0" y1="78.0" x2="530.0" y2="78.0" stroke="#c9c7c2" stroke-width="1" /><text x="62.0" y="82.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">12,000</text><text x="62.0" y="66.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">tokens</text><text x="70.0" y="362.0" font-size="12" text-anchor="middle" font-weight="400" fill="#52514e">Level 1</text><text x="185.0" y="362.0" font-size="12" text-anchor="middle" font-weight="400" fill="#52514e">Level 2</text><text x="300.0" y="362.0" font-size="12" text-anchor="middle" font-weight="400" fill="#52514e">Level 3</text><text x="415.0" y="362.0" font-size="12" text-anchor="middle" font-weight="400" fill="#52514e">Level 4</text><text x="530.0" y="362.0" font-size="12" text-anchor="middle" font-weight="400" fill="#52514e">Level 5</text><text x="300.0" y="384.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">쉬움 → 어려움</text><polyline points="70.0,283.8 185.0,274.0 300.0,242.2 415.0,188.9 530.0,91.1" fill="none" stroke="#52514e" stroke-width="2" /><circle cx="70.0" cy="283.8" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"><title>표준 SFT, Level 1: 2,646 tokens</title></circle><circle cx="185.0" cy="274.0" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"><title>표준 SFT, Level 2: 3,092 tokens</title></circle><circle cx="300.0" cy="242.2" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"><title>표준 SFT, Level 3: 4,538 tokens</title></circle><circle cx="415.0" cy="188.9" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"><title>표준 SFT, Level 4: 6,961 tokens</title></circle><circle cx="530.0" cy="91.1" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"><title>표준 SFT, Level 5: 11,405 tokens</title></circle><text x="542.0" y="95.1" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">표준 SFT 11,405</text><polyline points="70.0,313.8 185.0,305.6 300.0,276.3 415.0,234.9 530.0,149.2" fill="none" stroke="#2a78d6" stroke-width="2" /><circle cx="70.0" cy="313.8" r="4" fill="#2a78d6" stroke="#ffffff" stroke-width="2"><title>QFFT, Level 1: 1,284 tokens</title></circle><circle cx="185.0" cy="305.6" r="4" fill="#2a78d6" stroke="#ffffff" stroke-width="2"><title>QFFT, Level 2: 1,654 tokens</title></circle><circle cx="300.0" cy="276.3" r="4" fill="#2a78d6" stroke="#ffffff" stroke-width="2"><title>QFFT, Level 3: 2,988 tokens</title></circle><circle cx="415.0" cy="234.9" r="4" fill="#2a78d6" stroke="#ffffff" stroke-width="2"><title>QFFT, Level 4: 4,868 tokens</title></circle><circle cx="530.0" cy="149.2" r="4" fill="#2a78d6" stroke="#ffffff" stroke-width="2"><title>QFFT, Level 5: 8,762 tokens</title></circle><text x="542.0" y="153.2" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">QFFT 8,762</text><polyline points="70.0,318.7 185.0,311.2 300.0,291.5 415.0,257.9 530.0,181.5" fill="none" stroke="#b3261e" stroke-width="2" /><circle cx="70.0" cy="318.7" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>고친 표준 SFT, Level 1: 1,058 tokens</title></circle><circle cx="185.0" cy="311.2" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>고친 표준 SFT, Level 2: 1,401 tokens</title></circle><circle cx="300.0" cy="291.5" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>고친 표준 SFT, Level 3: 2,294 tokens</title></circle><circle cx="415.0" cy="257.9" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>고친 표준 SFT, Level 4: 3,823 tokens</title></circle><circle cx="530.0" cy="181.5" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>고친 표준 SFT, Level 5: 7,296 tokens</title></circle><text x="542.0" y="185.5" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">고친 표준 SFT 7,296</text><polyline points="70.0,334.4 185.0,331.4 300.0,330.7 415.0,326.6 530.0,323.0" fill="none" stroke="#9a9893" stroke-width="2" stroke-dasharray="5 4"/><circle cx="70.0" cy="334.4" r="4" fill="#9a9893" stroke="#ffffff" stroke-width="2"><title>학습 전 모델, Level 1: 344 tokens</title></circle><circle cx="185.0" cy="331.4" r="4" fill="#9a9893" stroke="#ffffff" stroke-width="2"><title>학습 전 모델, Level 2: 483 tokens</title></circle><circle cx="300.0" cy="330.7" r="4" fill="#9a9893" stroke="#ffffff" stroke-width="2"><title>학습 전 모델, Level 3: 512 tokens</title></circle><circle cx="415.0" cy="326.6" r="4" fill="#9a9893" stroke="#ffffff" stroke-width="2"><title>학습 전 모델, Level 4: 702 tokens</title></circle><circle cx="530.0" cy="323.0" r="4" fill="#9a9893" stroke="#ffffff" stroke-width="2"><title>학습 전 모델, Level 5: 864 tokens</title></circle><text x="542.0" y="327.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">학습 전 모델 864</text></svg></figure>

## 1. 쉬운 문제에서도 풀이가 길어지는 현상

위 그림은 MATH500을 난도(Level 1–5)별로 나눠 답 하나의 평균 길이를 잰 것입니다. 표준 SFT는 가장 쉬운 Level 1에서도 2,646 tokens를 씁니다(학습 전 모델은 344 tokens). QFFT는 Level 1에서 1,284 tokens로 짧게 풀고, 어려울수록 길게 풉니다. 정답률은 81.0%, 81.4%로 비슷합니다.

답이 길어지는 것은 풀이 도중 "Wait"처럼 다시 확인하기에 들어가기 때문입니다. Wait가 없는 답은 어느 모델에서나 700–1,000 tokens쯤이고, 있는 답은 6,000–11,000 tokens입니다. 문제에 맞춰 길이를 바꾸는 모델(적응형)은 어려운 문제에서만 Wait에 들어갑니다. 이 관찰은 QFFT 논문(arXiv 2506.12860)에 있습니다.

## 2. 학습 형식이 만든 두 가지 단서

<figure style="margin:1em 0;overflow-x:auto"><svg viewBox="0 0 700 360" role="img" aria-label="학습 요소 두 개를 하나씩 뺀 네 모델의 Wait 비율" style="width:100%;min-width:620px;max-width:700px;height:auto;display:block;font-family:'Noto Sans KR','Malgun Gothic','Apple SD Gothic Neo',system-ui,sans-serif"><rect x="0" y="0" width="700" height="360" fill="#ffffff"/><text x="16.0" y="26.0" font-size="15" text-anchor="start" font-weight="600" fill="#0b0b0b">학습 요소 두 개를 하나씩 뺀 네 모델: 쉬운 문제(Level 1–2)에서 Wait가 있는 답</text><text x="305.0" y="58.0" font-size="13" text-anchor="middle" font-weight="600" fill="#0b0b0b">첫 토큰의 loss 있음</text><text x="555.0" y="58.0" font-size="13" text-anchor="middle" font-weight="600" fill="#0b0b0b">첫 토큰의 loss 없음</text><text x="176.0" y="129.0" font-size="13" text-anchor="end" font-weight="600" fill="#0b0b0b">학습 입력에 질문 있음</text><text x="176.0" y="259.0" font-size="13" text-anchor="end" font-weight="600" fill="#0b0b0b">학습 입력에 질문 없음</text><rect x="190" y="70" width="230" height="110" fill="#ffffff" stroke="#b3261e" stroke-width="2" stroke-dasharray="6 4"/><text x="204.0" y="94.0" font-size="13" text-anchor="start" font-weight="600" fill="#0b0b0b">표준 SFT</text><text x="204.0" y="112.0" font-size="11" text-anchor="start" font-weight="400" fill="#52514e"></text><text x="204.0" y="148.0" font-size="28" text-anchor="start" font-weight="600" fill="#b3261e">96%</text><text x="204.0" y="170.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">쉬운 문제도 길게</text><rect x="440" y="70" width="230" height="110" fill="#ffffff" stroke="#b3261e" stroke-width="2" stroke-dasharray="6 4"/><text x="454.0" y="94.0" font-size="13" text-anchor="start" font-weight="600" fill="#0b0b0b">첫 토큰의 loss만 뺀 SFT</text><text x="454.0" y="112.0" font-size="11" text-anchor="start" font-weight="400" fill="#52514e"></text><text x="454.0" y="148.0" font-size="28" text-anchor="start" font-weight="600" fill="#b3261e">93%</text><text x="454.0" y="170.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">쉬운 문제도 길게</text><rect x="190" y="200" width="230" height="110" fill="#ffffff" stroke="#b3261e" stroke-width="2" stroke-dasharray="6 4"/><text x="204.0" y="224.0" font-size="13" text-anchor="start" font-weight="600" fill="#0b0b0b">A1</text><text x="204.0" y="242.0" font-size="11" text-anchor="start" font-weight="400" fill="#52514e">질문 제거</text><text x="204.0" y="278.0" font-size="28" text-anchor="start" font-weight="600" fill="#b3261e">93%</text><text x="204.0" y="300.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">쉬운 문제도 길게</text><rect x="440" y="200" width="230" height="110" fill="#ffffff" stroke="#2a78d6" stroke-width="2" stroke-dasharray="6 4"/><text x="454.0" y="224.0" font-size="13" text-anchor="start" font-weight="600" fill="#0b0b0b">A2</text><text x="454.0" y="242.0" font-size="11" text-anchor="start" font-weight="400" fill="#52514e">질문 제거 + 첫 토큰의 loss 제외</text><text x="454.0" y="278.0" font-size="28" text-anchor="start" font-weight="600" fill="#2a78d6">30%</text><text x="454.0" y="300.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">난도에 맞춰 풂(QFFT 35%)</text><text x="16.0" y="344.0" font-size="11" text-anchor="start" font-weight="400" fill="#52514e">177문항 가운데 Level 1–2의 57문항, 답 1개, 최대 4,096 tokens. 둘 가운데 하나만 빼서는 적응형이 되지 않습니다.</text></svg></figure>

표준 SFT의 학습 입력에는 질문이 있고, 답의 첫 토큰에도 loss가 걸립니다. 둘 가운데 하나만 빼서는(A1, 첫 토큰의 loss만 뺀 SFT) 여전히 쉬운 문제도 길게 푸는 경향이 있었고, 둘 다 뺀 QF-free(A2)에서는 길이가 크게 줄었습니다. 이후 SF-free에서도 길이 감소를 확인했습니다. 모델 안에서 보면 두 요소가 잠금을 하나씩 만듭니다.

- **시작 쪽 잠금.** 첫 토큰의 loss가 주로 만듭니다. 답이 시작되는 자리에서 "긴 풀이로 시작하라"는 값이 커져(학습 전 +6, 표준 SFT +84), 답이 거의 늘 Okay, Alright처럼 긴 풀이의 첫머리로 시작합니다.
- **본문 쪽 잠금.** 질문과 시스템 프롬프트가 함께 있는 학습이 주로 만듭니다. 풀이하는 동안 head 20개가 시스템 프롬프트의 "Please reason step by step"을 읽고, 그것이 긴 풀이를 이어 가게 합니다.
- **증거.** 표준 SFT에서 두 곳을 함께 막아야 풀립니다. 쉬운 문제에서 Wait가 있는 답은 그대로 96%, 시작 쪽만 막으면 93%, 본문 쪽만 막으면 60%, 함께 막으면 23%입니다(A2 30%, QFFT 35%). 무작위 head 40개를 막으면 그대로입니다(89%).

## 3. 두 지점의 가중치를 고치는 방법

<figure style="margin:1em 0;overflow-x:auto"><svg viewBox="0 0 700 330" role="img" aria-label="고친 곳 두 군데" style="width:100%;min-width:620px;max-width:700px;height:auto;display:block;font-family:'Noto Sans KR','Malgun Gothic','Apple SD Gothic Neo',system-ui,sans-serif"><rect x="0" y="0" width="700" height="330" fill="#ffffff"/><defs><marker id="ahE" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#0b0b0b"/></marker></defs><text x="16.0" y="26.0" font-size="15" text-anchor="start" font-weight="600" fill="#0b0b0b">고친 곳 두 군데: 가중치의 0.12%, 학습 없음, 입력은 그대로</text><rect x="16" y="56" width="172" height="160" fill="#ffffff" stroke="#52514e" stroke-width="1.5" stroke-dasharray="5 4"/><text x="28.0" y="80.0" font-size="13" text-anchor="start" font-weight="600" fill="#0b0b0b">입력</text><text x="28.0" y="106.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">시스템 프롬프트</text><text x="28.0" y="128.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">"Please reason step by</text><text x="28.0" y="150.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">step, and put your final</text><text x="28.0" y="172.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">answer within \boxed{}."</text><text x="28.0" y="194.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">+ 문제</text><rect x="236" y="46" width="236" height="180" fill="#ffffff" stroke="#0b0b0b" stroke-width="2"/><text x="250.0" y="70.0" font-size="13" text-anchor="start" font-weight="600" fill="#0b0b0b">표준 SFT(28개 layer)</text><rect x="250" y="86" width="208" height="54" fill="#ffffff" stroke="#b3261e" stroke-width="2" stroke-dasharray="6 4"/><text x="262.0" y="108.0" font-size="12" text-anchor="start" font-weight="600" fill="#0b0b0b">① 11–20번 layer의 head 20개</text><text x="262.0" y="128.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">시스템 프롬프트를 읽는 통로</text><rect x="250" y="156" width="208" height="54" fill="#ffffff" stroke="#b3261e" stroke-width="2" stroke-dasharray="6 4"/><text x="262.0" y="178.0" font-size="12" text-anchor="start" font-weight="600" fill="#0b0b0b">② 21번 layer의 뉴런 64개</text><text x="262.0" y="198.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">응답 시작 직전에 강하게 반응</text><rect x="520" y="56" width="164" height="160" fill="#ffffff" stroke="#2a78d6" stroke-width="2"/><text x="534.0" y="80.0" font-size="13" text-anchor="start" font-weight="600" fill="#0b0b0b">답</text><text x="534.0" y="110.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">쉬운 문제: 짧게</text><text x="534.0" y="134.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">어려운 문제: 길게</text><text x="534.0" y="166.0" font-size="12" text-anchor="start" font-weight="600" fill="#2a78d6">문항별 배분 비교</text><line x1="188.0" y1="136.0" x2="232.0" y2="136.0" stroke="#0b0b0b" stroke-width="1.5" marker-end="url(#ahE)"/><line x1="472.0" y1="136.0" x2="516.0" y2="136.0" stroke="#0b0b0b" stroke-width="1.5" marker-end="url(#ahE)"/><text x="16.0" y="262.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">① 그 head들의 출력 가중치에서 시스템 프롬프트 앞 절 "Please reason step by step,"의 값이 놓인 방향을 지웁니다.</text><text x="34.0" y="282.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">다른 위치에서 같은 방향으로 전달되는 값도 달라질 수 있습니다.</text><text x="16.0" y="306.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">② 응답 시작 직전에 강하게 반응하는 뉴런 64개의 출력에 방향 하나를 더해, 그 자리를 "짧게 시작" 쪽으로 옮깁니다.</text></svg></figure>

학습은 하지 않습니다. 고친 모델은 보통 모델처럼 저장해 보통 추론 엔진으로 그대로 돌리고, 입력도 바꾸지 않습니다. 학습할 때 head 20개를 막고 SFT를 해 보면 잠금이 다른 head로 옮겨 가서, 학습이 끝난 뒤 고치는 쪽을 택했습니다.

고친 자리(어느 layer의 어느 가중치인지)와 값을 정한 기준은 [실험 글의 결과 6](../experiments/2026-11-25-b-where-adaptivity-comes-from.html)에 그림과 표로 있습니다.

12-03부터는 고칠 head를 gate 학습으로 고릅니다. 닫는 head 수에 따라 Wait에 들어가는 답의 비율이 정해집니다(0개 99%, 3개 68%, 9개 52%, 21개 48%. A2 46%, QFFT 49%).

## 4. 기준 모델과 비교한 정답률과 길이

<figure style="margin:1em 0;overflow-x:auto"><svg viewBox="0 0 700 396" role="img" aria-label="벤치마크별 길이와 정답률 차" style="width:100%;min-width:620px;max-width:700px;height:auto;display:block;font-family:'Noto Sans KR','Malgun Gothic','Apple SD Gothic Neo',system-ui,sans-serif"><rect x="0" y="0" width="700" height="396" fill="#ffffff"/><text x="16.0" y="26.0" font-size="15" text-anchor="start" font-weight="600" fill="#0b0b0b">쉬운 벤치마크일수록 더 짧게, 정답률은 그대로</text><text x="16.0" y="50.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">head 9개만 고친 표준 SFT의 길이(표준 SFT = 1)와 정답률 차</text><line x1="112.0" y1="68.0" x2="112.0" y2="340.0" stroke="#c9c7c2" stroke-width="1" /><text x="112.0" y="356.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">0</text><line x1="217.0" y1="68.0" x2="217.0" y2="340.0" stroke="#c9c7c2" stroke-width="1" /><text x="217.0" y="356.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">0.25</text><line x1="322.0" y1="68.0" x2="322.0" y2="340.0" stroke="#c9c7c2" stroke-width="1" /><text x="322.0" y="356.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">0.5</text><line x1="427.0" y1="68.0" x2="427.0" y2="340.0" stroke="#c9c7c2" stroke-width="1" /><text x="427.0" y="356.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">0.75</text><line x1="532.0" y1="68.0" x2="532.0" y2="340.0" stroke="#c9c7c2" stroke-width="1" /><text x="532.0" y="356.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">1</text><line x1="532.0" y1="68.0" x2="532.0" y2="340.0" stroke="#52514e" stroke-width="1.5" stroke-dasharray="4 3"/><text x="532.0" y="62.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">표준 SFT</text><text x="608.0" y="62.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">정답률 차</text><text x="102.0" y="91.0" font-size="12" text-anchor="end" font-weight="400" fill="#0b0b0b">GSM8K</text><rect x="112" y="74" width="134.4" height="26" rx="2" fill="#b3261e"><title>GSM8K: 0.32배, 정답률 차 −0.1%p</title></rect><text x="252.4" y="91.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">0.32배</text><text x="608.0" y="91.0" font-size="12" text-anchor="middle" font-weight="400" fill="#0b0b0b">−0.1%p</text><text x="102.0" y="129.0" font-size="12" text-anchor="end" font-weight="400" fill="#0b0b0b">Minerva</text><rect x="112" y="112" width="176.4" height="26" rx="2" fill="#b3261e"><title>Minerva: 0.42배, 정답률 차 +1.5%p</title></rect><text x="294.4" y="129.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">0.42배</text><text x="608.0" y="129.0" font-size="12" text-anchor="middle" font-weight="400" fill="#0b0b0b">+1.5%p</text><text x="102.0" y="167.0" font-size="12" text-anchor="end" font-weight="400" fill="#0b0b0b">MATH 묶음 1</text><rect x="112" y="150" width="218.4" height="26" rx="2" fill="#b3261e"><title>MATH 묶음 1: 0.52배, 정답률 차 +0.7%p</title></rect><text x="336.4" y="167.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">0.52배</text><text x="608.0" y="167.0" font-size="12" text-anchor="middle" font-weight="400" fill="#0b0b0b">+0.7%p</text><text x="102.0" y="205.0" font-size="12" text-anchor="end" font-weight="400" fill="#0b0b0b">MATH 묶음 2</text><rect x="112" y="188" width="222.6" height="26" rx="2" fill="#b3261e"><title>MATH 묶음 2: 0.53배, 정답률 차 +0.5%p</title></rect><text x="340.6" y="205.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">0.53배</text><text x="608.0" y="205.0" font-size="12" text-anchor="middle" font-weight="400" fill="#0b0b0b">+0.5%p</text><text x="102.0" y="243.0" font-size="12" text-anchor="end" font-weight="400" fill="#0b0b0b">AMC23</text><rect x="112" y="226" width="285.6" height="26" rx="2" fill="#b3261e"><title>AMC23: 0.68배, 정답률 차 +0.8%p</title></rect><text x="403.6" y="243.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">0.68배</text><text x="608.0" y="243.0" font-size="12" text-anchor="middle" font-weight="400" fill="#0b0b0b">+0.8%p</text><text x="102.0" y="281.0" font-size="12" text-anchor="end" font-weight="400" fill="#0b0b0b">AIME25</text><rect x="112" y="264" width="310.8" height="26" rx="2" fill="#b3261e"><title>AIME25: 0.74배, 정답률 차 +0.4%p</title></rect><text x="428.8" y="281.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">0.74배</text><text x="608.0" y="281.0" font-size="12" text-anchor="middle" font-weight="400" fill="#0b0b0b">+0.4%p</text><text x="102.0" y="319.0" font-size="12" text-anchor="end" font-weight="400" fill="#0b0b0b">AIME24</text><rect x="112" y="302" width="348.6" height="26" rx="2" fill="#b3261e"><title>AIME24: 0.83배, 정답률 차 +0.8%p</title></rect><text x="466.6" y="319.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">0.83배</text><text x="608.0" y="319.0" font-size="12" text-anchor="middle" font-weight="400" fill="#0b0b0b">+0.8%p</text><text x="16.0" y="382.0" font-size="11" text-anchor="start" font-weight="400" fill="#52514e">쉬움 → 어려움 순(위에서 아래). 같은 문항끼리 견준 값입니다. GSM8K와 Minerva 4회, MATH 2회, 경시 문제 8회 기준입니다.</text></svg></figure>

| 벤치마크 | 길이(표준 SFT 대비) | 정답률 차 [95% 구간] | 미리 정한 판정 |
|---|---|---|---|
| GSM8K(1,319문항 × 4회) | 0.32배 | −0.1%p [−1.0, +0.7] | 통과 |
| Minerva(272문항 × 4회) | 0.42배 | +1.5%p [−0.4, +3.7] | 통과 |
| MATH, 새 문항 묶음 1(1,500문항 × 2회) | 0.52배 | +0.7%p [−0.8, +2.1] | 통과 |
| MATH, 새 문항 묶음 2(1,500문항 × 2회) | 0.53배 | +0.5%p [−0.8, +1.9] | 통과 |
| 경시 문제(AMC23, AIME24, AIME25. 100문항 × 8회) | 0.74배 | +0.7%p [−1.5, +2.8] | 통과 |

- head 9개만 고친 판의 값입니다. 판정 규칙은 결과를 보기 전에 정했습니다. 길이의 95% 구간 상한이 0.90배 미만이고, 정답률 차의 구간 하한이 −2%p 이상이면 통과입니다.
- MATH500에는 고칠 곳을 고를 때 본 문항이 섞여 있어, MATH는 MATH500 밖의 문항 두 묶음으로 쟀습니다. 둘째 묶음은 head를 고르는 데도 쓰지 않았습니다.
- 경시 문제는 하나씩 보면 문항이 30–40개라 판정이 나지 않고(길이 0.68–0.83배, 정답률 차 +0.4–+0.8%p), 셋을 합치면 통과입니다.
- head 20개를 고친 앞선 판은 더 짧지만(GSM8K 0.26배, MATH 0.44배) 짧은 답의 3.7%가 정답을 `\boxed{}` 안에 넣지 않아 GSM8K의 공식 채점이 1.7%p 낮았습니다. head 9개 판은 그런 답이 늘지 않습니다(1.7%, 표준 SFT 1.8%).
- 다른 자료(S1.1)로 학습한 표준 SFT에 같은 고치기(head 20개 판)를 다시 찾지 않고 그대로 쓰면 길이와 배분은 옮겨 갑니다. 정답률은 GSM8K에서 통과했고(길이 0.30배, 차 −0.4%p [−1.2, +0.4]), Minerva와 경시 문제에서는 16회로 재도 S1.1 표준 SFT보다 2.3–2.5%p 낮았습니다.
- 고칠 head를 고르는 데 다시 학습한 모델(A2)이 없어도 됩니다. 표준 SFT 자신만으로 고른 head 9개 판은 MATH 새 문항 묶음 1에서 길이 0.49배, 정답률 차 −0.1%p [−1.6, +1.3]로 통과했습니다. A2, QFFT와 견주면 길이가 1.02배, 1.00배이고 Wait가 있는 답의 비율 차도 2%p 안쪽입니다. 둘째 묶음(0.49배, +0.1%p [−1.2, +1.5]), GSM8K(0.31배, +0.2%p [−0.6, +0.9]), Minerva(0.37배, +2.2%p [−0.1, +4.4]), 경시 문제 100문항(0.73배, +0.8%p [−1.8, +3.5])에서도 통과했습니다.
- **최종 판정(12-06).** 같은 MATH 문항 3,000개를 모델마다 네 번씩 풀게 하면 세 판 모두 통과입니다. head 9개 판은 길이 0.53배에 정답률 차 +0.9%p [+0.1, +1.6], A2 없이 고른 head 9개 판은 0.50배에 +0.5%p [−0.3, +1.3], head 20개 판은 0.43배에 +0.2%p [−0.6, +1.0]입니다.
- **QFFT와 견주면** 세 판의 정답률이 0.4, 0.8, 1.2%p 낮습니다. 차는 모두 2%p 안이지만 뒤의 두 판은 구간이 0 아래입니다. 많이 고칠수록 짧아지고 QFFT와의 차가 커집니다. 다시 학습한 QFFT와 A2는 절반 길이에 정답률이 표준 SFT보다 1.0–1.3%p 높게 나왔습니다(결과를 본 뒤의 값이라, 다른 seed로 다시 학습해 확인하는 중입니다).
- **다른 seed(12-07 ~ 12-08).** 다른 seed로 학습한 표준 SFT에 같은 절차를 처음부터 다시 적용해도 통과했습니다. 고른 head 9개가 seed 42 때와 같았고, MATH 새 문항 1,500개를 두 번씩 풀면 길이 0.46배 [0.44, 0.48], 정답률 차 +0.2%p [−1.3, +1.7]입니다. 3,000개를 네 번씩 풀면 길이 0.46배 [0.45, 0.47], 정답률 차 +1.0%p [+0.2, +1.7]입니다. 높게 나온 정답률은 표준 SFT가 길이 상한(32,000 tokens)에 걸려 답을 내지 못한 문항에서 나옵니다.

<figure style="margin:1em 0;overflow-x:auto"><svg viewBox="0 0 700 460" role="img" aria-label="전체 크기 평가의 난도별 Wait 비율" style="width:100%;min-width:620px;max-width:700px;height:auto;display:block;font-family:'Noto Sans KR','Malgun Gothic','Apple SD Gothic Neo',system-ui,sans-serif"><defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#0b0b0b"/></marker></defs><rect x="0" y="0" width="700" height="460" fill="#ffffff"/><line x1="62.0" y1="300.0" x2="680.0" y2="300.0" stroke="#c9c7c2" stroke-width="1" /><text x="54.0" y="304.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">0%</text><line x1="62.0" y1="236.0" x2="680.0" y2="236.0" stroke="#c9c7c2" stroke-width="1" /><text x="54.0" y="240.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">25%</text><line x1="62.0" y1="172.0" x2="680.0" y2="172.0" stroke="#c9c7c2" stroke-width="1" /><text x="54.0" y="176.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">50%</text><line x1="62.0" y1="108.0" x2="680.0" y2="108.0" stroke="#c9c7c2" stroke-width="1" /><text x="54.0" y="112.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">75%</text><line x1="62.0" y1="44.0" x2="680.0" y2="44.0" stroke="#c9c7c2" stroke-width="1" /><text x="54.0" y="48.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">100%</text><line x1="92.0" y1="300.0" x2="92.0" y2="305.0" stroke="#52514e" stroke-width="1" /><text x="92.0" y="319.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">GSM8K</text><line x1="185.0" y1="300.0" x2="185.0" y2="305.0" stroke="#52514e" stroke-width="1" /><text x="185.0" y="319.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">Level 1</text><line x1="278.0" y1="300.0" x2="278.0" y2="305.0" stroke="#52514e" stroke-width="1" /><text x="278.0" y="319.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">Level 2</text><line x1="371.0" y1="300.0" x2="371.0" y2="305.0" stroke="#52514e" stroke-width="1" /><text x="371.0" y="319.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">Level 3</text><line x1="464.0" y1="300.0" x2="464.0" y2="305.0" stroke="#52514e" stroke-width="1" /><text x="464.0" y="319.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">Level 4</text><line x1="557.0" y1="300.0" x2="557.0" y2="305.0" stroke="#52514e" stroke-width="1" /><text x="557.0" y="319.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">Level 5</text><line x1="650.0" y1="300.0" x2="650.0" y2="305.0" stroke="#52514e" stroke-width="1" /><text x="650.0" y="319.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">AIME25</text><text x="371.0" y="342.0" font-size="12" text-anchor="middle" font-weight="400" fill="#0b0b0b">쉬운 쪽 ← 벤치마크와 MATH500의 난도 → 어려운 쪽</text><text x="12.0" y="22.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">Wait가 있는 답의 비율</text><line x1="185.0" y1="50.3" x2="278.0" y2="50.0" stroke="#52514e" stroke-width="1.8" stroke-dasharray="6 4"/><line x1="278.0" y1="50.0" x2="371.0" y2="46.3" stroke="#52514e" stroke-width="1.8" stroke-dasharray="6 4"/><line x1="371.0" y1="46.3" x2="464.0" y2="46.8" stroke="#52514e" stroke-width="1.8" stroke-dasharray="6 4"/><line x1="464.0" y1="46.8" x2="557.0" y2="44.4" stroke="#52514e" stroke-width="1.8" stroke-dasharray="6 4"/><circle cx="92.0" cy="46.0" r="4.8" fill="#52514e" stroke="#ffffff" stroke-width="1.5"><title>표준 SFT: 99% (답 4800개)</title></circle><circle cx="185.0" cy="50.3" r="4.8" fill="#52514e" stroke="#ffffff" stroke-width="1.5"><title>표준 SFT: 98% (답 688개)</title></circle><circle cx="278.0" cy="50.0" r="4.8" fill="#52514e" stroke="#ffffff" stroke-width="1.5"><title>표준 SFT: 98% (답 1440개)</title></circle><circle cx="371.0" cy="46.3" r="4.8" fill="#52514e" stroke="#ffffff" stroke-width="1.5"><title>표준 SFT: 99% (답 1680개)</title></circle><circle cx="464.0" cy="46.8" r="4.8" fill="#52514e" stroke="#ffffff" stroke-width="1.5"><title>표준 SFT: 99% (답 2048개)</title></circle><circle cx="557.0" cy="44.4" r="4.8" fill="#52514e" stroke="#ffffff" stroke-width="1.5"><title>표준 SFT: 100% (답 2144개)</title></circle><circle cx="650.0" cy="44.0" r="4.8" fill="#52514e" stroke="#ffffff" stroke-width="1.5"><title>표준 SFT: 100% (답 480개)</title></circle><line x1="60.0" y1="378.0" x2="86.0" y2="378.0" stroke="#52514e" stroke-width="1.8" stroke-dasharray="6 4"/><text x="92.0" y="382.0" font-size="11.5" text-anchor="start" font-weight="400" fill="#0b0b0b">표준 SFT</text><text x="92.0" y="396.0" font-size="10.5" text-anchor="start" font-weight="400" fill="#52514e">Level 1 98% → Level 5 100%</text><line x1="185.0" y1="258.3" x2="278.0" y2="239.6" stroke="#b3261e" stroke-width="2.2" stroke-dasharray="5 4"/><line x1="278.0" y1="239.6" x2="371.0" y2="219.5" stroke="#b3261e" stroke-width="2.2" stroke-dasharray="5 4"/><line x1="371.0" y1="219.5" x2="464.0" y2="195.5" stroke="#b3261e" stroke-width="2.2" stroke-dasharray="5 4"/><line x1="464.0" y1="195.5" x2="557.0" y2="143.3" stroke="#b3261e" stroke-width="2.2" stroke-dasharray="5 4"/><circle cx="92.0" cy="263.7" r="4.8" fill="#b3261e" stroke="#ffffff" stroke-width="1.5"><title>가중치만 고침(문장 15자리): 14% (답 600개)</title></circle><circle cx="185.0" cy="258.3" r="4.8" fill="#b3261e" stroke="#ffffff" stroke-width="1.5"><title>가중치만 고침(문장 15자리): 16% (답 172개)</title></circle><circle cx="278.0" cy="239.6" r="4.8" fill="#b3261e" stroke="#ffffff" stroke-width="1.5"><title>가중치만 고침(문장 15자리): 24% (답 360개)</title></circle><circle cx="371.0" cy="219.5" r="4.8" fill="#b3261e" stroke="#ffffff" stroke-width="1.5"><title>가중치만 고침(문장 15자리): 31% (답 420개)</title></circle><circle cx="464.0" cy="195.5" r="4.8" fill="#b3261e" stroke="#ffffff" stroke-width="1.5"><title>가중치만 고침(문장 15자리): 41% (답 512개)</title></circle><circle cx="557.0" cy="143.3" r="4.8" fill="#b3261e" stroke="#ffffff" stroke-width="1.5"><title>가중치만 고침(문장 15자리): 61% (답 536개)</title></circle><line x1="272.0" y1="378.0" x2="298.0" y2="378.0" stroke="#b3261e" stroke-width="2.2" stroke-dasharray="5 4"/><text x="304.0" y="382.0" font-size="11.5" text-anchor="start" font-weight="400" fill="#0b0b0b">가중치만 고침(문장 15자리)</text><text x="304.0" y="396.0" font-size="10.5" text-anchor="start" font-weight="400" fill="#52514e">Level 1 16% → Level 5 61%</text><line x1="185.0" y1="243.4" x2="278.0" y2="238.1" stroke="#b3261e" stroke-width="2.2" /><line x1="278.0" y1="238.1" x2="371.0" y2="220.8" stroke="#b3261e" stroke-width="2.2" /><line x1="371.0" y1="220.8" x2="464.0" y2="198.0" stroke="#b3261e" stroke-width="2.2" /><line x1="464.0" y1="198.0" x2="557.0" y2="139.5" stroke="#b3261e" stroke-width="2.2" /><circle cx="92.0" cy="261.2" r="4.8" fill="#b3261e" stroke="#ffffff" stroke-width="1.5"><title>가중치만 고침(앞 절): 15% (답 600개)</title></circle><circle cx="185.0" cy="243.4" r="4.8" fill="#b3261e" stroke="#ffffff" stroke-width="1.5"><title>가중치만 고침(앞 절): 22% (답 172개)</title></circle><circle cx="278.0" cy="238.1" r="4.8" fill="#b3261e" stroke="#ffffff" stroke-width="1.5"><title>가중치만 고침(앞 절): 24% (답 360개)</title></circle><circle cx="371.0" cy="220.8" r="4.8" fill="#b3261e" stroke="#ffffff" stroke-width="1.5"><title>가중치만 고침(앞 절): 31% (답 420개)</title></circle><circle cx="464.0" cy="198.0" r="4.8" fill="#b3261e" stroke="#ffffff" stroke-width="1.5"><title>가중치만 고침(앞 절): 40% (답 512개)</title></circle><circle cx="557.0" cy="139.5" r="4.8" fill="#b3261e" stroke="#ffffff" stroke-width="1.5"><title>가중치만 고침(앞 절): 63% (답 536개)</title></circle><circle cx="650.0" cy="61.1" r="4.8" fill="#b3261e" stroke="#ffffff" stroke-width="1.5"><title>가중치만 고침(앞 절): 93% (답 240개)</title></circle><line x1="484.0" y1="378.0" x2="510.0" y2="378.0" stroke="#b3261e" stroke-width="2.2" /><text x="516.0" y="382.0" font-size="11.5" text-anchor="start" font-weight="600" fill="#0b0b0b">가중치만 고침(앞 절)</text><text x="516.0" y="396.0" font-size="10.5" text-anchor="start" font-weight="400" fill="#52514e">Level 1 22% → Level 5 63%</text><line x1="185.0" y1="233.8" x2="278.0" y2="222.5" stroke="#2a78d6" stroke-width="1.8" /><line x1="278.0" y1="222.5" x2="371.0" y2="198.1" stroke="#2a78d6" stroke-width="1.8" /><line x1="371.0" y1="198.1" x2="464.0" y2="170.2" stroke="#2a78d6" stroke-width="1.8" /><line x1="464.0" y1="170.2" x2="557.0" y2="113.9" stroke="#2a78d6" stroke-width="1.8" /><rect x="87.5" y="231.7" width="9" height="9" fill="#2a78d6" stroke="#ffffff" stroke-width="1.5"><title>QFFT: 25% (답 4800개)</title></rect><rect x="180.5" y="229.3" width="9" height="9" fill="#2a78d6" stroke="#ffffff" stroke-width="1.5"><title>QFFT: 26% (답 688개)</title></rect><rect x="273.5" y="218.0" width="9" height="9" fill="#2a78d6" stroke="#ffffff" stroke-width="1.5"><title>QFFT: 30% (답 1440개)</title></rect><rect x="366.5" y="193.6" width="9" height="9" fill="#2a78d6" stroke="#ffffff" stroke-width="1.5"><title>QFFT: 40% (답 1680개)</title></rect><rect x="459.5" y="165.8" width="9" height="9" fill="#2a78d6" stroke="#ffffff" stroke-width="1.5"><title>QFFT: 51% (답 2048개)</title></rect><rect x="552.5" y="109.4" width="9" height="9" fill="#2a78d6" stroke="#ffffff" stroke-width="1.5"><title>QFFT: 73% (답 2144개)</title></rect><rect x="645.5" y="59.2" width="9" height="9" fill="#2a78d6" stroke="#ffffff" stroke-width="1.5"><title>QFFT: 92% (답 480개)</title></rect><line x1="60.0" y1="418.0" x2="86.0" y2="418.0" stroke="#2a78d6" stroke-width="1.8" /><text x="92.0" y="422.0" font-size="11.5" text-anchor="start" font-weight="400" fill="#0b0b0b">QFFT</text><text x="92.0" y="436.0" font-size="10.5" text-anchor="start" font-weight="400" fill="#52514e">Level 1 26% → Level 5 73%</text><line x1="185.0" y1="237.1" x2="278.0" y2="227.3" stroke="#2a78d6" stroke-width="1.8" stroke-dasharray="2 3"/><line x1="278.0" y1="227.3" x2="371.0" y2="205.5" stroke="#2a78d6" stroke-width="1.8" stroke-dasharray="2 3"/><line x1="371.0" y1="205.5" x2="464.0" y2="184.6" stroke="#2a78d6" stroke-width="1.8" stroke-dasharray="2 3"/><line x1="464.0" y1="184.6" x2="557.0" y2="133.0" stroke="#2a78d6" stroke-width="1.8" stroke-dasharray="2 3"/><circle cx="92.0" cy="226.9" r="4.5" fill="#ffffff" stroke="#2a78d6" stroke-width="2"><title>A2: 29% (답 4800개)</title></circle><circle cx="185.0" cy="237.1" r="4.5" fill="#ffffff" stroke="#2a78d6" stroke-width="2"><title>A2: 25% (답 688개)</title></circle><circle cx="278.0" cy="227.3" r="4.5" fill="#ffffff" stroke="#2a78d6" stroke-width="2"><title>A2: 28% (답 1440개)</title></circle><circle cx="371.0" cy="205.5" r="4.5" fill="#ffffff" stroke="#2a78d6" stroke-width="2"><title>A2: 37% (답 1680개)</title></circle><circle cx="464.0" cy="184.6" r="4.5" fill="#ffffff" stroke="#2a78d6" stroke-width="2"><title>A2: 45% (답 2048개)</title></circle><circle cx="557.0" cy="133.0" r="4.5" fill="#ffffff" stroke="#2a78d6" stroke-width="2"><title>A2: 65% (답 2144개)</title></circle><circle cx="650.0" cy="68.5" r="4.5" fill="#ffffff" stroke="#2a78d6" stroke-width="2"><title>A2: 90% (답 480개)</title></circle><line x1="272.0" y1="418.0" x2="298.0" y2="418.0" stroke="#2a78d6" stroke-width="1.8" stroke-dasharray="2 3"/><text x="304.0" y="422.0" font-size="11.5" text-anchor="start" font-weight="400" fill="#0b0b0b">A2</text><text x="304.0" y="436.0" font-size="10.5" text-anchor="start" font-weight="400" fill="#52514e">Level 1 25% → Level 5 65%</text><line x1="185.0" y1="300.0" x2="278.0" y2="300.0" stroke="#c9c7c2" stroke-width="1.8" /><line x1="278.0" y1="300.0" x2="371.0" y2="300.0" stroke="#c9c7c2" stroke-width="1.8" /><line x1="371.0" y1="300.0" x2="464.0" y2="300.0" stroke="#c9c7c2" stroke-width="1.8" /><line x1="464.0" y1="300.0" x2="557.0" y2="300.0" stroke="#c9c7c2" stroke-width="1.8" /><circle cx="92.0" cy="299.9" r="4.8" fill="#c9c7c2" stroke="#ffffff" stroke-width="1.5"><title>학습 전 모델: 0% (답 4800개)</title></circle><circle cx="185.0" cy="300.0" r="4.8" fill="#c9c7c2" stroke="#ffffff" stroke-width="1.5"><title>학습 전 모델: 0% (답 688개)</title></circle><circle cx="278.0" cy="300.0" r="4.8" fill="#c9c7c2" stroke="#ffffff" stroke-width="1.5"><title>학습 전 모델: 0% (답 1440개)</title></circle><circle cx="371.0" cy="300.0" r="4.8" fill="#c9c7c2" stroke="#ffffff" stroke-width="1.5"><title>학습 전 모델: 0% (답 1680개)</title></circle><circle cx="464.0" cy="300.0" r="4.8" fill="#c9c7c2" stroke="#ffffff" stroke-width="1.5"><title>학습 전 모델: 0% (답 2048개)</title></circle><circle cx="557.0" cy="300.0" r="4.8" fill="#c9c7c2" stroke="#ffffff" stroke-width="1.5"><title>학습 전 모델: 0% (답 2144개)</title></circle><circle cx="650.0" cy="300.0" r="4.8" fill="#c9c7c2" stroke="#ffffff" stroke-width="1.5"><title>학습 전 모델: 0% (답 480개)</title></circle><line x1="484.0" y1="418.0" x2="510.0" y2="418.0" stroke="#c9c7c2" stroke-width="1.8" /><text x="516.0" y="422.0" font-size="11.5" text-anchor="start" font-weight="400" fill="#0b0b0b">학습 전 모델</text><text x="516.0" y="436.0" font-size="10.5" text-anchor="start" font-weight="400" fill="#52514e">Level 1 0% → Level 5 0%</text></svg><figcaption class="small" style="margin-top:4px">전체 크기 평가에서 Wait가 있는 답의 비율. 가로는 쉬운 쪽에서 어려운 쪽 순서(GSM8K 300문항, MATH500의 Level 1–5, AIME25)이고, 점에 마우스를 올리면 값과 답 수가 보입니다. 표준 SFT는 어디서나 거의 모든 답이 Wait에 들어가고, 가중치만 고친 표준 SFT는 QFFT, A2처럼 난도를 따라 올라갑니다. 표준 평가(16회)와 고친 모델의 칸(MATH500 4회, GSM8K 2회)에서 같은 정의로 셌습니다.</figcaption></figure>

난도별로 보면 고친 모델도 QFFT처럼 어려운 문제일수록 Wait에 많이 들어갑니다(이 그림은 head 20개 판의 값입니다).

## 5. 지운 뒤에 남는 것과 잃는 것

시스템 프롬프트는 긴 풀이를 켜는 일 말고도, 답을 `\boxed{}` 안에 쓰게 하고 풀이를 적게 하는 일을 합니다. head를 고치면 이 효과까지 사라지는지 저장된 답으로 확인했습니다.

| 무엇을 보나 | 표준 SFT | 고친 판 | 시스템 프롬프트를 통째로 뺀 경우 |
|---|---|---|---|
| 정답을 `\boxed{}` 안에 쓴 답, MATH | 96.9% | 98.8% | 95.8% |
| 정답을 `\boxed{}` 안에 쓴 답, GSM8K | 98.2% | 97.5% | 75.5% |
| 짧게 푼 답 가운데 풀이를 적은 답 | 해당 답이 거의 없음 | 100% | 100% |

- **남는 것.** 답 형식 지시와 풀이를 적는 습관은 남습니다. 시스템 프롬프트를 통째로 빼면 GSM8K에서 넷 중 하나가 `\boxed{}` 없이 끝납니다. 어려운 문제에서의 긴 풀이도 남습니다(가장 어려운 Level 5에서 Wait가 있는 답 69%).
- **잃는 것과 얻는 것.** 아래 표처럼 짧게 푼 답에서 틀린 답이 1.3%p 늘고, 끝내지 못하는 답이 1.8%p 줄어 정답률은 구분되지 않습니다.

| 답의 종류 | 표준 SFT | head 9개만 고친 판 | QFFT |
|---|---|---|---|
| 정답 | 80.4% | 81.0% | 81.1% |
| 길이 상한(32,000 tokens)까지 가서 끝내지 못함 | 2.7% | 0.9% | 1.9% |
| 끝냈지만 `\boxed{}`가 없음 | 0.7% | 0.5% | 0.3% |
| `\boxed{}` 안의 답이 틀림 | 16.2% | 17.5% | 16.7% |

- 고친 판의 MATH 값과 아래 표는 head 9개 판(깨끗한 MATH 문항 1,500개 × 2회)이고, GSM8K 값과 통째로 뺀 경우는 head 20개 판과 같은 문항(MATH500, GSM8K 300문항)에서 잰 값입니다. 표준 SFT의 GSM8K 값은 전체 1,319문항의 표준 평가입니다. 결과를 본 뒤의 분석입니다(탐색).
- **다른 지시도 계속 따릅니다.** 시스템 프롬프트에 새 지시를 넣고, 그 지시를 따른 답의 비율을 head를 고치기 전과 뒤에 쟀습니다(GSM8K 300문항. 고치기 전은 시작 쪽만 고친 표준 SFT). 미리 정한 기준(차의 구간 하한이 −10%p 이상)으로 세 지시 모두 유지입니다.

| 넣은 지시 | 고치기 전 | head 9개를 고친 뒤 | 차 [95% 구간] | 판정 |
|---|---|---|---|---|
| 답 뒤에 DONE 한 줄을 더 쓰기 | 43% | 76% | +32.7%p [+26.0, +39.7] | 유지 |
| 풀이 전체를 한국어로 쓰기 | 52% | 52% | +0.7%p [−6.0, +7.7] | 유지 |
| 앞 절을 "풀이를 한국어로 쓰기"로 바꿈 | 77% | 82% | +5.7%p [+1.0, +10.3] | 유지 |

- **어느 head의 몫인가.** 고른 9개 가운데 풀이 도중 앞 절을 읽는 head는 5개입니다. 그 5개만 고쳐도 Wait가 있는 답이 98%에서 46%로 줄어, 9개를 다 고쳤을 때(40%) 줄어든 양의 89%가 나옵니다.
- **왜 이 9개인가(12-09).** 앞 절을 읽는 양이나 가중치로는 다시 나오지 않고, 출력을 바꾸는 정도로 고른 가장 작은 묶음입니다. 꼭 있어야 하는 head는 셋이고, 나머지는 다른 head로 바꿔도 길이와 정답률이 거의 같습니다([실험 글](../experiments/2026-11-25-b-where-adaptivity-comes-from.html) 결과 34).

## 6. 가중치를 유지하고 입력에서 두 단서를 빼는 실험

<figure style="margin:1em 0;overflow-x:auto"><svg viewBox="0 0 700 360" role="img" aria-label="입력의 단서 두 개를 하나씩 뺀 표준 SFT의 Wait 비율" style="width:100%;min-width:620px;max-width:700px;height:auto;display:block;font-family:'Noto Sans KR','Malgun Gothic','Apple SD Gothic Neo',system-ui,sans-serif"><rect x="0" y="0" width="700" height="360" fill="#ffffff"/><text x="16.0" y="26.0" font-size="15" text-anchor="start" font-weight="600" fill="#0b0b0b">입력의 단서 두 개를 하나씩 뺀 표준 SFT: Wait가 있는 답</text><text x="305.0" y="58.0" font-size="13" text-anchor="middle" font-weight="600" fill="#0b0b0b">첫 낱말은 모델이 고름</text><text x="555.0" y="58.0" font-size="13" text-anchor="middle" font-weight="600" fill="#0b0b0b">첫 낱말을 To로 미리 넣음</text><text x="176.0" y="129.0" font-size="13" text-anchor="end" font-weight="600" fill="#0b0b0b">시스템 프롬프트 그대로</text><text x="176.0" y="259.0" font-size="13" text-anchor="end" font-weight="600" fill="#0b0b0b">앞 절을 지움</text><rect x="190" y="70" width="230" height="110" fill="#ffffff" stroke="#b3261e" stroke-width="2" stroke-dasharray="6 4"/><text x="204.0" y="94.0" font-size="13" text-anchor="start" font-weight="600" fill="#0b0b0b">표준 입력</text><text x="204.0" y="112.0" font-size="11" text-anchor="start" font-weight="400" fill="#52514e">모든 답이 Okay류로 시작</text><text x="204.0" y="148.0" font-size="28" text-anchor="start" font-weight="600" fill="#b3261e">98%</text><text x="204.0" y="170.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">쉬운 문제도 길게</text><rect x="440" y="70" width="230" height="110" fill="#ffffff" stroke="#b3261e" stroke-width="2" stroke-dasharray="6 4"/><text x="454.0" y="94.0" font-size="13" text-anchor="start" font-weight="600" fill="#0b0b0b">첫 낱말만 To</text><text x="454.0" y="112.0" font-size="11" text-anchor="start" font-weight="400" fill="#52514e"></text><text x="454.0" y="148.0" font-size="28" text-anchor="start" font-weight="600" fill="#b3261e">87%</text><text x="454.0" y="170.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">여전히 길게</text><rect x="190" y="200" width="230" height="110" fill="#ffffff" stroke="#b3261e" stroke-width="2" stroke-dasharray="6 4"/><text x="204.0" y="224.0" font-size="13" text-anchor="start" font-weight="600" fill="#0b0b0b">앞 절만 지움</text><text x="204.0" y="242.0" font-size="11" text-anchor="start" font-weight="400" fill="#52514e"></text><text x="204.0" y="278.0" font-size="28" text-anchor="start" font-weight="600" fill="#b3261e">97%</text><text x="204.0" y="300.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">여전히 길게</text><rect x="440" y="200" width="230" height="110" fill="#ffffff" stroke="#2a78d6" stroke-width="2" stroke-dasharray="6 4"/><text x="454.0" y="224.0" font-size="13" text-anchor="start" font-weight="600" fill="#0b0b0b">둘 다</text><text x="454.0" y="242.0" font-size="11" text-anchor="start" font-weight="400" fill="#52514e">가중치는 고치지 않음</text><text x="454.0" y="278.0" font-size="28" text-anchor="start" font-weight="600" fill="#2a78d6">45%</text><text x="454.0" y="300.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">가중치를 고친 판 40%, A2 34%</text><text x="16.0" y="344.0" font-size="11" text-anchor="start" font-weight="400" fill="#52514e">MATH 문항 500개, 답 1개, 최대 32,000 tokens. 표준 입력과 견줄 값 둘은 같은 문항의 2회 평균입니다. 하나만 빼서는 풀리지 않습니다.</text></svg></figure>

두 곳이 읽는 것은 학습 입력에 늘 함께 있던 단서 둘입니다. 답의 첫 낱말(표준 SFT는 모든 답을 Okay류로 시작합니다)과 시스템 프롬프트의 앞 절 "Please reason step by step,"입니다. 그래서 가중치는 그대로 두고 입력에서 이 둘을 빼 봤습니다. 시스템 프롬프트는 답 형식 문장만 남기고, 답의 첫 낱말은 To를 미리 넣어 줍니다.

| 표준 SFT에 준 입력 | 평균 tokens | Wait가 있는 답 | 정답률 | `\boxed{}` 안에 쓴 답 |
|---|---|---|---|---|
| 표준 입력 그대로 | 4,285 | 98% | 87.3% | 97.6% |
| 앞 절만 지움 | 3,659 | 97% | 87.6% | 98.6% |
| 첫 낱말만 To | 3,861 | 87% | 85.8% | 97.8% |
| **둘 다** | **2,793** | **45%** | **88.2%** | **99.0%** |
| 견줄 값: head 9개만 고친 판, 표준 입력 | 2,523 | 40% | 87.3% | 98.7% |
| 견줄 값: A2, 표준 입력 | 2,687 | 34% | 88.5% | 98.9% |

- MATH 문항 500개입니다. 미리 정한 기준으로 "둘 다" 줄은 head 9개만 고친 판과 구분되지 않습니다(길이 0.96배 [0.90, 1.03], Wait가 있는 답의 차 +5%p [+1, +9]).
- MATH 새 문항 1,500개 × 2회로 다시 재도 통과입니다. 표준 SFT 대비 길이 0.52배 [0.50, 0.54], 정답률 차 +0.5%p [−1.0, +2.0]이고, head 9개만 고친 판과는 길이 1.00배 [0.97, 1.03], 정답률 차 −0.1%p [−1.5, +1.3]입니다.
- 하나만 빼면 풀리지 않습니다. 학습에서 본 것(2절: 두 요소를 함께 빼야 함), 가중치에서 본 것(3절: 두 곳을 함께 고쳐야 함)과 같은 구조입니다.
- GSM8K 전체(1,319문항 × 4회)에서는 813 tokens로 QFFT(831)와 같고, 표준 SFT 대비 길이 0.30배에 정답률 차 −0.8%p [−1.7, +0.1]입니다. 4절과 같은 기준을 대면 통과입니다.
- 답의 첫 낱말이 풀이 길이를 가른다는 관찰은 이미 있습니다(2610.34350, 2507.03704). 다만 그 연구의 모델에서는 첫 낱말을 To로 미리 넣으면 정답률이 원래의 60–68%만 남았습니다. 이 모델에서 다른 점은 첫 낱말만 바꿔서는 풀리지 않고 앞 절을 함께 빼야 한다는 것, 그때 정답률이 지켜진다는 것입니다.
- 가중치를 고친 판의 이점은 입력을 바꾸지 않아도 된다는 것과, `\boxed{}` 없이 끝나는 답이 늘지 않는다는 것입니다(GSM8K에서 1.7%, 입력만 바꾸면 2.8%).

같은 입력 변경을 학습 형식이 다른 모델에도 줬습니다(MATH 문항 500개, Wait가 있는 답의 비율).

| 모델(학습에서 뺀 것) | 표준&nbsp;입력 | 앞&nbsp;절만&nbsp;뺌 | 첫&nbsp;낱말만&nbsp;To | 둘&nbsp;다 | 첫&nbsp;낱말을&nbsp;Okay로 |
|---|---|---|---|---|---|
| 학습 전 모델 | 0% | 0% | | | 0% |
| 표준 SFT(없음) | 98% | 97% | 87% | 45% | 스스로 Okay로 시작 |
| A1(질문) | 94% | 27% | 37% | 24% | 스스로 Okay로 시작 |
| A2(질문, 첫 토큰의 loss) | 34% | 26% | 스스로 To로 시작 | 23% | 96% |
| QFFT(질문, 시스템 프롬프트, 역할 표지, 첫 토큰의 loss) | 37% | 29% | 스스로 To로 시작 | 26% | 81% |

- 긴 풀이 자료로 학습한 모델은 QFFT까지 모두, Okay로 시작하게 하면 길게 풉니다. 학습 전 모델은 그렇지 않습니다. 모델을 가르는 것은 스스로 고르는 첫 낱말입니다(표준 SFT와 A1은 Okay, A2와 QFFT는 To).
- 빈 칸 학습도 같습니다. 스스로는 답의 93%를 To로 시작하지만, 첫 토큰을 Okay로 넣으면 Wait가 있는 답이 33%에서 96%로 늘고 길이가 1.52배 [1.32, 1.75]가 됩니다(실험 글 결과 60). 학습 응답은 LIMO와 S1.1 모두 Okay나 Alright로만 시작합니다.
- A1은 앞 절만 빼도 풀리고, 표준 SFT는 둘을 함께 빼야 풀립니다.
- 앞 절은 A2와 QFFT의 풀이도 0.77배로 줄입니다. 그래서 위 결과는 "단서 둘을 뺀 표준 SFT는 표준 입력의 A2, QFFT와 같다"까지입니다.

## 7. QFFT 논문의 지표(RAK)로 재도 QFFT에 못지않습니다

<figure style="margin:1em 0;overflow-x:auto"><svg viewBox="0 0 700 372" role="img" aria-label="QFFT 논문의 지표 RAK" style="width:100%;min-width:620px;max-width:700px;height:auto;display:block;font-family:'Noto Sans KR','Malgun Gothic','Apple SD Gothic Neo',system-ui,sans-serif"><rect x="0" y="0" width="700" height="372" fill="#ffffff"/><text x="16.0" y="26.0" font-size="15" text-anchor="start" font-weight="600" fill="#0b0b0b">QFFT 논문의 지표(RAK)로 본 적응형 추론</text><text x="16.0" y="50.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">MATH 새 문항 1,500개 × 2회. 클수록 학습 전 모델이 맞히는 문제는 짧게, 못 맞히는 문제는 길게 풉니다</text><rect x="16" y="64" width="12" height="12" rx="2" fill="#52514e"/><text x="34.0" y="74.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">표준 SFT</text><rect x="112" y="64" width="12" height="12" rx="2" fill="#b3261e"/><text x="130.0" y="74.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">다시 학습하지 않은 방법(이 연구)</text><rect x="332" y="64" width="12" height="12" rx="2" fill="#2a78d6"/><text x="350.0" y="74.0" font-size="12" text-anchor="start" font-weight="400" fill="#52514e">다시 학습한 모델</text><line x1="222.0" y1="90.0" x2="222.0" y2="312.0" stroke="#c9c7c2" stroke-width="1" /><text x="222.0" y="328.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">0</text><line x1="302.0" y1="90.0" x2="302.0" y2="312.0" stroke="#c9c7c2" stroke-width="1" /><text x="302.0" y="328.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">10</text><line x1="382.0" y1="90.0" x2="382.0" y2="312.0" stroke="#c9c7c2" stroke-width="1" /><text x="382.0" y="328.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">20</text><line x1="462.0" y1="90.0" x2="462.0" y2="312.0" stroke="#c9c7c2" stroke-width="1" /><text x="462.0" y="328.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">30</text><line x1="542.0" y1="90.0" x2="542.0" y2="312.0" stroke="#c9c7c2" stroke-width="1" /><text x="542.0" y="328.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">40</text><line x1="622.0" y1="90.0" x2="622.0" y2="312.0" stroke="#c9c7c2" stroke-width="1" /><text x="622.0" y="328.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">50</text><text x="212.0" y="112.0" font-size="12" text-anchor="end" font-weight="400" fill="#0b0b0b">표준 SFT</text><rect x="222" y="96" width="38.4" height="24" rx="2" fill="#52514e"><title>표준 SFT: RAK 4.8 [95% 구간 3.8, 5.8]</title></rect><line x1="252.4" y1="108.0" x2="268.4" y2="108.0" stroke="#0b0b0b" stroke-width="1.5" /><line x1="252.4" y1="103.0" x2="252.4" y2="113.0" stroke="#0b0b0b" stroke-width="1.5" /><line x1="268.4" y1="103.0" x2="268.4" y2="113.0" stroke="#0b0b0b" stroke-width="1.5" /><text x="276.4" y="112.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">4.8</text><text x="212.0" y="148.0" font-size="12" text-anchor="end" font-weight="400" fill="#0b0b0b">입력에서 단서 둘을 뺀 표준 SFT</text><rect x="222" y="132" width="280.8" height="24" rx="2" fill="#b3261e"><title>입력에서 단서 둘을 뺀 표준 SFT: RAK 35.1 [95% 구간 31.6, 38.6]</title></rect><line x1="474.8" y1="144.0" x2="530.8" y2="144.0" stroke="#0b0b0b" stroke-width="1.5" /><line x1="474.8" y1="139.0" x2="474.8" y2="149.0" stroke="#0b0b0b" stroke-width="1.5" /><line x1="530.8" y1="139.0" x2="530.8" y2="149.0" stroke="#0b0b0b" stroke-width="1.5" /><text x="538.8" y="148.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">35.1</text><text x="212.0" y="184.0" font-size="12" text-anchor="end" font-weight="400" fill="#0b0b0b">head 9개만 고친 판</text><rect x="222" y="168" width="268.8" height="24" rx="2" fill="#b3261e"><title>head 9개만 고친 판: RAK 33.6 [95% 구간 30.1, 37.1]</title></rect><line x1="462.8" y1="180.0" x2="518.8" y2="180.0" stroke="#0b0b0b" stroke-width="1.5" /><line x1="462.8" y1="175.0" x2="462.8" y2="185.0" stroke="#0b0b0b" stroke-width="1.5" /><line x1="518.8" y1="175.0" x2="518.8" y2="185.0" stroke="#0b0b0b" stroke-width="1.5" /><text x="526.8" y="184.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">33.6</text><text x="212.0" y="220.0" font-size="12" text-anchor="end" font-weight="400" fill="#0b0b0b">A2 없이 고른 head 9개 판</text><rect x="222" y="204" width="285.6" height="24" rx="2" fill="#b3261e"><title>A2 없이 고른 head 9개 판: RAK 35.7 [95% 구간 31.8, 39.7]</title></rect><line x1="476.4" y1="216.0" x2="539.6" y2="216.0" stroke="#0b0b0b" stroke-width="1.5" /><line x1="476.4" y1="211.0" x2="476.4" y2="221.0" stroke="#0b0b0b" stroke-width="1.5" /><line x1="539.6" y1="211.0" x2="539.6" y2="221.0" stroke="#0b0b0b" stroke-width="1.5" /><text x="547.6" y="220.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">35.7</text><text x="212.0" y="256.0" font-size="12" text-anchor="end" font-weight="400" fill="#0b0b0b">QFFT</text><rect x="222" y="240" width="312.8" height="24" rx="2" fill="#2a78d6"><title>QFFT: RAK 39.1 [95% 구간 35.6, 42.6]</title></rect><line x1="506.8" y1="252.0" x2="562.8" y2="252.0" stroke="#0b0b0b" stroke-width="1.5" /><line x1="506.8" y1="247.0" x2="506.8" y2="257.0" stroke="#0b0b0b" stroke-width="1.5" /><line x1="562.8" y1="247.0" x2="562.8" y2="257.0" stroke="#0b0b0b" stroke-width="1.5" /><text x="570.8" y="256.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">39.1</text><text x="212.0" y="292.0" font-size="12" text-anchor="end" font-weight="400" fill="#0b0b0b">A2</text><rect x="222" y="276" width="328.8" height="24" rx="2" fill="#2a78d6"><title>A2: RAK 41.1 [95% 구간 37.3, 44.8]</title></rect><line x1="520.4" y1="288.0" x2="580.4" y2="288.0" stroke="#0b0b0b" stroke-width="1.5" /><line x1="520.4" y1="283.0" x2="520.4" y2="293.0" stroke="#0b0b0b" stroke-width="1.5" /><line x1="580.4" y1="283.0" x2="580.4" y2="293.0" stroke="#0b0b0b" stroke-width="1.5" /><text x="588.4" y="292.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">41.1</text><text x="16.0" y="358.0" font-size="11" text-anchor="start" font-weight="400" fill="#52514e">가는 선은 95% 구간(문항 재표집)입니다. 계산은 QFFT 논문의 공개 코드 그대로입니다.</text></svg></figure>

RAK는 QFFT 논문이 적응형 추론을 재는 지표입니다. 학습 전 모델이 맞히는 문제는 짧게, 못 맞히는 문제는 길게 풀수록 값이 커집니다(0이면 무관, 100이면 완전히 일치). 지금까지는 이 연구가 정한 기준(길이, Wait가 있는 답)으로 봤으므로, 논문의 계산 코드를 그대로 써서 다시 쟀습니다.

- 고칠 곳을 고를 때 쓰지 않은 MATH 문항 1,500개 × 2회입니다. 표준 SFT 4.8, QFFT 39.1, A2 41.1이고, 다시 학습하지 않은 세 방법은 33.6–35.7입니다.
- 미리 정한 기준(QFFT와의 차의 95% 구간 하한이 −10 이상)으로 세 방법 모두 "QFFT에 못지않음"입니다. 같다는 뜻은 아닙니다. head 9개만 고친 판과 입력만 바꾼 방법은 QFFT보다 4.0–5.5 낮고, 그 차의 구간이 0을 포함하지 않습니다.
- GSM8K 전체에서도 못지않습니다(표준 SFT 1.8, QFFT 23.9, head 9개만 고친 판 22.8, 입력만 바꾼 방법 20.0). Minerva에서는 head 9개만 고친 판 17.2, QFFT 19.2로 못지않지만, 표준 SFT(10.5)보다 높다고 하기에는 구간이 넓습니다.
- 실제 길이로 봐도 쉬운 문제에서 더 많이 줄어듭니다. 표준 SFT 대비 길이가 Level 1–2에서 0.46–0.51배, Level 4–5에서 0.53–0.57배입니다(QFFT 0.42배, 0.54배). Level 4–5의 정답률은 72–74%로 표준 SFT(72%)와 같습니다.
- **두 지점을 따로 고쳐 QFFT 논문의 지표(RAK)로 재면(12-10).** 시작 쪽 고침 없이 head 9개만 고친 판은 RAK 4.4로 표준 SFT(3.9)에서 오르지 않고, 시작 쪽만 고친 판은 17.0, 둘 다 고친 CueUnbind는 35.6로 QFFT(33.7)에 못지않습니다(차 +1.9 [−6.2, +10.0], 여유 10). 다른 head 9개나 무작위 방향을 더해서는 오르지 않습니다(16.7, 14.2). 문항 3,000개로는 CueUnbind 35.7, QFFT 36.9입니다. 계산 예와 표는 [실험 글의 결과 38](../experiments/2026-11-25-b-where-adaptivity-comes-from.html)에 있습니다.

## 8. 길이 예산이 있으면 정답률이 오릅니다

<figure style="margin:1em 0;overflow-x:auto"><svg viewBox="0 0 700 380" role="img" aria-label="답 길이의 상한별 정답률" style="width:100%;min-width:620px;max-width:700px;height:auto;display:block;font-family:'Noto Sans KR','Malgun Gothic','Apple SD Gothic Neo',system-ui,sans-serif"><rect x="0" y="0" width="700" height="380" fill="#ffffff"/><text x="16.0" y="26.0" font-size="15" text-anchor="start" font-weight="600" fill="#0b0b0b">답 길이의 상한별 정답률 (상한을 넘긴 답은 틀린 것으로 셈)</text><line x1="16" y1="50" x2="38" y2="50" stroke="#52514e" stroke-width="2" /><circle cx="27" cy="50" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"/><text x="44.0" y="54.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">표준 SFT</text><line x1="135.0" y1="50" x2="157.0" y2="50" stroke="#2a78d6" stroke-width="2" /><circle cx="146.0" cy="50" r="4" fill="#2a78d6" stroke="#ffffff" stroke-width="2"/><text x="163.0" y="54.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">QFFT</text><line x1="229.0" y1="50" x2="251.0" y2="50" stroke="#b3261e" stroke-width="2" /><circle cx="240.0" cy="50" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"/><text x="257.0" y="54.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">고친 표준 SFT(head 9개)</text><line x1="70" y1="322.0" x2="560" y2="322.0" stroke="#c9c7c2" stroke-width="1" /><text x="62.0" y="326.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">30%</text><line x1="70" y1="281.3" x2="560" y2="281.3" stroke="#c9c7c2" stroke-width="1" /><text x="62.0" y="285.3" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">40%</text><line x1="70" y1="240.7" x2="560" y2="240.7" stroke="#c9c7c2" stroke-width="1" /><text x="62.0" y="244.7" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">50%</text><line x1="70" y1="200.0" x2="560" y2="200.0" stroke="#c9c7c2" stroke-width="1" /><text x="62.0" y="204.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">60%</text><line x1="70" y1="159.3" x2="560" y2="159.3" stroke="#c9c7c2" stroke-width="1" /><text x="62.0" y="163.3" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">70%</text><line x1="70" y1="118.7" x2="560" y2="118.7" stroke="#c9c7c2" stroke-width="1" /><text x="62.0" y="122.7" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">80%</text><line x1="70" y1="78.0" x2="560" y2="78.0" stroke="#c9c7c2" stroke-width="1" /><text x="62.0" y="82.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">90%</text><text x="70.0" y="342.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">2,048</text><text x="192.5" y="342.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">4,096</text><text x="315.0" y="342.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">8,192</text><text x="437.5" y="342.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">16,384</text><text x="560.0" y="342.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">32,000</text><text x="315.0" y="364.0" font-size="12" text-anchor="middle" font-weight="400" fill="#52514e">답 하나에 쓸 수 있는 길이의 상한 (tokens)</text><polyline points="70.0,287.6 192.5,207.0 315.0,157.4 437.5,128.7 560.0,117.2" fill="none" stroke="#52514e" stroke-width="2" /><circle cx="70.0" cy="287.6" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"><title>표준 SFT, 상한 2,048: 38.5%</title></circle><circle cx="192.5" cy="207.0" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"><title>표준 SFT, 상한 4,096: 58.3%</title></circle><circle cx="315.0" cy="157.4" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"><title>표준 SFT, 상한 8,192: 70.5%</title></circle><circle cx="437.5" cy="128.7" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"><title>표준 SFT, 상한 16,384: 77.5%</title></circle><circle cx="560.0" cy="117.2" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"><title>표준 SFT, 상한 32,000: 80.4%</title></circle><polyline points="70.0,202.8 192.5,161.9 315.0,136.8 437.5,119.2 560.0,114.3" fill="none" stroke="#2a78d6" stroke-width="2" /><circle cx="70.0" cy="202.8" r="4" fill="#2a78d6" stroke="#ffffff" stroke-width="2"><title>QFFT, 상한 2,048: 59.3%</title></circle><circle cx="192.5" cy="161.9" r="4" fill="#2a78d6" stroke="#ffffff" stroke-width="2"><title>QFFT, 상한 4,096: 69.4%</title></circle><circle cx="315.0" cy="136.8" r="4" fill="#2a78d6" stroke="#ffffff" stroke-width="2"><title>QFFT, 상한 8,192: 75.5%</title></circle><circle cx="437.5" cy="119.2" r="4" fill="#2a78d6" stroke="#ffffff" stroke-width="2"><title>QFFT, 상한 16,384: 79.9%</title></circle><circle cx="560.0" cy="114.3" r="4" fill="#2a78d6" stroke="#ffffff" stroke-width="2"><title>QFFT, 상한 32,000: 81.1%</title></circle><polyline points="70.0,208.3 192.5,165.8 315.0,140.9 437.5,120.8 560.0,114.5" fill="none" stroke="#b3261e" stroke-width="2" /><circle cx="70.0" cy="208.3" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>고친 표준 SFT(head 9개), 상한 2,048: 58.0%</title></circle><circle cx="192.5" cy="165.8" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>고친 표준 SFT(head 9개), 상한 4,096: 68.4%</title></circle><circle cx="315.0" cy="140.9" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>고친 표준 SFT(head 9개), 상한 8,192: 74.5%</title></circle><circle cx="437.5" cy="120.8" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>고친 표준 SFT(head 9개), 상한 16,384: 79.5%</title></circle><circle cx="560.0" cy="114.5" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>고친 표준 SFT(head 9개), 상한 32,000: 81.0%</title></circle><text x="70.0" y="198.3" font-size="11" text-anchor="middle" font-weight="600" fill="#b3261e">58.0</text><text x="70.0" y="305.6" font-size="11" text-anchor="middle" font-weight="600" fill="#52514e">38.5</text><text x="192.5" y="155.8" font-size="11" text-anchor="middle" font-weight="600" fill="#b3261e">68.4</text><text x="192.5" y="225.0" font-size="11" text-anchor="middle" font-weight="600" fill="#52514e">58.3</text><text x="315.0" y="130.9" font-size="11" text-anchor="middle" font-weight="600" fill="#b3261e">74.5</text><text x="315.0" y="175.4" font-size="11" text-anchor="middle" font-weight="600" fill="#52514e">70.5</text><text x="437.5" y="110.8" font-size="11" text-anchor="middle" font-weight="600" fill="#b3261e">79.5</text><text x="437.5" y="146.7" font-size="11" text-anchor="middle" font-weight="600" fill="#52514e">77.5</text><text x="560.0" y="104.5" font-size="11" text-anchor="middle" font-weight="600" fill="#b3261e">81.0</text><text x="560.0" y="135.2" font-size="11" text-anchor="middle" font-weight="600" fill="#52514e">80.4</text><text x="586.0" y="108.5" font-size="11" text-anchor="start" font-weight="400" fill="#0b0b0b">고친 표준 SFT, QFFT</text><text x="586.0" y="129.2" font-size="11" text-anchor="start" font-weight="400" fill="#0b0b0b">표준 SFT</text></svg><figcaption style="font-size:0.85em;color:#52514e">깨끗한 MATH 문항 1,500개 × 2회. 상한 8,192 tokens에서 표준 SFT 70.5%, 고친 표준 SFT 74.5%, QFFT 75.5%입니다.</figcaption></figure>

답 하나에 쓸 수 있는 길이에 상한을 두고, 상한을 넘긴 답은 틀린 것으로 세었습니다. 상한이 8,192 tokens면 표준 SFT 70.5%, head 9개만 고친 판 74.5%입니다(+4.1%p [+2.6, +5.6]). 오르는 것은 어려운 문제(Level 3–5에서 +3.4–+6.6%p)이고 쉬운 문제는 같습니다. 표준 SFT는 어려운 문제에서 풀이가 길어져 상한 안에 끝내지 못하는 답이 많기 때문입니다. 상한이 32,000 tokens면 차이가 없습니다. 결과를 본 뒤의 분석입니다(탐색). 12-06에 다른 문항 1,500개(네 번씩)에서 기준을 먼저 정하고 다시 셌습니다. 상한 8,192 tokens에서 표준 SFT 72.5%, 가중치만 고친 세 판은 +4.9–5.1%p(구간 하한 +3.7%p 이상)로 모두 표준 SFT보다 높았습니다.

## 9. 같은 계산량이면 정답률이 오릅니다(탐색)

<figure style="margin:1em 0;overflow-x:auto"><svg viewBox="0 0 700 380" role="img" aria-label="같은 계산량에서 다수결한 정답률" style="width:100%;min-width:620px;max-width:700px;height:auto;display:block;font-family:'Noto Sans KR','Malgun Gothic','Apple SD Gothic Neo',system-ui,sans-serif"><rect x="0" y="0" width="700" height="380" fill="#ffffff"/><text x="16.0" y="26.0" font-size="15" text-anchor="start" font-weight="600" fill="#0b0b0b">같은 계산량이면 여러 번 풀어 다수결할 수 있습니다(탐색 분석)</text><line x1="16.0" y1="50.0" x2="38.0" y2="50.0" stroke="#52514e" stroke-width="2" /><circle cx="27" cy="50" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"/><text x="44.0" y="54.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">표준 SFT</text><line x1="128.0" y1="50.0" x2="150.0" y2="50.0" stroke="#b3261e" stroke-width="2" /><circle cx="139" cy="50" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"/><text x="156.0" y="54.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">고친 표준 SFT</text><text x="64.0" y="78.0" font-size="13" text-anchor="start" font-weight="600" fill="#0b0b0b">MATH500</text><line x1="64.0" y1="312.0" x2="324.0" y2="312.0" stroke="#c9c7c2" stroke-width="1" /><text x="58.0" y="316.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">78%</text><line x1="64.0" y1="268.0" x2="324.0" y2="268.0" stroke="#c9c7c2" stroke-width="1" /><text x="58.0" y="272.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">80%</text><line x1="64.0" y1="224.0" x2="324.0" y2="224.0" stroke="#c9c7c2" stroke-width="1" /><text x="58.0" y="228.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">82%</text><line x1="64.0" y1="180.0" x2="324.0" y2="180.0" stroke="#c9c7c2" stroke-width="1" /><text x="58.0" y="184.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">84%</text><line x1="64.0" y1="136.0" x2="324.0" y2="136.0" stroke="#c9c7c2" stroke-width="1" /><text x="58.0" y="140.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">86%</text><line x1="64.0" y1="92.0" x2="324.0" y2="92.0" stroke="#c9c7c2" stroke-width="1" /><text x="58.0" y="96.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">88%</text><text x="64.0" y="328.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">0k</text><text x="138.3" y="328.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">10k</text><text x="212.6" y="328.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">20k</text><text x="286.9" y="328.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">30k</text><text x="194.0" y="346.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">문항 하나에 쓴 tokens(여러 번 푼 합)</text><polyline points="112.8,274.4 210.5,194.5 308.2,130.2" fill="none" stroke="#52514e" stroke-width="2"/><circle cx="112.8" cy="274.4" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"><title>1번 풀어 다수결: 79.7%, 6.6k tokens</title></circle><circle cx="210.5" cy="194.5" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"><title>3번 풀어 다수결: 83.3%, 19.7k tokens</title></circle><circle cx="308.2" cy="130.2" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"><title>5번 풀어 다수결: 86.3%, 32.9k tokens</title></circle><polyline points="91.9,268.6 119.8,269.8 147.8,199.5 175.7,167.5 203.6,148.1 259.5,121.0" fill="none" stroke="#b3261e" stroke-width="2"/><circle cx="91.9" cy="268.6" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>1번 풀어 다수결: 80.0%, 3.8k tokens</title></circle><circle cx="119.8" cy="269.8" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>2번 풀어 다수결: 79.9%, 7.5k tokens</title></circle><circle cx="147.8" cy="199.5" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>3번 풀어 다수결: 83.1%, 11.3k tokens</title></circle><circle cx="175.7" cy="167.5" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>4번 풀어 다수결: 84.6%, 15.0k tokens</title></circle><circle cx="203.6" cy="148.1" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>5번 풀어 다수결: 85.4%, 18.8k tokens</title></circle><circle cx="259.5" cy="121.0" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>7번 풀어 다수결: 86.7%, 26.3k tokens</title></circle><text x="64.0" y="368.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">표준 SFT 3번과 같은 예산: +2.1%p [+0.8, +3.4]</text><text x="404.0" y="78.0" font-size="13" text-anchor="start" font-weight="600" fill="#0b0b0b">Minerva</text><line x1="404.0" y1="312.0" x2="664.0" y2="312.0" stroke="#c9c7c2" stroke-width="1" /><text x="398.0" y="316.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">35%</text><line x1="404.0" y1="268.0" x2="664.0" y2="268.0" stroke="#c9c7c2" stroke-width="1" /><text x="398.0" y="272.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">37%</text><line x1="404.0" y1="224.0" x2="664.0" y2="224.0" stroke="#c9c7c2" stroke-width="1" /><text x="398.0" y="228.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">39%</text><line x1="404.0" y1="180.0" x2="664.0" y2="180.0" stroke="#c9c7c2" stroke-width="1" /><text x="398.0" y="184.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">41%</text><line x1="404.0" y1="136.0" x2="664.0" y2="136.0" stroke="#c9c7c2" stroke-width="1" /><text x="398.0" y="140.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">43%</text><line x1="404.0" y1="92.0" x2="664.0" y2="92.0" stroke="#c9c7c2" stroke-width="1" /><text x="398.0" y="96.0" font-size="11" text-anchor="end" font-weight="400" fill="#52514e">45%</text><text x="404.0" y="328.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">0k</text><text x="461.8" y="328.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">10k</text><text x="519.6" y="328.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">20k</text><text x="577.3" y="328.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">30k</text><text x="635.1" y="328.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">40k</text><text x="534.0" y="346.0" font-size="11" text-anchor="middle" font-weight="400" fill="#52514e">문항 하나에 쓴 tokens(여러 번 푼 합)</text><polyline points="450.9,271.8 544.8,225.5 638.7,172.8" fill="none" stroke="#52514e" stroke-width="2"/><circle cx="450.9" cy="271.8" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"><title>1번 풀어 다수결: 36.8%, 8.1k tokens</title></circle><circle cx="544.8" cy="225.5" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"><title>3번 풀어 다수결: 38.9%, 24.4k tokens</title></circle><circle cx="638.7" cy="172.8" r="4" fill="#52514e" stroke="#ffffff" stroke-width="2"><title>5번 풀어 다수결: 41.3%, 40.6k tokens</title></circle><polyline points="423.8,236.0 443.6,239.1 463.4,192.7 483.2,158.5 503.0,141.6 542.6,121.0" fill="none" stroke="#b3261e" stroke-width="2"/><circle cx="423.8" cy="236.0" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>1번 풀어 다수결: 38.5%, 3.4k tokens</title></circle><circle cx="443.6" cy="239.1" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>2번 풀어 다수결: 38.3%, 6.9k tokens</title></circle><circle cx="463.4" cy="192.7" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>3번 풀어 다수결: 40.4%, 10.3k tokens</title></circle><circle cx="483.2" cy="158.5" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>4번 풀어 다수결: 42.0%, 13.7k tokens</title></circle><circle cx="503.0" cy="141.6" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>5번 풀어 다수결: 42.7%, 17.1k tokens</title></circle><circle cx="542.6" cy="121.0" r="4" fill="#b3261e" stroke="#ffffff" stroke-width="2"><title>7번 풀어 다수결: 43.7%, 24.0k tokens</title></circle><text x="404.0" y="368.0" font-size="12" text-anchor="start" font-weight="400" fill="#0b0b0b">표준 SFT 3번과 같은 예산: +4.8%p [+1.9, +7.5]</text></svg></figure>

한 번 풀 때 정답률은 같고 길이는 짧으므로, 같은 토큰 예산으로 여러 번 풀어 다수결할 수 있습니다. 표준 SFT를 3번 풀어 다수결하는 예산으로 고친 모델을 5–7번 풀면 MATH500 +2.1%p, Minerva +4.8%p입니다. 결과를 본 뒤의 분석이라 미리 정한 판정으로 다시 확인할 예정입니다.

## 10. 다른 방법과 견주면

| 방법 | 길이 | 난도에 따른 배분 |
|---|---|---|
| 학습 전 모델과 병합, MLP를 학습 전 값으로 되돌림 | 짧아짐 | 어려운 문제까지 짧아져 사라짐 |
| 가중치 고치기 선행 방법(Steer2Edit 방식, 같은 모델, 설정 열하나) | 0.87–0.96배(정상 동작하는 범위) | 여전히 거의 모든 답이 긴 풀이 |
| 학습할 때 head 20개를 막고 SFT | 1.00배 | 잠금이 다른 head로 옮겨 감 |
| 프롬프트 자리의 key와 value를 학습 전 모델 것으로 바꿔 넣기(2606.06667, 2610.41480) | 추론 때 학습 전 모델을 함께 돌려야 함 | 다루지 않음. 전체 파인튜닝에서는 행동이 남는다고 보고됨 |
| 풀이 도중 단락이 끝나는 자리마다 방향 하나를 더해 재확인을 줄임(SEAL 2504.07986, 원문 코드로 같은 모델에) | 0.74–0.78배 | 여전히 거의 모든 답이 긴 풀이(Wait가 있는 답 86–92%, RAK 11–16) |
| ThinkEdit(2503.22048)를 반대로 뒤집어 같은 모델에 걸기(head 31개) | 0.54배 | 정답률은 지킴. head 9개 판보다 Wait가 있는 답이 11%p 많음(판정 불가). 같은 500문항의 RAK는 31.5로 head 9개 판(31.8)과 구분되지 않음 |
| 학습 없이 가중치 0.3% 미만을 고쳐 쉬운 문제에서 일찍 멈추게 함(StratEdit 2612.04220, 생각 모드가 있는 모델이 대상) | 이 모델에 옮기지 않음(그 논문의 값: 생각 길이 −57%) | 그 논문은 난도별 길이 비로 평가함 |
| **이 연구: 가중치 0.06%(head 9개 판)** | **0.32–0.74배** | **QFFT에 못지않은 배분(RAK 33.6, QFFT 39.1)** |
| **이 연구: 입력에서 단서 둘을 빼기(가중치 그대로)** | **GSM8K 0.30배, MATH 0.52배** | **head 9개 판과 같은 수준(RAK 35.1)** |

## 11. 긴 풀이를 쓰는 능력과 긴 풀이로 가는 경향을 갈라 보면

QFFT와 A2가 짧게 푸는 까닭은 둘 중 하나일 수 있습니다. 긴 풀이로 가는 경향이 전체로 약해졌을 수도 있고, 긴 풀이를 쓰는 능력은 그대로인데 단서에 묶인 것만 풀렸을 수도 있습니다. 저장해 둔 답으로 갈라 봤습니다(MATH 문항 500개, 답 1개. Wait가 있는 답의 비율이 높은 순).

| 방법 | tokens | Wait가 있는 답 | 정답률 | RAK |
|---|---|---|---|---|
| 표준 SFT | 4,510 | 98% | 86.8% | 3.9 |
| SEAL(계수 0.5) | 3,358 | 92% | 86.4% | 10.8 |
| SEAL(계수 1, 논문 값) | 3,220 | 86% | 84.4% | 16.3 |
| 뒤집은 ThinkEdit | 2,866 | 51% | 86.8% | 31.5 |
| 입력에서 단서 둘을 뺀 표준 SFT | 2,793 | 45% | 88.2% | 31.4 |
| head 9개 판 | 2,690 | 41% | 86.6% | 31.8 |
| QFFT | 2,767 | 38% | 88.8% | 33.0 |
| A2 | 2,750 | 34% | 87.8% | 40.0 |
| head 20개 판 | 2,273 | 27% | 87.8% | 43.4 |

- **능력은 남아 있습니다.** A2의 답을 Okay로 시작하게 하면 96%가 긴 풀이가 되고, 정답률(90.0%)이 스스로 길게 푸는 표준 SFT(86.8%)에 못지않습니다(차 +3.2%p [+0.4, +6.0]. 답 1개씩이라 "더 높다"로 읽지 않습니다).
- **스스로 짧게 고른 것이 손해도 아닙니다.** QFFT가 스스로 고른 답은 길게 풀게 한 답의 0.60배 길이이고 정답률 차는 +0.1%p [−2.0, +2.6]입니다(A2는 0.52배, −1.5%p [−3.7, +0.8]로 판정 불가).
- **배분은 긴 풀이의 비율을 낮춘 만큼 따라 나옵니다.** 위 표에서 RAK는 방법의 종류와 무관하게 Wait가 있는 답의 비율이 낮을수록 높습니다. 풀이 도중 방향을 더하는 SEAL, 행동의 방향을 지우는 뒤집은 ThinkEdit, 단서를 읽는 곳을 고친 이 연구의 판, 다시 학습한 QFFT와 A2가 한 줄에 놓입니다.
- **그래서 지금 지표로는 두 설명을 가르지 못합니다.** "단서에 묶인 것을 풀어야 난도에 맞춰 푼다"고 쓰지 않습니다. 실마리는 하나 있습니다. 단서별로 세기를 재면 A2는 시스템 프롬프트의 앞 절의 영향만 약하고 첫 낱말 Okay의 영향은 표준 SFT만큼 남아 있어, 전체로 약해진 모양이 아닙니다(로그 오즈로 앞 절의 영향은 표준 SFT보다 1.73 [1.42, 2.07] 작고, 첫 낱말 Okay의 영향은 차 +0.29 [−0.39, +0.85]로 구분되지 않습니다. 결과를 본 뒤의 계산입니다). 가르는 실험을 계획했습니다.
- **단서에 묶인 세기로는 갈립니다(12-09).** 같은 길이로 경향만 약하게 만든 표준 SFT는 시스템 프롬프트 앞 절에 묶인 세기가 표준 SFT 그대로(2.09, 표준 SFT 2.10)이고, head 9개 판은 0.58로 끊깁니다(A2, QFFT 0.37). Okay로 시작시키면 head 9개 판도 83%가 다시 길게 풀어 능력은 남습니다. 미리 정한 판정은 "갈림"입니다([실험 글](../experiments/2026-11-25-b-where-adaptivity-comes-from.html) 결과 35).
- **앞 절을 다른 말로 바꾸거나 빼도 같은 만큼 짧아집니다(12-09).** CueUnbind는 만들 때 쓰지 않은 앞 절(다른 영어, 한국어, user 메시지)에서도 0.55–0.62배로 줄이고, 앞 절이 없어도 0.54배입니다. 길이로 보면 앞 절에 묶인 몫만 떼는 방법이 아니며, 여기에는 시작 쪽 고침이 들어 있습니다(실험 글의 결과 36).
- **같은 head에서 지우는 양을 늘릴수록 묶임이 약해지고 짧아집니다(12-10).** 지우는 양 α를 −1, 0, 0.5, 1, 2로 바꾸면 묶인 세기가 1.25, 1.48, 1.12, 0.58, 0.14, 길이가 표준 SFT의 0.76–0.41배로 함께 줄고, 정답률 차는 모두 구간이 0을 포함합니다. 시작 쪽 고침 없이 head만 고치면 끊기지도 짧아지지도 않습니다(1.27, 1.01배). 무작위 방향과의 대조는 판정 불가입니다(실험 글의 결과 37).
- SEAL의 두 줄은 생성 중에 값을 고치는 방식이라 같은 모델도 5%쯤 짧게 나옵니다. 뒤집은 ThinkEdit 판에는 이 연구의 시작 쪽 고치기가 함께 들어 있습니다.

## 12. 가중치 교환으로 비교한 두 학습의 차이

표준 SFT와 A2의 28개 층에서 MLP 가중치만, 또는 attention 가중치만 맞바꾼 모델을 만들어 풀게 했습니다(다시 학습하지 않음, MATH 문항 500개를 한 번씩).

| 모델 | 정답률 | 생성 tokens | 쉬운 문제(Level 1–2) | 어려운 문제(Level 4–5) |
|---|---|---|---|---|
| 표준 SFT | 86.8% | 4,510 | 2,795 | 6,037 |
| A2 | 88.2% | 2,461 | 1,349 | 3,584 |
| 표준 SFT + A2의 MLP | 90.2% | 2,820 | 1,520 | 3,973 |
| 표준 SFT + A2의 attention | 87.4% | 4,284 | 2,221 | 5,679 |
| A2 + 표준 SFT의 MLP | 86.6% | 4,702 | 3,009 | 6,096 |
| A2 + 표준 SFT의 attention | 88.4% | 2,945 | 1,720 | 4,046 |

정답률을 지키며 길이가 줄어드는 변화는 주로 MLP를 따라갑니다. 표준 SFT에 A2의 MLP만 넣으면 정답률은 못지않고 길이는 0.63배로 줄며, A2에서 MLP만 되돌리면 표준 SFT 길이로 돌아갑니다. attention만 바꿔 끼운 모델은 500문항에서 쉬운 문제 길이가 0.79배였지만, 1,500문항 × 2회로 다시 재면 0.98배(전체 1.00배)로 거의 그대로였습니다(미리 정한 판정은 판정 불가). 고친 방법의 시작 쪽(21번 layer의 MLP)은 이 결과와 맞습니다. 판정 규칙, 구간과 자세한 값은 [결과 글의 결과 28](../experiments/2026-11-25-b-where-adaptivity-comes-from.html)에 있습니다. MLP 안에서는 0–17층이 시스템 프롬프트 읽기와 21번 layer의 시작 상태를 바꾸고, 첫 낱말과 길이는 앞뒤 두 절반이 함께 있어야 바뀝니다. 한 절반만으로는 첫 낱말 logit 차가 0을 넘지 못합니다(기전 수준, [결과 30](../experiments/2026-11-25-b-where-adaptivity-comes-from.html)). 같은 방향으로 두 배를 넣으면 한 절반만으로도 첫 낱말이 To로 바뀌고, 같은 크기에 부호만 무작위로 바꾼 변화로는 움직이지 않습니다([결과 31](../experiments/2026-11-25-b-where-adaptivity-comes-from.html)). 이 MLP 변화를 다른 seed로 학습한 표준 SFT에 더해도 첫 낱말이 그 seed의 자기 변화만큼 바뀝니다([결과 32](../experiments/2026-11-25-b-where-adaptivity-comes-from.html)). 실제로 풀게 하면, 다른 seed에 더한 모델은 짧아지고(0.66배) 정답률을 지켰습니다(미리 정한 판정 통과). 한 절반에 두 배를 넣은 모델은 두 절반 모두 첫 낱말이 To로 바뀌었지만, 모든 층만큼 짧아진 것은 0–17층뿐이었습니다(0.59배 대 0.85배, 탐색). 고친 방법의 시작 쪽을 −1배에서 2배까지 바꿔 넣으면 넣은 세기를 따라 실제 풀이의 길이가 바뀌고 정답률은 떨어지지 않지만, 미리 정한 판정은 문항 수가 모자라 판정 불가입니다(탐색, [결과 33](../experiments/2026-11-25-b-where-adaptivity-comes-from.html)).

## 13. 한계와 다음

- 모델 계열 하나(Qwen2.5-7B-Instruct)이고, 수학 밖의 문제는 GPQA Diamond 하나만 쟀습니다(12-13, 12-14: 빈 칸 학습은 표준 SFT의 0.54배(LIMO), 0.53배(S1.1) 길이, 정답률은 둘 다 판정 불가). 표준 SFT, A1, A2는 다른 seed로 한 번 더 학습해 표준 입력의 결과가 다시 나왔습니다(12-07). 가중치 고치기는 다른 seed의 표준 SFT에 처음부터 다시 적용해 통했습니다(12-07). 빈 칸 학습도 다른 seed로 다시 나왔습니다(12-11). 다른 학습 자료(S1.1)에서는 짧아지고 쉬운 문제를 더 줄이는 것은 다시 나왔지만, 표준 SFT 대비 정답률은 GSM8K에서만 통과했습니다. MATH500은 16회에서 판정 불가(−1.1%p [−2.3, +0.2])이고, 경시 문제와 Minerva는 2%p쯤 낮은 쪽이며 같은 칸의 S1.1 QFFT도 그렇습니다(12-14). QFFT는 학습 한 번의 결과입니다.
- 고치기에는 잠금을 푸는 몫 말고도 짧게 미는 몫이 섞여 있을 수 있습니다. head 9개 판의 고치기를 A2에 걸면 A2도 0.79배로 짧아집니다. A2의 입력에서 앞 절만 지운 것과 길이가 같아(길이 비 1.02배 [0.96, 1.08], 500문항), A2에 남아 있던 앞 절의 영향을 지운 것으로 봅니다.
- 모두 QFFT 논문이 다룬 설정(Qwen2.5-7B-Instruct를 적은 자료로 SFT한 모델)에서 잰 값입니다. 훨씬 많은 자료로 학습한 공개 모델(Bespoke-Stratos-7B, OpenThinker-7B)은 11월 실험에서 입력의 단서를 빼면 짧아지지만 정답률을 잃었습니다(그때는 문제 글만 넣는 방식이었고, 이번 방식으로는 아직 재지 않았습니다).
- 잠금이 모델 안 어디서 만들어지는지는 아직 모릅니다(긴 시작 값은 12–21번 layer에 걸쳐 쌓입니다) A2와 견주면 앞 절 읽기와 시작 상태의 차이는 0–17층 MLP에서 생깁니다(결과 30).
- 가중치를 고쳐 풀이 길이를 바꾸는 방법 자체는 이미 있고(ThinkEdit, Steer2Edit), 뒤집은 ThinkEdit는 이 모델에서도 길이를 비슷하게 줄였습니다(10절). 학습 없이 가중치 일부만 고쳐 쉬운 문제에서 일찍 멈추게 하고 난도별 길이로 평가한 방법도 나왔습니다(StratEdit, 2612.04220). 가중치를 고치는 방식끼리의 우열은 말하지 않습니다. 이 연구에서 다른 것은 학습 형식이 만든 잠금을 찾아 그 자리만 고친다는 점과, 난도에 따른 배분을 QFFT와 문항 단위로 견준다는 점입니다. 고정된 프롬프트 자리에 파인튜닝 행동이 실린다는 원리도 이미 보고됐습니다(2606.06667, 2610.41480).
- 프롬프트에 따라 첫 낱말 단서의 효과가 달라진다는 관찰과, MLP 가중치를 고쳐 그 단서를 넣는 방법도 이미 있습니다(2610.06851의 부록. 추론을 켜는 방향). head마다 여닫는 값을 학습해 head를 고르는 틀도 이미 있습니다(Causal Head Gating, 2505.13737). 이 연구가 더한 것은 긴 풀이로 SFT한 모델에서 단서 둘을 함께 빼야 풀린다는 것, 그때 정답률을 지키면서 QFFT에 못지않은 배분이 나온다는 것입니다.
- 12-05–12-06에 끝난 확인: 입력만 바꾸는 방법은 MATH 둘째 묶음과 Minerva에서도 통과했고, 경시 문제 100문항은 판정 불가입니다. 다른 자료(S1.1)로 학습한 모델은 단서를 하나씩 빼면 절반쯤 풀리고 둘 다 빼면 18%가 됩니다. 첫 토큰의 loss만 뺀 SFT는 표준 입력에서 93%로 그대로 길고, 앞 절만 빼면 풀립니다. 유사 연구가 쓰는 공개 모델(DeepSeek-R1-Distill-Qwen-7B)은 입력의 단서를 빼면 짧아지지만 정답률을 지키지 못했습니다(91.9% → 73.1%). 재확인을 줄이는 다른 방법 가운데 CREST와 Halt Vector는 이 모델에 옮기지 않았습니다.
- 다음: S1.1 빈 칸 학습이 QFFT보다 긴 까닭을 학습으로 확인하기(학습 자료의 뒤쪽 부분을 빼고 다시 학습, 계획). 다른 seed로 학습한 A1, A2는 메인 표까지 쟀고 3,000문항 × 4회 판정은 하지 않았습니다. 경향이 약해진 것인지 단서에 묶인 것만 풀린 것인지 가르는 실험은 12-09에 끝났습니다(결과 35). 크기가 다른 기반 모델(Qwen2.5-3B-Instruct)에서 같은 절차는 12-09에 학습 전에 그만두었습니다. 다른 기반 모델은 7B에서 남은 확인을 마친 뒤에 다시 정합니다.

<h2 id="terms">용어 풀이</h2>

| 용어 | 뜻 |
|---|---|
| SFT | 정답 풀이를 그대로 따라 쓰도록 학습하는 파인튜닝. 표준 SFT는 시스템 프롬프트, 질문, 긴 풀이를 모두 넣고 학습한 모델 |
| QFFT | Question-Free Fine-Tuning. 질문과 시스템 프롬프트 없이 풀이만으로 학습하는 방법 |
| A1, QF-free(A2) | A1은 학습 중 질문만 제거한다. QF-free는 질문과 첫 응답 토큰의 손실을 함께 제외한다. |
| SF-free(QNFM) | 질문을 유지하고 시스템 프롬프트와 첫 응답 토큰의 손실을 함께 제외한다. 이전 기록의 ‘빈 칸 학습’이다. |
| loss | 학습 때 줄이는 오차. 첫 토큰의 loss는 답의 첫 토큰을 맞히는 데 걸린 오차 |
| Wait | 풀이 도중 다시 확인하기에 들어갔다는 표지. 답에 낱말 wait가 있는지로 셈 |
| 적응형 추론 | 문제의 난도에 맞춰 풀이 길이를 다르게 하는 것 |
| RAK | QFFT 논문의 적응형 추론 지표. 학습 전 모델이 맞히는 문제를 짧게, 못 맞히는 문제를 길게 풀수록 큼(0이면 무관, 100이면 완전히 일치) |
| 단서 | 학습 입력에 늘 함께 있어서 모델이 긴 풀이와 묶어 배운 것. 이 연구에서는 답의 첫 낱말(첫 토큰)과 시스템 프롬프트의 앞 절 "Please reason step by step," |
| layer, head, 뉴런 | 모델을 이루는 층(이 모델은 28개), 층마다 정보를 옮기는 attention 단위(층마다 28개), 층마다 있는 MLP의 계산 단위(층마다 18,944개) |
| 능력과 경향 | 능력은 길게 풀게 했을 때 긴 풀이를 제대로 쓰는지, 경향은 스스로 긴 풀이로 들어가는 비율 |
| SEAL | 풀이 도중 단락이 끝나는 자리마다 방향 하나를 더해 재확인을 줄이는 선행 방법(2504.07986) |
| 판정 불가 | 미리 정한 기준으로 좋다, 나쁘다를 가를 만큼 구간이 좁지 않은 경우 |

## 더 보기

- [긴 풀이 진입은 어디에 묶이는가](../experiments/2026-11-25-b-where-adaptivity-comes-from.html): 결과마다 실험 설계, 표, 그림
- [연구 질문으로 다시 쓴 QFFT 연구](../experiments/2026-11-25-a-research-questions.html): 9–11월에 던진 질문과 답
- 자세한 수치와 과정은 연구 기록(개발일지, 연구일지)에 남겨 두었습니다.
