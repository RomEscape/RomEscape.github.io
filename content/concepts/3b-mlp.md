---
title: 3-2. MLP, 자기 위치의 벡터로 계산해 더하는 부품
order: 3.5
summary: 층마다 attention 다음에 MLP가 하나씩 있습니다. MLP는 다른 위치를 읽지 않고, 자기 위치의 벡터가 뉴런 18,944개의 패턴과 얼마나 맞는지 재서 그만큼 값을 더합니다. CueUnbind의 시작 쪽은 21층 MLP의 뉴런 64개를 고쳤습니다.
---

이 쪽의 값도 1, 2쪽과 같은 입력(문항 68, 94개 위치)을 SFT에 넣어 잰 실제 값입니다.

## attention과 MLP는 하는 일이 다릅니다

| | attention(3-1쪽) | MLP(이 쪽) |
|---|---|---|
| <span style="white-space:nowrap">읽는 곳</span> | 자기 위치와 앞 위치들 | 자기 위치만 |
| <span style="white-space:nowrap">하는 일</span> | 다른 위치의 정보를 **옮겨 온다** | 이미 이 위치에 모인 정보로 **새 값을 계산해 더한다** |
| 예 | 16층 head 15가 7번("␣step")의 값을 93번으로 옮김 | 21층 MLP가 93번 위치의 hidden state를 보고 첫 토큰 쪽 값을 더함 |

- 둘 다 residual stream(그 위치의 hidden state)을 읽고, 계산한 출력을 같은 hidden state에 더합니다(2쪽 5절). 한 층 안에서는 attention이 먼저, MLP가 다음입니다.
- 위치 사이에서 정보가 오가는 길은 attention뿐입니다. MLP는 위치마다 같은 가중치로 따로 계산합니다.

## MLP 하나의 계산

<a href="../uploads/concepts/k7-mlp.svg"><img src="../uploads/concepts/k7-mlp.svg" alt="21층 MLP가 93번 위치에서 하는 계산. x가 gate_proj와 up_proj를 지나 뉴런 18,944개의 활성이 되고, down_proj가 활성만큼 열을 더해 3,584차원을 만든다. 아래 막대는 뉴런마다 더하는 기여의 norm을 큰 순서로 60개, 빨강은 CueUnbind가 고친 뉴런"></a>

```
aₙ = SiLU(gateₙ) × upₙ             gateₙ, upₙ: x에 gate_proj, up_proj의 n번째 행을 곱한 값
MLP 출력 = Σₙ aₙ × (down_proj의 n번째 열)
```

| 단계 | 하는 일 | shape |
|---|---|---|
| ① RMSNorm | 벡터를 자기 RMS로 나눠 norm을 맞추고 원소마다 학습된 값을 곱함 | <span style="white-space:nowrap">3,584차원</span> |
| ② gate_proj, up_proj | 같은 x에 행렬 둘(각 18,944 × 3,584)을 곱함 | <span style="white-space:nowrap">18,944개씩</span> |
| ③ 활성 | 뉴런마다 aₙ = SiLU(gateₙ) × upₙ. SiLU(z) = z ÷ (1 + e의 −z제곱)은 z가 크면 거의 z, 음수로 크면 거의 0 | 18,944개 |
| ④ down_proj | 뉴런마다 aₙ × (down_proj의 n번째 열)을 모두 더함 | <span style="white-space:nowrap">3,584차원</span> |

- **뉴런 하나가 하는 일은 둘입니다.** gate_proj, up_proj의 n번째 행으로 "이 벡터에 내 패턴이 있나"를 숫자 하나(aₙ)로 재고, 잰 만큼 down_proj의 n번째 열을 벡터에 더합니다. 6쪽의 W_down이 이 down_proj입니다.
- 선행 연구는 이 구조를 "패턴(key)을 보고 저장된 값(value)을 꺼내 더하는 기억"으로 설명합니다(Geva 외 2021, "Transformer Feed-Forward Layers Are Key-Value Memories"). 다만 뉴런 하나가 뜻 하나에 딱 맞는 일은 드물고, 여러 뉴런이 함께 한 방향을 만드는 경우가 많습니다.
- 이 위치에서 |aₙ|이 1을 넘는 뉴런은 18,944개 가운데 380개이고, 중앙값은 0.13입니다. 기여가 가장 큰 뉴런 64개만 더하면 MLP 출력 전체와 방향이 cos 0.76, 1,024개면 0.90입니다. 뉴런 하나가 출력을 다 내지 않습니다.

## 왜 뉴런이 18,944개인가

모델을 만든 쪽(Qwen)이 정한 설계 값이고, 학습으로 정해지는 값이 아닙니다. 모델 설정 파일에 `"intermediate_size": 18944`로 적혀 있습니다. 정확히 이 수를 고른 까닭은 밝혀져 있지 않고, 차원을 정하는 관례로 보면 이렇습니다.

| 관례 | 이 모델에 맞추면 |
|---|---|
| MLP는 벡터의 숫자 개수(3,584)보다 몇 배 넓게 펼쳤다가 다시 줄인다 | 18,944 ÷ 3,584 ≈ 5.3배 |
| 원래 Transformer는 4배를 썼다 | 3,584 × 4 = 14,336 |
| 이 모델처럼 행렬이 셋인 MLP(SwiGLU)는 가중치 수를 맞추려고 보통 8/3배쯤 쓴다 | 약 9,557 |
| GPU 계산이 빠르도록 2의 거듭제곱의 배수로 맞춘다 | 18,944 = 128 × 148 |

Qwen은 관례보다 넓게(5.3배) 잡았습니다. 넓을수록 가중치가 많아 담을 수 있는 것이 늘고, 계산도 늘어납니다.

## 층마다 하나씩, 28개

<a href="../uploads/concepts/k8-mlp-layers.svg"><img src="../uploads/concepts/k8-mlp-layers.svg" alt="93번 위치에서 0–27층마다 attention 출력과 MLP 출력의 norm 막대. MLP가 거의 모든 층에서 더 크고 뒤층일수록 커진다. 21층은 attention 26.9, MLP 67.5"></a>

- 0층부터 27층까지 층마다 MLP가 하나씩, 모두 28개 있습니다. 모양은 모두 같고 가중치만 다릅니다.
- 층마다 무엇을 맡을지는 학습이 정합니다. 선행 연구에서 알려진 경향은 앞쪽 층이 토큰 자체나 가까운 문맥 같은 단순한 특징을, 뒤쪽 층일수록 추상적인 특징을 다루고, 마지막 층들은 다음 토큰의 logit에 가까운 값을 만든다는 것입니다.
- 이 연구에서 본 것도 이 경향과 맞습니다. logit lens로 보면 SFT와 A1의 첫 토큰 선호가 20–23층에서 갈립니다(2쪽 13절). 응답 시작 위치의 상태로 문항별 길이를 맞히는 probe 성능은 14층에서 오르고 18–21층에서 가장 높았습니다. 그래서 CueUnbind는 21층 MLP에서 응답 시작 상태를 고칩니다(6쪽).

## 가중치 수로 보면

| 부품 | 한 층 | 모델 전체 |
|---|---|---|
| attention(query, key, value, o_proj) | 29,364,736 | 822,212,608(약 8.2억) |
| MLP(gate_proj, up_proj, down_proj) | 203,685,888 | 5,703,204,864(약 57억) |
| RMSNorm 둘 | 7,168 | 200,704 |
| embedding | | 544,997,376(약 5.4억) |
| lm_head | | 544,997,376(약 5.4억) |
| 마지막 RMSNorm | | 3,584 |
| 합 | | 7,615,616,512(약 76억) |

- MLP가 모델 가중치의 약 75%입니다. 한 층에서 MLP는 attention의 약 7배입니다.
- embedding과 lm_head는 shape가 같지만 이 모델에서는 값이 다른 별개의 행렬입니다.

## CueUnbind가 고친 곳

<a href="../uploads/concepts/k9-mlp-start.svg"><img src="../uploads/concepts/k9-mlp-start.svg" alt="고친 뉴런 64개의 열이 94개 위치마다 더하는 벡터의 norm. 93번 위치에서 195.7로 가장 크고, 다른 위치는 평균 2.9"></a>

- 21층 down_proj에서 뉴런 64개의 열(3,584 × 64)만 바꿨습니다. 가중치는 모든 위치가 함께 쓰므로, 고친 열은 그 뉴런이 활성화되는 위치마다 쓰입니다.
- 그래서 응답 시작 위치에서 크게 활성화되고 다른 위치에서는 거의 꺼진 뉴런을 골랐습니다. 이 문항에서 64개 뉴런의 평균 |aₙ|은 93번에서 4.34, 다른 위치에서 0.25입니다.
- 고친 열이 더하는 벡터의 norm은 93번에서 195.7이고, 다른 93개 위치는 평균 2.9입니다. 바로 앞 92번("assistant")이 47.2로 그다음입니다.
- 뉴런을 고르는 식, 더하는 값 δ d를 정한 기준, 다른 위치로 새는 양(5.6%)은 6쪽에 있습니다.

## 자주 받는 물음

- **MLP도 residual stream 위에서 계산하나?** 네. residual stream은 단계 이름이 아니라 위치마다 흐르는 벡터를 부르는 이름입니다. MLP는 그 hidden state를 읽고(RMSNorm을 거쳐), 계산한 출력을 같은 hidden state에 더합니다. attention도 같습니다.
- **뉴런 64개면 한 가지 뜻을 고친 것인가?** 아닙니다. 64개가 함께 정해진 방향 d를 더하도록 열을 바꾼 것이고, 뉴런 하나하나의 뜻을 정한 것은 아닙니다.
- **MLP만 고치면 되지 않나?** 시작 쪽만 고치면 길이는 줄지만 추론 지시문과 Long-CoT 사이의 연결이 남습니다(6쪽 "두 곳을 다 고쳐야 하나", 8쪽).

이전 쪽: [3-1. attention head](3-attention-head.html), 다음 쪽: [4. head 바꿔 넣기](4-activation-patching.html)
