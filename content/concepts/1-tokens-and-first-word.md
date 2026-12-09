---
title: 1. 입력 토큰과 첫 토큰 위치
order: 1
summary: 모델에 들어가는 입력은 토큰의 줄이고, 모델은 입력의 마지막 토큰 위치에서 다음 토큰의 logit을 냅니다. 실제 입력 94토큰과 그 위치에서 나온 실제 확률로 봅니다.
---

이 쪽의 예는 모두 실제 값입니다. 모델은 Qwen2.5-7B-Instruct를 LIMO 자료로 학습한 SFT와 A1(학습 입력에서 질문만 뺀 모델)이고, 문항은 MATH500의 68번(Level 4, 정답 46)입니다. head heatmap에 쓴 25문항 가운데 하나라서, heatmap의 값과 같은 계산을 다시 해 값이 맞는 것을 확인했습니다.

## 입력은 토큰의 줄입니다

모델은 글을 **토큰**(단어나 단어 조각) 단위로 읽습니다. 이 모델의 사전에는 토큰이 152,064개 있습니다. 대화는 **template**(메시지를 나누는 정해진 틀)으로 묶어 넣습니다. 실제 입력 글은 이렇습니다.

```
<|im_start|>system
Please reason step by step, and put your final answer within \boxed{}.<|im_end|>
<|im_start|>user
For some value of $x,$ $0 < x < 180,$
\[\tan 53^\circ \tan 81^\circ \tan x^\circ = \tan 53^\circ + \tan 81^\circ + \tan x^\circ.\]Find $x.$<|im_end|>
<|im_start|>assistant
```

마지막 줄 `assistant` 뒤의 줄바꿈까지가 입력입니다. 토큰으로 나누면 94개입니다.

<a href="../uploads/concepts/k1-tokens.svg"><img src="../uploads/concepts/k1-tokens.svg" alt="입력 94토큰을 메시지별로 나눈 그림과, 93번 위치에서 두 모델이 낸 다음 토큰 확률 막대"></a>

| 위치 번호 | 토큰 | 메시지 |
|---|---|---|
| 0–2 | `<|im_start|>`, `system`, 줄바꿈 | system 메시지의 머리 |
| 3–17 | system 문장 15토큰. 3–8번 "Please reason step by step,"이 추론 지시문 | system 메시지 |
| 18–19 | `<|im_end|>`, 줄바꿈 | system 메시지의 끝 |
| 20–22 | `<|im_start|>`, `user`, 줄바꿈 | user 메시지의 머리 |
| 23–88 | 문제 글 66토큰 | user 메시지 |
| 89–90 | `<|im_end|>`, 줄바꿈 | user 메시지의 끝 |
| 91–93 | `<|im_start|>`, `assistant`, 줄바꿈 | assistant 메시지의 머리 |

- 그림의 `␣`는 띄어쓰기, `↵`는 줄바꿈입니다. "␣step"처럼 앞의 띄어쓰기가 토큰에 붙습니다.
- **93번이 입력의 마지막 토큰**입니다. 연구 글에서 "첫 토큰 위치"라고 부르는 곳이 여기입니다.

## 모델은 마지막 위치에서 다음 토큰의 logit을 냅니다

입력이 `assistant` 뒤 줄바꿈까지 들어가면, 모델은 93번 위치에서 **다음 토큰, 곧 답의 첫 토큰**에 대한 logit을 냅니다. 사전의 152,064개 토큰마다 값이 하나씩 나오고, 이 값을 **logit**(확률로 바꾸기 전의 값)이라고 합니다. softmax(logit마다 지수를 씌운 뒤 합이 1이 되게 나누는 계산)를 거치면 확률이 됩니다.

| 다음 토큰 | SFT 확률 | A1 확률 |
|---|---|---|
| Okay | 83.8% | 80.5% |
| Alright | 16.2% | 13.7% |
| To | 0.00004% | 4.6% |
| We | 0.005% 미만 | 0.7% |

| logit | SFT | A1 |
|---|---|---|
| logit(Okay) | 27.97 | 27.71 |
| logit(To) | 13.44 | 24.85 |
| ld = logit(Okay) − logit(To) | 14.54 | 2.86 |

- **Okay 확률 ÷ To 확률 = e^ld**입니다. SFT는 e^14.54 ≈ 206만 배, A1은 e^2.86 ≈ 17배(80.5% ÷ 4.6%)입니다.
- 이 문항에서 두 모델은 모두 Okay가 80%를 넘습니다. 크게 다른 것은 **To의 logit**(13.44 대 24.85)입니다. ld는 Okay와 To 둘만 견주는 값이라 이 차이를 크게 보여 줍니다.
- 그래서 ld는 "첫 토큰을 무엇으로 고르나"를 재는 값이고, 풀이 길이를 재는 값이 아닙니다. 길이는 답을 끝까지 생성해 tokens로 잽니다.

## 답은 이렇게 이어서 만들어집니다

1. 93번 위치의 확률로 토큰 하나를 뽑습니다(온도 0.6). 예를 들어 Okay가 뽑히면,
2. Okay를 입력 뒤에 붙여 94번 위치가 생기고, 그 위치에서 다시 다음 토큰의 logit을 냅니다.
3. 답이 끝날 때까지 되풀이합니다. 답의 tokens 수가 풀이 길이입니다.

head heatmap은 1번 단계, 곧 **생성을 시작하기 전 93번 위치 하나**에서만 쟀습니다.

이전 쪽: [0. 기초 용어 모음](0-basics.html), 다음 쪽: [2. residual stream](2-residual-stream.html)
