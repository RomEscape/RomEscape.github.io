---
track: cueunbind
title: 잔차 연결과 위치별 벡터
order: 2
question: 토큰 94개가 한 층을 지나면 벡터는 몇 개 남을까요?
summary: 각 위치의 3,584차원 벡터에 어텐션과 MLP의 출력이 차례로 더해지고, 이 흐름을 잔차 스트림이라고 부릅니다.
---

[문항 68의 입력](1-tokens-and-first-word.html)에서 7번은 ‘␣step’, 93번은 줄바꿈입니다. 답을 고를 때 쓰는 93번 벡터에 7번의 정보가 어떻게 들어갈까요? 먼저 두 자리가 각각 따로 유지되는지 살펴봅시다.

**한 시점의 내부 상태(hidden state)를 숫자 표로 그리면 94행 × 3,584열입니다.** 토큰 위치마다 한 행을 쓰고, 그 안에 숫자 3,584개를 적습니다. 0번 층 뒤에도 27번 층 뒤에도 표 크기는 같습니다. 한 행을 골라 층마다 어떤 값이 더해졌는지 따라가는 것이 잔차 스트림(residual stream)을 보는 방법입니다.

| 표에서 고른 부분 | 숫자 몇 개를 보나요? |
|---|---|
| 7번 행 | ‘␣step’을 나타내는 3,584개 |
| 93번 행 | 줄바꿈 자리의 문맥을 나타내는 3,584개 |
| 두 행에서 같은 열 하나씩 | 각 행에서 한 개씩, 모두 두 개 |

처음 읽을 때는 3절의 빨간 화살표와 7절의 작은 계산을 연결해 보세요. 8절부터는 같은 문항을 표준 SFT에 넣어 잰 실제 값을 봅니다.

## 1. 용어 다섯

| 용어 | 뜻 | 이 글의 예 |
|---|---|---|
| 벡터 | 숫자를 한 줄로 늘어놓은 것. 숫자의 개수를 차원이라고 합니다 | 이 모델의 위치별 hidden state는 3,584차원 |
| <span style="white-space:nowrap">hidden state</span> | 모델 안에서 한 위치를 나타내는 벡터. 층을 지날 때마다 값이 바뀝니다 | "15층 뒤 7번 위치의 hidden state" |
| <span style="white-space:nowrap">residual connection</span> | 층의 출력을 들어온 hidden state에 더해 내보내는 연결. skip connection이라고도 합니다 | x + attention 출력 |
| <span style="white-space:nowrap">residual stream</span> | 한 위치의 hidden state가 embedding에서 시작해 층마다 더해지며 마지막 층까지 이어지는 길. 그 길 위의 hidden state를 가리키기도 합니다 | 위치가 94개이니 94줄 |
| norm | 벡터의 길이. 숫자마다 제곱해 더한 값의 제곱근(L2 norm)입니다 | 27층 뒤 93번 위치 578.7 |

## 2. 토큰 번호로 시작 벡터 찾기

| 단계 | 무엇인가 | 예 |
|---|---|---|
| 토큰 | 입력 글을 나눈 조각. 이 입력은 94개, 위치 번호 0–93 | 7번 위치 = "␣step" |
| token id | 사전에서 그 토큰의 번호. embedding 표에서 어느 행을 꺼낼지 정함 | 두 ‘␣step’의 id는 같음 |
| <span style="white-space:nowrap">embedding</span> | 토큰마다 3,584차원 벡터를 정해 둔 표(152,064 × 3,584)에서 꺼낸 그 행. 학습으로 정해진 값 | 7번 위치 hidden state의 시작값 |

- embedding이 각 위치 hidden state의 시작값(x₀)입니다. 이 값이 0층부터 27층까지 차례로 지나갑니다.
- 같은 토큰이면 위치가 달라도 embedding이 같습니다. 5번과 7번은 둘 다 "␣step"이라 시작값이 똑같습니다.
- Qwen2.5는 위치 정보를 hidden state에 더하지 않습니다. attention 안에서 query와 key를 위치만큼 회전시켜 넣습니다(RoPE, [어텐션 헤드](3-attention-head.html)).

## 3. 그림의 가로는 위치, 세로는 층

<a href="../uploads/concepts/k2-grid.svg"><img src="../uploads/concepts/k2-grid.svg" alt="토큰 위치(가로)와 층(세로)의 격자. 세로 한 줄이 한 위치의 hidden state가 층을 지나는 흐름이고, 빨간 사선은 16층 head 15가 15층 뒤 7번 위치의 hidden state를 읽어 93번 위치에 더하는 길"></a>

이 그림에서는 앞서 설명한 표의 한 행을 네모 하나로 줄였습니다. 가로로는 94개 위치 중 8개만 골랐고, 세로로는 층마다 달라지는 값을 그렸습니다.

- **세로 한 줄이 한 위치의 residual stream입니다.** 한 위치의 hidden state가 embedding에서 시작해 0층 뒤, 1층 뒤, …, 27층 뒤로 이어집니다. 위치가 94개이니 94줄입니다.
- **층을 지나도 hidden state는 위치마다 따로 94개입니다.**
- **층은 94개 위치 모두를 같은 가중치로 한꺼번에 계산합니다.**
- **세로 화살표(같은 위치 안)는 더하기로 이어지고(4–5절), 위치를 가로지르는 길은 attention뿐입니다(6–8절).** 빨간 사선이 그 한 예입니다.
- **다음 토큰의 logit은 27층 뒤 93번 hidden state에서 나옵니다.** 93번은 입력의 마지막 위치, 곧 응답 시작 위치입니다.

## 4. 잔차 연결은 같은 자리끼리 더합니다

두 숫자로 줄인 설명용 예입니다. 한 위치에 (3, 4)가 있고 어텐션 출력이 (−1, 2)라면 다음에 읽을 값은 (3 − 1, 4 + 2) = **(2, 6)**입니다. MLP가 이어서 (1, 0)을 더하면 (3, 6)이 됩니다. 두 번 더해도 숫자는 두 개입니다.

```
들어온 값 x → 어텐션 출력 더하기 → MLP 출력 더하기 → 다음 층
    (3, 4)  +     (−1, 2)       +    (1, 0)      = (3, 6)
```

이처럼 들어온 값에 계산 결과를 더하는 연결을 **잔차 연결(residual connection)**이라고 합니다. 원래 입력에서 원하는 출력까지 필요한 차이를 잔차라고 부릅니다(He 외, 2015). Transformer는 어텐션과 MLP에 각각 이 연결을 둡니다(Vaswani 외, 2017).

- 앞 층에서 쓴 정보는 합의 일부로 뒤 층에 전해집니다. 반대 방향의 값이 더해지면 그 정보가 약해질 수도 있습니다.
- 뒤 층은 앞 층들이 만든 합을 읽습니다. 위 결과 (3, 6)만 보고 (−1, 2)를 따로 알아내기는 어렵습니다. 여러 다른 덧셈도 같은 결과를 만들기 때문입니다.
- 학습할 때도 더하기를 따라 오차가 앞 층까지 전달되는 길이 생깁니다.

이 더하기가 이어지는 흐름을 residual stream이라고 합니다(Elhage 외, 2021). 각 층은 여기서 값을 **읽고(read)** 여기에 출력을 **더합니다(write)**.

## 5. 한 위치에서 다음 층으로 이어지는 계산

<a href="../uploads/concepts/k12-residual.svg"><img src="../uploads/concepts/k12-residual.svg" alt="93번 위치의 residual stream을 가로줄로 그린 그림. 층마다 RMSNorm을 건 사본을 attention이 읽어 출력을 더하고, 이어서 MLP가 읽어 출력을 더한다. 0층 뒤 norm 11.84, 1층 뒤 16.37, 27층 뒤 578.7"></a>

이번 그림은 93번의 세로줄 하나를 옆으로 눕힌 것입니다. 아래 식의 x는 들어온 값, h는 어텐션을 더한 값입니다. RMSNorm은 큰 값과 작은 값의 크기 차이를 조절해 계산에 쓸 사본을 만듭니다. 같은 두 단계를 94개 위치마다 수행합니다.

```
h      = x + attention(RMSNorm(x))     ← ① 읽고 더하기. attention은 다른 위치도 읽음
x다음  = h + MLP(RMSNorm(h))           ← ② 읽고 더하기. MLP는 자기 위치만 봄
```

| 단계 | 하는 일 |
|---|---|
| 읽기(read) | hidden state에 RMSNorm을 걸어 norm을 맞춘 사본을 attention이나 MLP에 넣습니다. 흐르는 hidden state 자체는 바뀌지 않습니다(pre-norm 구조) |
| 계산 | attention이나 MLP가 3,584차원 출력을 냅니다 |
| 더하기(write) | 그 출력을 hidden state에 더합니다. 다음 단계는 더한 값을 받습니다 |

- **마지막 hidden state는 embedding부터 층마다 더한 것의 합입니다.** 식으로 쓰면 x₂₈ = x₀ + (a₀ + a₁ + … + a₂₇) + (m₀ + m₁ + … + m₂₇)입니다. a는 그 층의 attention 출력(head 28개 출력의 합), m은 그 층의 MLP 출력입니다. 93번 위치에서 embedding과 이 출력 56개를 직접 더해 보면 모델의 마지막 hidden state와 상대 차 1e-7 미만으로 같습니다. 층과 층 사이에 더하기 말고 다른 계산이 없다는 뜻입니다.
- **다음 토큰은 맨 끝에서 나옵니다.** 27층 뒤 hidden state에 마지막 RMSNorm을 걸고 lm_head(3,584차원을 152,064개 logit으로 바꾸는 행렬)를 곱합니다. 93번 위치에서 ld = logit(Okay) − logit(To) = 14.54입니다.

<a href="../uploads/concepts/k13-norms.svg"><img src="../uploads/concepts/k13-norms.svg" alt="지난 층 수에 따른 hidden state의 norm. 93번은 0.92에서 578.7로 커지고, 7번은 27층에서 345.7에서 293.1로 줄어든다. 오른쪽은 27층 뒤 93번 hidden state를 embedding, attention 출력 28개의 합, MLP 출력 28개의 합으로 나눈 norm과 cosine"></a>

- **norm은 층을 지날수록 대체로 커집니다.** 93번 위치는 embedding 0.92 → 0층 뒤 11.84 → 18층 뒤 93.73 → 27층 뒤 578.66입니다. RMSNorm은 읽을 때만 걸리고 흐르는 값을 줄이지 않는데, 출력은 층마다 더해지기 때문입니다.
- **늘 커지는 것은 아닙니다.** 7번 위치는 27층에서 345.7 → 293.1로 줄었습니다. 더하는 출력이 hidden state와 반대쪽 방향을 가지면 더해도 짧아집니다.
- 27층 뒤 93번 hidden state에서 embedding은 norm 0.9로 아주 작고, attention 출력 28개의 합은 311.7, MLP 출력 28개의 합은 530.9입니다. 셋의 norm을 그냥 더하면 843.5이지만, 방향이 달라 서로 일부 상쇄되어 합의 norm은 578.7입니다.

## 6. 다른 위치의 정보를 읽는 어텐션

| 부품 | 다른 위치를 읽나 | 하는 일 |
|---|---|---|
| <span style="white-space:nowrap">embedding</span> | 아니요 | 토큰마다 정해진 벡터를 꺼냄 |
| <span style="white-space:nowrap">RMSNorm</span> | 아니요 | 자기 위치 hidden state의 norm만 맞춤 |
| <span style="white-space:nowrap">attention</span> | 예, 자기 위치와 그 앞 위치 | 위치마다 attention weight를 정해 앞 위치들의 value를 가중 평균하고, o_proj를 거쳐 자기 위치에 더함 |
| MLP | 아니요 | 자기 위치의 hidden state만 보고 계산해 더함([MLP](3b-mlp.html)) |
| <span style="white-space:nowrap">lm_head</span> | 아니요 | 위치마다 logit을 냄. 다음 토큰은 마지막 위치의 logit으로 고름 |

attention head 하나가 93번 위치에서 다른 위치의 정보를 옮겨 오는 순서는 이렇습니다.

1. **attention weight 정하기.** 0–93번 위치마다 얼마나 읽을지 정합니다. 합은 100%입니다. 어떻게 정하는지는 [어텐션 헤드](3-attention-head.html)의 query와 key에서 다룹니다.
2. **value의 가중 평균.** 각 위치의 hidden state(RMSNorm 뒤)에서 value(128차원)를 만들고, attention weight로 가중 평균합니다.
3. **자기 위치에 더하기.** 그 평균을 o_proj로 3,584차원으로 바꿔 93번 hidden state에 더합니다. 같은 층 head 28개의 결과가 모두 더해집니다.

- **읽힌 위치는 바뀌지 않습니다.** 읽기는 값을 복사해 오는 것입니다. "정보를 옮긴다"는 말은 한 위치의 정보가 다른 위치의 residual stream에 더해진다는 뜻입니다.
- **뒤 위치는 읽지 않습니다(causal mask).** 93번은 0–93번을, 7번은 0–7번만 읽습니다. 그래서 앞 위치의 hidden state는 뒤에 무엇이 오든 같습니다.
- **여러 층에 걸쳐 옮길 수 있습니다.** 어떤 층의 head가 5번의 정보를 7번에 더하고, 더 뒤 층의 head가 7번을 읽어 93번에 더하면, 5번의 정보가 두 번 옮겨져 93번에 닿습니다.
- MLP는 위치를 건너지 않으므로, 93번 위치가 지시문(3–8번 위치)의 정보를 갖게 되는 길은 attention뿐입니다.

## 7. 위치 세 개로 한 층 계산하기

<a href="../uploads/concepts/k14-move.svg"><img src="../uploads/concepts/k14-move.svg" alt="위치 3개, 4차원 hidden state의 장난감 예. 2번 위치의 head가 1번 위치를 attention weight 0.8로 읽어 4번 숫자에 0.8을 더하고, MLP가 2번 위치에서만 0.8을 더 더해 1.6이 된다. 읽힌 1번 위치는 그대로"></a>

위치 3개, 4차원 hidden state로 층 하나를 손으로 계산합니다. **위치**는 0·1·2번, **괄호 안 숫자**는 왼쪽부터 첫째·둘째·셋째·넷째로 읽습니다. 그림의 ReLU는 양수는 그대로 두고 음수는 0으로 바꾸는 계산입니다. 네 숫자의 뜻을 1번 = "Please인가", 2번 = "step인가", 3번 = "↵인가", 4번 = 시작값 0으로 정합니다. 값은 설명을 위해 정한 것입니다. 실제 모델의 정보는 흔히 여러 숫자에 걸친 방향(direction)에 실립니다.

| 단계 | 0번 Please | 1번 ␣step | 2번 ↵ |
|---|---|---|---|
| embedding(x) | (1, 0, 0, 0) | (0, 1, 0, 0) | (0, 0, 1, 0) |
| attention weight | 0번 1.0 | 0번 0.5, 1번 0.5 | 0번 0.1, 1번 0.8, 2번 0.1 |
| attention 출력 | (0, 0, 0, 0) | (0, 0, 0, 0.5) | (0, 0, 0, 0.8) |
| h = x + attention 출력 | (1, 0, 0, 0) | (0, 1, 0, 0.5) | (0, 0, 1, 0.8) |
| MLP 출력 | (0, 0, 0, 0) | (0, 0, 0, 0) | (0, 0, 0, 0.8) |
| 다음 층으로(h + MLP 출력) | (1, 0, 0, 0) | (0, 1, 0, 0.5) | (0, 0, 1, 1.6) |

1. **attention이 옮깁니다.** 이 head의 value(o_proj까지 합친 것)는 (0, 0, 0, 2번 숫자)입니다. 2번 위치의 attention 출력은 4번 숫자에 0.1 × 0 + 0.8 × 1 + 0.1 × 0 = 0.8을 둡니다. 1번 위치의 "step인가"가 2번 위치로 옮겨졌습니다.
2. **읽힌 위치는 그대로입니다.** 1번 위치의 hidden state는 2번이 읽은 뒤에도 같습니다. 1번은 자기 위치의 계산(0번과 자기를 0.5씩 읽음)으로만 바뀝니다.
3. **MLP는 위치마다 따로 계산합니다.** 이 예의 MLP는 모든 위치에 같은 식 (0, 0, 0, ReLU(3번 + 4번 − 1))을 씁니다. 2번 위치만 ReLU(1 + 0.8 − 1) = 0.8이 나옵니다. 자기 정보(3번 숫자)와 옮겨 온 정보(4번 숫자)가 한 위치에 함께 있어야 나오는 값입니다. 실제 MLP는 SwiGLU입니다([MLP](3b-mlp.html)).
4. **덮어썼다면 어떻게 되나.** h가 attention 출력만이라면 2번 위치는 (0, 0, 0, 0.8)이 되어 "↵인가"(3번 숫자)를 잃고, MLP는 ReLU(0 + 0.8 − 1) = 0을 냅니다. residual connection이 자기 정보와 옮겨 온 정보를 함께 남깁니다.
5. **다음 토큰은 마지막 위치에서.** lm_head가 예를 들어 ld = 3 × 4번 숫자 − 2를 계산한다면, 2번 위치에서 3 × 1.6 − 2 = 2.8로 Okay 쪽입니다. 2번 위치의 head가 1번에 attention weight 0을 주었다면 4번 숫자는 0으로 남고 ld = −2로 To 쪽입니다.

## 8. 16층 헤드 15가 7번 위치를 읽어 93번 위치에 더하기

3절 그림의 빨간 사선을 실제 값으로 따라갑니다.

1. **16층에 들어오는 값은 15층 뒤 hidden state입니다.** 그래서 사선이 "15층 뒤"에서 출발합니다. 이때 93번의 norm은 75.6, 7번은 87.2입니다.
2. **attention weight.** 16층 head 15가 93번 위치에서 7번("␣step") 53.0%, 4번("␣reason") 24.2%, 8번(",") 10.6%, 5번("␣step") 4.0%, 자기(93번) 0.6%를 줍니다.
3. **더하기.** 그 weight로 value를 가중 평균하고 o_proj를 거친 head 15 출력(norm 9.9)이 93번 hidden state에 더해집니다. 16층 head 28개 출력을 합친 attention 출력은 norm 18.2이고, 이어서 MLP 출력(norm 23.0)이 더해집니다. 그래서 사선이 "16층 뒤"의 93번에서 끝납니다(norm 80.9).
4. **7번에는 7번의 계산 결과가 더해집니다.** 93번에서 읽어 가는 동작 자체는 7번을 바꾸지 않습니다. 7번에서도 같은 층의 헤드와 MLP가 별도로 계산합니다.

## 9. 한 층에 있는 헤드 28개와 MLP 하나

<a href="../uploads/concepts/k3-layer.svg"><img src="../uploads/concepts/k3-layer.svg" alt="19층 하나에서 93번 hidden state에 head 0–27의 출력이 o_proj로 합쳐져 더해지고, 이어서 MLP 출력이 더해지는 그림. 막대는 head 출력의 실제 norm"></a>

```
h  = x + (head 0 출력 + head 1 출력 + … + head 27 출력)     ← attention 출력
x' = h + MLP 출력
```

- **모든 층에 head 0부터 27까지 28개와 MLP 하나가 있습니다.** 번호는 0부터 셉니다. 층마다 28개 head의 출력이 모두 더해지고, 하나만 더해지는 일은 없습니다.
- head 하나는 128차원 벡터를 냅니다. o_proj에서 그 head의 열 128개(3,584 × 128)가 이것을 3,584차원으로 바꿔 hidden state에 더합니다.
- 19층에서 93번 위치에 head 2가 더하는 출력의 norm은 6.24이고, 가장 큰 head 0은 12.01입니다. head 28개를 합친 attention 출력은 22.2, MLP 출력은 42.2입니다.
- 출력이 쌓여 hidden state의 norm은 18층 뒤 93.7에서 19층 뒤 107.7이 됩니다. 출력끼리 방향이 달라서 norm을 그냥 더한 값과는 같지 않습니다.

## 10. 같은 층의 head도 저마다 다른 위치를 읽습니다

<a href="../uploads/concepts/k2b-heads16.svg"><img src="../uploads/concepts/k2b-heads16.svg" alt="16층 head 28개가 93번 위치에서 가장 많이 읽는 위치와 그 attention weight, 그리고 7번 위치에 준 attention weight. head 6, 14, 15, 17이 7번을 가장 많이 읽고 head 15가 53%로 가장 큼"></a>

- 16층의 head 28개는 같은 입력을 같은 순간에 모두 계산합니다. 하지만 가중치가 달라서 읽는 위치가 다릅니다.
- head 하나의 attention weight는 0–93번 위치에 걸쳐 합이 100%입니다. head는 자기 위치와 그 앞 위치만 읽습니다.
- 7번("␣step")을 가장 많이 읽는 head는 6, 14, 15, 17번 네 개이고, head 15가 53%로 가장 큽니다.
- 20개 head는 1번 위치("system")에 attention weight를 가장 많이 줍니다. 앞쪽 위치 하나에 attention weight를 몰아 두는 현상으로, attention sink라고 합니다.
- head 15는 CueUnbind가 고치는 head 9개 가운데 하나입니다([가중치 편집](6-weight-edit.html)).

## 11. head끼리 직접 잇는 선은 없습니다

<a href="../uploads/concepts/k2c-write-read.svg"><img src="../uploads/concepts/k2c-write-read.svg" alt="15층의 head 28개와 MLP가 7번 hidden state에 출력을 더하고, 16층의 head 28개가 93번 위치에서 그 7번 hidden state를 각자의 attention weight로 읽는 그림. 15층 head 1과 16층 head 5를 빨갛게 표시"></a>

"15층 7번 위치의 head 1이 16층 93번 위치의 head 5와 이어지나?"를 실제 값으로 따라가면 이렇습니다.

1. **15층 head 1은 7번 hidden state에 더합니다.** 7번 위치에서 낸 출력(norm 2.54, 28개 가운데 13번째)을 7번 hidden state에 더합니다. head 1이 7번 위치에 붙어 있는 것은 아닙니다. head 1은 94개 위치 모두에서 같은 계산을 하고, 7번에서 낸 출력을 7번에 더한 것입니다.
2. **같은 층의 다른 head 27개와 MLP도 7번 hidden state에 더합니다.** 14층 뒤의 값에 이 출력들을 모두 더한 결과가 "15층 뒤 7번 hidden state"입니다(norm 87.2).
3. **16층 head 5는 93번 위치에서 7번 hidden state를 읽습니다.** attention weight는 6.1%입니다. 읽어 온 값에는 head 1의 출력도 섞여 있지만, head 5가 head 1의 출력만 골라 읽을 수는 없습니다.

| 묻는 것 | 답 |
|---|---|
| head끼리 전용 선이 있나 | 없습니다. 모든 head는 hidden state를 읽고, 출력을 hidden state에 더할 뿐입니다 |
| 15층 head 1의 정보가 16층 93번까지 가나 | 갈 수 있습니다. 16층 head가 7번을 읽으면 섞여서 갑니다 |
| 16층 head가 15층을 건너뛰고 더 앞 층의 값을 읽을 수 있나 | 16층이 받는 것은 15층 뒤의 합입니다. 앞 층에서 보탠 정보가 이 합에 남아 있으면 읽을 수 있습니다 |
| 0층 head 2와 19층 head 2는 같은 부품인가 | 아닙니다. 번호만 같고 가중치가 다릅니다. head는 28층 × 28개 = 784개이고, "19층 head 2"는 그 가운데 하나의 주소입니다 |

그래서 특정 헤드를 조사할 때는 **어느 위치의 hidden state에서 어떤 정보를 읽어 오는가**를 확인합니다. [CueUnbind의 헤드 편집](6-weight-edit.html)은 헤드 9개의 출력 행렬에서 지시문 여섯 토큰의 value가 만드는 방향 성분을 제거합니다.

## 12. 생성할 때 위치가 하나씩 늘어납니다

- 저장해 둔 값을 재사용하는 방식으로 생성하면, 모델은 첫 토큰을 골라 94번 위치로 붙이고, 94번 위치의 hidden state만 embedding부터 28개 층을 지나게 합니다.
- 0–93번 위치의 hidden state는 뒤 위치 때문에 바뀌지 않으므로(causal mask) 다시 계산하지 않습니다. attention이 읽을 key와 value만 층마다 저장해 두고 씁니다. 이를 KV cache라고 합니다.
- 학습 때는 여러 위치에서 동시에 다음 토큰을 맞힙니다. i번 위치의 마지막 hidden state로 i+1번 토큰을 맞히도록 학습합니다. 그래서 위치마다 hidden state가 끝까지 따로 있습니다.

## 13. 층마다 바로 읽어 보면(logit lens)

logit은 27층 뒤 hidden state에서만 나오지만, 중간 층의 hidden state에 같은 마지막 계산(RMSNorm과 lm_head)을 바로 걸어 볼 수 있습니다. 이를 logit lens라고 합니다. lm_head는 3,584차원 벡터를 152,064개 logit으로 바꾸는 행렬이고, attention head와는 다른 것입니다.

<a href="../uploads/concepts/k4-lens.svg"><img src="../uploads/concepts/k4-lens.svg" alt="층마다 93번 hidden state에서 바로 읽은 ld. SFT와 A1이 20층까지 비슷하다가 20–23층에서 갈린다"></a>

- ld = logit(Okay) − logit(To)입니다. 크면 답을 Okay로 시작하는 쪽입니다.
- SFT와 A1(학습 입력에서 질문만 뺀 모델)은 20층까지 비슷하게 0 아래에 있다가 **20–23층에서 갈립니다**(23층 뒤 28.2 대 8.0, 27층 뒤 14.5 대 2.9).
- 두 모델의 첫 토큰 점수가 벌어져 보이는 이 구간에 [21층 MLP](3b-mlp.html)가 들어갑니다. 원인을 찾으려면 [값을 바꿔 넣는 실험](4-activation-patching.html)도 필요합니다.
- 실제 예측에는 남은 층의 계산이 더 들어갑니다. 중간에 읽은 점수는 그 시점의 경향을 보는 어림값입니다.

## 14. 자주 받는 물음

| 물음 | 답 |
|---|---|
| hidden state와 residual stream은 다른 것인가 | 한 시점의 값을 hidden state라고 하고, 그 값에 층마다 출력이 더해지는 흐름을 residual stream이라고 부릅니다 |
| 층에서 층으로 정보를 옮기는 부품이 따로 있나 | 없습니다. 더하기로 이어질 뿐이고, 다음 층은 더해진 hidden state를 그대로 받습니다 |
| 위치 사이로 정보를 옮기는 부품은 | attention뿐입니다. embedding, RMSNorm, MLP, lm_head는 위치마다 따로 계산합니다 |
| norm이 578까지 커져도 되나 | attention과 MLP는 RMSNorm을 건 값을 받으므로 입력의 norm은 층마다 맞춰집니다. lm_head 앞에도 마지막 RMSNorm이 있습니다 |
| 위치 정보는 hidden state에 들어 있나 | Qwen2.5는 hidden state에 위치 embedding을 더하지 않고, attention 안에서 query와 key에 RoPE를 겁니다. 위치 embedding을 더하는 모델(GPT-2 등)도 있습니다 |
| CueUnbind는 이 그림의 어디를 고치나 | 9개 head의 o_proj(지시문 위치에서 읽어 온 값이 93번 등의 hidden state에 더해지는 길)와 21층 MLP의 뉴런 64개입니다([가중치 편집](6-weight-edit.html)) |

<details class="study-quiz"><summary>16층에 들어가는 7번 벡터는 어느 층의 출력일까요?</summary><p>15층 뒤의 값입니다. 16층 헤드 15가 93번에서 이를 읽어도 7번 벡터는 그대로 남습니다. 7번에 더해지는 값은 7번의 어텐션과 MLP가 따로 계산합니다.</p></details>

<details class="study-quiz"><summary>한 층이 벡터 두 개를 더하면 3,584차원이 7,168차원이 될까요?</summary><p>같은 자리끼리 더하므로 3,584차원입니다. 예를 들어 (3, 4)에 (−1, 2)를 더한 (2, 6)도 여전히 2차원입니다.</p></details>
