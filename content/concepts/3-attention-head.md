---
title: 3-1. attention head, 앞 위치에서 정보를 읽어 오는 부품
order: 3
summary: attention head는 query와 key로 한 위치에서 앞 위치들을 얼마나 볼지 정하고, value로 무엇을 가져올지 정한 뒤, o_proj로 그 값을 3,584차원으로 바꿔 그 위치의 벡터에 더합니다. Q, K, V가 왜 따로 있어야 하는지와 o_proj가 하는 일을 손 계산과 실제 값으로 하나씩 봅니다.
---

attention을 모르는 사람도 따라올 수 있게 차례대로 씁니다. 실제 값은 1, 2, 3-2쪽과 같은 입력(문항 68, 94개 위치)을 SFT에 넣어 잰 것이고, 예는 주로 16층 head 15입니다. 모르는 말은 [0쪽](0-basics.html)에 있습니다.

## 1. head가 풀어야 하는 문제

- 93번 위치(응답 시작)는 다음 토큰을 정하는 위치입니다([1쪽](1-tokens-and-first-word.html)). 93번 위치의 hidden state는 93번 토큰("↵")의 embedding에서 출발합니다. 시스템 프롬프트의 "step"이나 문제 글의 숫자처럼 **다른 위치에 있는 정보는 누가 가져다주어야** 93번 위치의 hidden state에 생깁니다.
- 위치 사이에서 정보를 옮기는 부품은 attention뿐입니다. MLP는 자기 위치만 봅니다([3-2쪽](3b-mlp.html)).
- 그래서 head는 세 가지를 정해야 합니다.

| 정할 것 | 맡는 계산 |
|---|---|
| 어느 위치를 얼마나 볼까 | query(Q)와 key(K) |
| 그 위치에서 무엇을 가져올까 | value(V) |
| 가져온 것을 내 hidden state에 어떻게 더할까 | o_proj |

## 2. 한눈에: head 하나가 하는 계산

93번 위치를 예로 듭니다. 다른 위치도 같은 계산을 따로 합니다. 숫자는 이 모델(Qwen2.5-7B-Instruct)의 실제 차원입니다.

<a href="../uploads/concepts/k5-head.svg"><img src="../uploads/concepts/k5-head.svg" alt="attention head 하나의 계산 다섯 단계: query, key, 가중치, value, 내보내기"></a>

| 단계 | 하는 일 | shape |
|---|---|---|
| ① query | 93번 위치의 hidden state에 이 head의 query 가중치를 곱함. "무엇을 찾는가"에 해당 | 128차원 |
| ② key | 0–93번 위치의 hidden state마다 key 가중치를 곱함. "이 위치에 무엇이 있나"에 해당 | 위치마다 128차원 |
| ③ attention weight | query와 위치마다의 key를 원소끼리 곱해 더한 attention score 94개를 √128(약 11.3)로 나누고 softmax로 바꿈 | 94개, 합 1 |
| ④ value | 0–93번 위치의 hidden state마다 value 가중치를 곱하고, ③의 attention weight로 가중 평균함 | 128차원 |
| ⑤ 내보내기 | o_proj(head 28개가 낸 z를 합치는 행렬)에서 이 head에 해당하는 열(3,584 × 128)을 ④에 곱함 | 3,584차원 |

- ⑤의 3,584차원이 **"head가 그 위치에 더하는 값"**이고, 93번 위치의 hidden state에 더해집니다([2쪽 9절](2-residual-stream.html)).
- ③의 값을 **attention weight**라고 합니다. "head가 어디를 읽는가"는 이 값으로 봅니다.
- 아래 3–7절에서 이 다섯 단계를 하나씩 풉니다.

## 3. Q, K, V는 각각 무엇인가

16층 head 15의 실제 차원으로 씁니다. x는 그 위치의 벡터(RMSNorm을 거친 3,584차원)입니다.

| 이름 | 만드는 법 | shape | 쓰는 곳 |
|---|---|---|---|
| <span style="white-space:nowrap">query(q)</span> | x에 q_proj 행렬에서 이 head에 해당하는 행 128개(128 × 3,584)를 곱함 | 128차원 | attention score를 낼 때 **찾는 쪽**. 이 위치가 무엇을 찾는지를 나타냄 |
| <span style="white-space:nowrap">key(k)</span> | 위치마다 x에 k_proj 행렬의 행 128개를 곱함 | 위치마다 128차원 | attention score를 낼 때 **찾아지는 쪽**. 이 위치가 어떤 물음에 뽑힐지를 나타냄 |
| <span style="white-space:nowrap">value(v)</span> | 위치마다 x에 v_proj 행렬의 행 128개를 곱함 | 위치마다 128차원 | 이 위치가 뽑혔을 때 **넘겨줄 값** |

- 위치 j의 attention score는 q와 kⱼ를 원소끼리 곱해 더한 값(내적)입니다. q와 kⱼ가 같은 쪽을 가리킬수록 커집니다.
- 이름은 자료를 찾는 방식에서 왔습니다. 찾는 말(query)을 항목마다 붙은 색인(key)과 맞춰 보고, 맞은 항목의 내용(value)을 꺼냅니다.
- 행렬의 shape는 q_proj가 3,584 × 3,584(head 28개 × 128행), k_proj와 v_proj가 512 × 3,584(key, value 묶음 4개 × 128행)입니다. 곱한 뒤 더하는 상수(bias)도 하나씩 있습니다.
- 이 모델은 query head 7개가 key와 value 한 묶음을 함께 씁니다(GQA). head 15는 묶음 2(head 14–20)를 씁니다. 그래서 head 14–20은 같은 key와 value를 보지만, query가 달라 서로 다른 위치를 볼 수 있습니다.

## 4. 손으로 따라 해 보기(장난감 예)

위치 3개, 벡터는 2차원입니다. 2번 위치(응답 시작)가 0번 "step"을 찾게 하는 것이 목표입니다.

| 위치 | 토큰 | x |
|---|---|---|
| 0 | "step" | (2, 1) |
| 1 | "solve" | (0, 3) |
| 2 | "↵" | (1, 1) |

**(가) Q, K 없이 벡터끼리 바로 견주면.** score = x₂ ⋅ xⱼ ÷ √2(차원 수 2의 제곱근)입니다.

```
0번: (1×2 + 1×1) ÷ 1.414 = 3 ÷ 1.414 = 2.12
1번: (1×0 + 1×3) ÷ 1.414 = 3 ÷ 1.414 = 2.12
2번: (1×1 + 1×1) ÷ 1.414 = 2 ÷ 1.414 = 1.41
softmax → 0.40, 0.40, 0.20
```

0번과 1번을 가를 수 없습니다. x₂가 두 벡터와 똑같이 닮았기 때문입니다.

**(나) Q, K로 견주면.** query 행렬의 행은 (1, 1), (0, 0), key 행렬의 행은 (1, 0), (0, 0)이라고 합니다.

```
q₂ = (1×1 + 1×1, 0×1 + 0×1) = (2, 0)
k₀ = (1×2 + 0×1, 0) = (2, 0)     k₁ = (0, 0)     k₂ = (1, 0)
score q₂ ⋅ kⱼ:  4,    0,    2
÷ √2:          2.83, 0,    1.41
e의 거듭제곱:   16.9, 1.0,  4.1     (합 22.0)
softmax:       0.768, 0.045, 0.187
```

key 행렬은 위치마다 첫째 숫자만 남겨 내보내고, query 행렬은 "첫째 숫자가 큰 위치"를 찾는 물음을 만듭니다. 그래서 첫째 숫자가 가장 큰 0번이 77%로 뽑힙니다.

**(다) V로 가져오면.** value 행렬의 행은 (0, 1), (0, 0)이라고 합니다. 위치마다 둘째 숫자를 넘겨줄 값으로 만듭니다.

```
v₀ = (1, 0)     v₁ = (3, 0)     v₂ = (1, 0)
head가 내는 z = 0.768 × v₀ + 0.045 × v₁ + 0.187 × v₂
             = (0.768 × 1 + 0.045 × 3 + 0.187 × 1, 0)
             = (0.768 + 0.135 + 0.187, 0) = (1.09, 0)
```

0번은 첫째 숫자로 **뽑혔고**, 둘째 숫자를 **넘겨주었습니다.** 찾을 때 쓴 정보와 가져간 정보가 다릅니다. key와 value를 따로 두었기 때문에 가능한 일입니다. 이 z를 hidden state에 더하는 것이 o_proj입니다(7절).

## 5. 왜 Q, K, V를 따로 두나

<a href="../uploads/concepts/k10-qk.svg"><img src="../uploads/concepts/k10-qk.svg" alt="16층 head 15가 93번 위치에서 주는 attention weight. Q, K를 쓰면 7번 step 53%, 4번 reason 24%, 8번 쉼표 11%, 5번 step 4%, 자기 위치 1%. Q, K를 빼고 벡터끼리 견주면 자기 위치 98.7%, 7번 0.0%"></a>

1. **Q, K가 없으면 자기 자신만 봅니다.** hidden state끼리 바로 견주면 자기 자신과의 score가 크게 나오기 쉽습니다. 자기와 가장 닮았기 때문입니다. 16층의 실제 입력으로 계산해 보면 93번은 자기 위치에 98.7%, 7번 "␣step"에 0.0%를 줍니다. Q, K를 쓰는 실제 모델은 7번에 53%, 자기 위치에 0.6%를 줍니다.
2. **찾는 쪽과 찾아지는 쪽은 할 일이 다릅니다.** Q와 K를 같은 행렬로 만들면 자기 자신과의 score(q ⋅ q)가 크게 나오기 쉬워 같은 문제가 남습니다. 행렬을 따로 두어야 "나와 다른 것"을 찾는 물음을 만들 수 있습니다. head 15는 93번의 "↵"에서 7번의 "␣step"을 찾습니다.
3. **뽑을 때 쓰는 정보와 넘겨줄 정보가 다릅니다.** key는 "뽑힐지"를, value는 "뽑히면 무엇을 넘길지"를 정합니다. 4절의 장난감 예에서 0번은 첫째 숫자로 뽑히고 둘째 숫자를 넘겼습니다. 한 값으로 둘을 다 하면 따로 고를 수 없습니다.
4. **head마다 Q, K, V가 따로 있어야 여러 곳을 함께 읽습니다.** head 하나는 위치마다 attention weight를 한 벌만 냅니다. 층마다 head가 28개라서 한 층에서 28가지로 읽습니다. 16층에서도 head 15는 7번을, 다른 head 20개는 1번("system")을 가장 많이 봅니다([2쪽 10절](2-residual-stream.html)).
5. **128차원으로 줄여서 계산합니다.** head 하나는 3,584차원을 다 쓰지 않고 128차원으로 줄인 q, k, v로 계산합니다. head 28개의 출력을 이어 붙이면 다시 3,584차원(28 × 128)이 되고, 이것을 o_proj가 hidden state에 더할 값으로 바꿉니다.

같은 토큰 "␣step"이 5번과 7번에 있지만 head 15는 7번에 53%, 5번에 4%를 줍니다. 두 위치는 embedding이 같아도 16층에 들어올 때는 앞층들이 더한 값이 달라 벡터가 다르고, 위치 차이도 score에 들어갑니다(6절의 RoPE). 이 문항에서 둘 가운데 어느 쪽이 얼마나 큰지는 따로 재지 않았습니다.

## 6. attention score를 attention weight로 바꾸기

| 단계 | 하는 일 | 왜 |
|---|---|---|
| <span style="white-space:nowrap">√128로 나누기</span> | score를 √128(약 11.3)로 나눔 | 차원이 클수록 내적이 커지기 쉬워 범위를 맞춤. 나누지 않으면 softmax가 한 위치에 거의 모든 attention weight를 주기 쉽고 학습이 잘 되지 않음(Vaswani 외 2017, "Attention Is All You Need") |
| <span style="white-space:nowrap">뒤 위치 가리기</span> | 위치마다 뒤 위치의 score를 −∞로 바꿔 attention weight를 0으로 만듦 | 생성할 때는 뒤 토큰이 아직 없음. 학습할 때는 답 전체를 한꺼번에 넣으므로, 가려야 학습 때와 생성 때의 계산이 같아짐. 그래서 93번은 0–93번만 봄 |
| <span style="white-space:nowrap">softmax</span> | score마다 e의 거듭제곱을 구해 그 합으로 나눔 | 합이 1인 attention weight가 됨. score 차가 1 늘면 attention weight의 비가 e배(약 2.7배) 커짐 |
| <span style="white-space:nowrap">RoPE(위치 넣기)</span> | q와 k의 128차원을 둘씩 짝지어 64쌍으로 보고, 쌍마다 위치 번호에 비례하는 각도만큼 돌린 뒤 score를 냄. 쌍마다 도는 속도가 다름. value는 돌리지 않음 | 돌린 q와 k의 내적이 두 위치의 거리에 따라 달라짐. 그래서 같은 토큰이라도 위치가 다르면 score가 달라짐 |

실제 head 15의 93번 위치 score(√128로 나눈 뒤)로 softmax를 따라가면 이렇습니다.

| 위치 | 토큰 | score | attention weight |
|---|---|---|---|
| 7 | "␣step" | 19.59 | 53% |
| 4 | "␣reason" | 18.81 | 24% |
| 8 | "," | 17.99 | 11% |
| 5 | "␣step" | 17.00 | 4% |
| 93(자기 위치) | "↵" | 15.15 | 0.6% |

- 7번과 4번의 score 차는 0.785이고, e의 0.785제곱은 2.19입니다. attention weight도 53.0% ÷ 24.2% = 2.19배입니다.
- 7번과 93번의 score 차는 4.45이고, attention weight는 약 85배 차이 납니다. score가 조금만 달라도 attention weight는 크게 갈립니다.

## 7. o_proj: head의 출력을 hidden state에 더하는 행렬

**정의.** o_proj는 층마다 attention 끝에 하나씩 있는 3,584 × 3,584 행렬입니다. 이름은 output projection(출력을 바꾸는 행렬)의 줄임입니다.

| | 내용 |
|---|---|
| <span style="white-space:nowrap">받는 것</span> | head 28개가 낸 z₀, z₁, …, z₂₇(128차원씩)을 차례로 이어 붙인 3,584차원 |
| <span style="white-space:nowrap">내는 것</span> | hidden state에 더할 3,584차원(그 층의 attention 출력) |
| <span style="white-space:nowrap">열의 나눔</span> | 열 0–127은 z₀에만, 열 128–255는 z₁에만 곱해짐. head 15는 열 1,920–2,047. **열 128개씩이 head 하나에 대응** |

그래서 o_proj를 한 번 곱하는 것은, head마다 "자기 열(3,584 × 128) × 자기 z(128차원)"를 구해 모두 더하는 것과 같습니다. 이 사이트에서 "head 출력"이라고 하는 것이 이 하나하나입니다.

<a href="../uploads/concepts/k11-oproj.svg"><img src="../uploads/concepts/k11-oproj.svg" alt="16층 o_proj. head 28개가 낸 z를 이어 붙인 3,584차원에 3,584 × 3,584 행렬을 곱한다. 행렬의 열은 128개씩 head 하나에 대응하고, head 15의 열을 곱하면 norm 9.9, 28개를 합친 attention 출력은 norm 18.2"></a>

**손으로 따라 해 보기.** head가 둘(A, B)이고, head가 내는 z는 2차원씩, hidden state는 4차원이라고 합니다. head A의 z는 4절의 (1.09, 0), head B의 z는 (0.5, 2.0)이라고 합니다.

```
          A의 열    | B의 열
o_proj = [ 1   0   |   0   0 ]
         [ 0   0   |   1   0 ]
         [ 2   0   |   0   1 ]
         [ 0   1   |   0   0 ]

한 번에 곱하기:  o_proj × (1.09, 0, 0.5, 2.0) = (1.09, 0.5, 4.18, 0)

head마다 나눠 곱하기:
  A 출력 = A의 열  × (1.09, 0)  = (1.09, 0,   2.18, 0)
  B 출력 = B의 열  × (0.5, 2.0) = (0,    0.5, 2.0,  0)
  합                           = (1.09, 0.5, 4.18, 0)   ← 한 번에 곱한 값과 같음
```

**실제 값(16층, 93번).** head 15가 낸 z₁₅는 128차원(norm 11.4)입니다. 여기에 head 15의 열을 곱한 것이 3,584차원의 head 15 출력(norm 9.9)입니다. 28개를 합친 16층 attention 출력은 norm 18.2입니다. 28개를 따로 구해 더한 값과 o_proj를 한 번에 곱한 값의 차는 최대 5e-7로 계산 오차 수준입니다. o_proj에는 더하는 상수(bias)가 없어서 정확히 나뉩니다.

**왜 필요한가.**

1. **차원을 되돌립니다.** head가 낸 z는 그 head만의 128차원입니다. hidden state는 3,584차원이라서, 더하려면 바꿔야 합니다.
2. **어디에 더할지 정합니다.** o_proj의 열이 z를 hidden state의 어느 방향으로 더할지 정합니다. 뒤층의 head와 MLP는 hidden state에서 그 방향을 읽습니다. value가 "무엇을 읽어 올지"(3,584차원 → 128차원)를 정한다면, o_proj는 "어떻게 더할지"(128차원 → 3,584차원)를 정합니다.
3. **head 28개를 한 벡터로 합칩니다.** head마다 따로 계산한 결과가 o_proj에서 하나의 attention 출력으로 더해집니다.

**CueUnbind와의 관계.** 본문 쪽 고치기는 head 9개의 o_proj 열 묶음(3,584 × 128)만 바꿉니다. 지시문 6개 위치에서 그 head가 꺼내는 value가 놓인 방향 6개(head의 128차원 공간 안)를 찾고, 그 방향으로 들어온 출력은 더하지 않도록 열을 고칩니다([6쪽](6-weight-edit.html)). 같은 입력이면 head가 어디를 보는지는 그 head의 Q, K가 정하므로 그대로이고, 바뀌는 것은 더하는 값입니다. 6쪽 식의 Q_h는 이 방향 6개를 모은 행렬(6 × 128)이고, query의 Q와는 다른 것입니다.

## 8. head는 몇 개이고, 번호는 어떻게 붙이나

| 항목 | 이 모델 |
|---|---|
| 층 | 28개, 0–27층 |
| 층마다 head | 28개, head 0–27 |
| 모델 전체의 head | 28 × 28 = 784개. (16, 15)는 16층의 head 15 |
| head 하나의 query, key, value | 128차원씩(3,584 ÷ 28) |
| key, value를 만드는 단위 | 층마다 4개. head 0–6, 7–13, 14–20, 21–27이 하나씩 함께 씀(GQA) |

- 층마다 head의 수와 계산 방식은 같고, 가중치는 층마다, head마다 다릅니다. 0층의 head 2와 19층의 head 2는 번호만 같은 별개의 부품입니다.
- 한 층의 head 28개는 같은 입력(그 층에 들어온 hidden state들)을 함께 계산하고, 출력은 모두 더해집니다. head끼리 차례로 값을 넘기지 않습니다.
- 다른 층의 head끼리도 직접 잇는 선은 없습니다. 앞층 head가 hidden state에 더한 값을 뒤층 head가 그 벡터에서 읽을 뿐입니다([2쪽 11절](2-residual-stream.html)).
- head가 무엇을 맡을지는 학습이 정합니다. 16층에서는 head 28개 가운데 20개가 93번에서 1번 위치("system")를 가장 많이 봅니다. 읽을 곳이 없을 때 attention weight를 맡겨 두는 위치로 알려져 있습니다(attention sink, [2쪽 10절](2-residual-stream.html)).

## 9. "head"라는 말이 가리키는 것

| 말 | 가리키는 것 |
|---|---|
| attention head | 이 쪽의 부품. 층마다 28개, 모두 784개. 이 사이트에서 그냥 "head"라고 하면 이것 |
| lm_head | 맨 끝에서 hidden state를 토큰 152,064종의 logit으로 바꾸는 행렬 하나. attention head와 상관없는 부품 |
| head heatmap | attention head마다 값을 바꿔 넣었을 때의 효과를 셀에 칠한 그림([4쪽](4-activation-patching.html)) |
| head 9개, head 20개 | 고칠 대상으로 고른 attention head의 묶음([9쪽](9-head-selection.html)) |

## 10. 실제 head 둘이 93번 위치에서 읽는 곳

<a href="../uploads/concepts/k6-attention.svg"><img src="../uploads/concepts/k6-attention.svg" alt="93번 위치가 0–93번 위치에 준 attention weight 막대. 16층 head 15는 추론 지시문에 몰리고, 19층 head 2는 자기 위치와 system 문장을 나눠 본다"></a>

| head | 모델 | 가장 많이 본 곳 | system 문장 합(추론 지시문) | 자기 위치 |
|---|---|---|---|---|
| 16층 head 15 | SFT | 7번 "␣step" 53%, 4번 "␣reason" 24%, 8번 "," 11% | 99%(92%) | 0.6% |
| 16층 head 15 | A1 | 7번 "␣step" 76% | 97%(94%) | 0.3% |
| 19층 head 2 | SFT | 자기 위치 39%, "assistant" 13%, "␣step" 12%, "system" 12% | 25%(20%) | 39% |
| 19층 head 2 | A1 | 자기 위치 65%, "␣step" 7% | 15%(8%) | 65% |

- 16층 head 15는 **두 모델 모두** system 메시지의 추론 지시문("Please reason step by step,")을 거의 전부 읽습니다.
- 19층 head 2는 같은 head라도 **모델마다 읽는 attention weight가 다릅니다.** SFT는 system 문장을 25%, A1은 15% 읽습니다.
- attention weight는 "어디를 읽나"만 보여 줍니다. 읽어 온 값이 logit을 어떻게 바꾸는지는 4번 쪽처럼 값을 바꿔 넣어 봐야 압니다.

## 11. head와 logit은 어떤 관계인가

- **Okay를 내는 head, To를 내는 head는 없습니다.** head는 앞 위치에서 읽어 온 것을 자기 hidden state에 더할 뿐입니다.
- 토큰마다 logit을 내는 것은 **맨 끝의 lm_head 하나**입니다. lm_head는 152,064 × 3,584 행렬이고, 토큰마다 3,584차원의 줄이 하나씩 있습니다. 27층 뒤의 벡터(마지막 norm을 거친 값)와 그 줄을 원소끼리 곱해 더한 것이 그 토큰의 logit입니다.
- 그래서 head 하나가 Okay의 logit에 주는 영향은 두 길로 옵니다.
  1. **바로 가는 길(direct effect).** head 출력이 그대로 남아 lm_head를 거쳐 logit에 더해지는 양입니다.
  2. **뒤층을 거치는 길(indirect effect).** 뒤층의 head와 MLP가 이 출력을 읽고 계산을 바꿔 생기는 양입니다.
- 19층 head 2의 direct effect는 ld로 0.015뿐입니다. 그런데 이 head의 값을 바꿔 넣으면 ld가 0.85 움직입니다. 거의 모두 indirect effect입니다(4번 쪽).

## 12. norm으로 보면

- 19층 head 2가 93번 위치에 더하는 출력의 norm은 6.2이고, 그 hidden state(18층 뒤)의 norm은 93.7입니다. head 하나의 출력은 hidden state 전체의 일부입니다.
- 16층 head 15가 93번에 더하는 출력의 norm은 9.9이고, head 28개를 합친 16층 attention 출력은 18.2, 같은 층 MLP 출력은 23.0입니다([3-2쪽](3b-mlp.html)). 출력끼리 방향이 달라 norm을 그냥 더한 값과는 같지 않습니다.

이전 쪽: [2. residual stream](2-residual-stream.html), 다음 쪽: [3-2. MLP](3b-mlp.html)
