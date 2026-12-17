---
track: cueunbind
title: 토큰과 모델의 기초 용어
order: 0.5
question: 16층 헤드 15가 7번을 읽으면 숫자마다 무엇을 셀까요?
summary: 층과 헤드 번호는 계산을 맡은 부품을, 위치 번호는 입력 속 자리를, 차원은 벡터에 든 숫자의 개수를 가리킵니다.
---

## 실험 기록 한 줄 읽기

> 16층 헤드 15가 93번 위치에서 7번 ‘␣step’에 53%의 가중치를 줬습니다.

[문항 68의 입력](1-tokens-and-first-word.html)에서 실제로 관찰한 값입니다. 숫자 옆에 무엇을 세는지 적어 봅시다. **번호(index)는 0부터** 셉니다. 첫 번째가 0번이고, 마지막 번호에 1을 더하면 전체 개수가 됩니다.

| 숫자 | 무엇을 가리키나요? | 이 문장에서의 뜻 |
|---|---|---|
| 16층, 헤드 15 | 계산을 맡은 부품 | 0–27층 중 16번 층에 있는 28개 헤드 중 15번 |
| 93번 | 결과를 더할 자리 | 입력 94토큰 중 맨 끝 줄바꿈으로, 답을 시작할 때 쓰는 자리 |
| 7번 | 정보를 읽어 올 자리 | 지시문에서 두 번째로 나온 ‘␣step’ |
| 53% | 그 자리에서 읽어 온 값을 섞는 비율 | 93번에서 이 헤드가 읽는 모든 위치의 비율을 더하면 100% |

여기에 ‘3,584차원’이 나오면 **한 자리를 나타내는 숫자가 3,584개**라는 뜻입니다. [위치와 층을 그린 그림](2-residual-stream.html)에서 7번과 93번을 잇는 화살표를 찾으면 위 문장을 눈으로도 따라갈 수 있습니다.

## 벡터와 행렬을 손으로 계산하기

설명용으로 숫자 두 개만 써 볼까요? 벡터 (3, 4)는 2차원이고, 길이(norm)는 √(3² + 4²) = 5입니다. 여기에 (−1, 2)를 더하면 같은 자리끼리 계산해 (2, 6)이 됩니다. 숫자의 개수는 여전히 두 개입니다.

행렬의 크기는 **행 수 × 열 수**로 씁니다. 가로 한 줄이 행, 세로 한 줄이 열입니다. 아래 3 × 2 행렬에 (3, 4)를 넣으면 각 행에서 한 값씩, 모두 세 값이 나옵니다.

| 행 | 같은 자리끼리 곱하고 더한 값 |
|---|---|
| (1, 0) | 1 × 3 + 0 × 4 = 3 |
| (0, 1) | 0 × 3 + 1 × 4 = 4 |
| (1, −1) | 1 × 3 − 1 × 4 = −1 |

결과는 (3, 4, −1)입니다. [MLP](3b-mlp.html)에서도 같은 규칙으로 행과 열을 셉니다. 처음에는 여기까지 읽고, 아래 표는 낯선 용어가 나올 때 찾아보셔도 됩니다.

## 수와 계산

| <span style="white-space:nowrap">용어</span> | 뜻 | 예, 더 보기 |
|---|---|---|
| <span style="white-space:nowrap">벡터</span> | 숫자를 한 줄로 늘어놓은 것. 숫자의 개수를 차원이라고 함 | 한 위치의 hidden state는 3,584차원([잔차 연결](2-residual-stream.html)) |
| <span style="white-space:nowrap">norm</span> | 벡터의 길이. 숫자마다 제곱해 더한 값의 제곱근(L2 norm) | "18층 뒤 93번 hidden state의 norm 93.7"([잔차 연결](2-residual-stream.html)) |
| <span style="white-space:nowrap">방향(direction)</span> | norm을 1로 맞춘 벡터(unit vector). 길이는 빼고 어느 쪽을 가리키는지만 남김 | 21층 방향 d([가중치 편집](6-weight-edit.html)) |
| <span style="white-space:nowrap">행렬</span> | 숫자를 가로세로로 늘어놓은 표. "18,944 × 3,584"는 18,944행, 3,584열 | |
| <span style="white-space:nowrap">행렬 곱</span> | 벡터에 행렬을 곱하면 행마다 "그 행과 벡터를 원소끼리 곱해 더한 값"이 하나씩 나옴. 그래서 결과의 숫자 개수는 행의 수 | (18,944 × 3,584) 행렬 × 3,584차원 벡터 → 18,944차원([MLP](3b-mlp.html)) |
| <span style="white-space:nowrap">내적</span> | 두 벡터를 원소끼리 곱해 더한 값. 길이가 일정할 때 방향이 비슷할수록 큼 | attention score([어텐션 헤드](3-attention-head.html)) |
| <span style="white-space:nowrap">cos</span> | 코사인 유사도. 내적을 두 벡터 norm의 곱으로 나눈 값. 1이면 같은 방향, 0이면 서로 직각인 방향, −1이면 반대 방향 | [MLP](3b-mlp.html) 그림 |
| <span style="white-space:nowrap">subspace, projection</span> | subspace는 방향 여럿이 이루는 공간(그 방향들을 늘이고 더해 만들 수 있는 벡터 전체). projection은 벡터에서 어떤 방향이나 subspace에 놓인 부분만 떼어 내는 계산. "그 subspace를 지운다"는 projection한 부분을 빼는 것 | head 출력에서 지시문 subspace 지우기([가중치 편집](6-weight-edit.html)) |
| <span style="white-space:nowrap">SVD</span> | 행렬을 서로 직각인 방향들과 방향마다의 세기로 나누는 계산. 어떤 값들이 주로 놓인 방향을 찾을 때 씀 | [가중치 편집](6-weight-edit.html) |
| <span style="white-space:nowrap">softmax</span> | logit이나 attention score 여러 개를 0과 1 사이, 합이 1인 값으로 바꾸는 계산. 값 sᵢ마다 e의 sᵢ제곱을 구해 그 합으로 나눔. 값이 클수록 확률이 큼 | 다음 토큰 확률([입력과 첫 토큰](1-tokens-and-first-word.html)), attention weight([어텐션 헤드](3-attention-head.html)) |
| <span style="white-space:nowrap">logit</span> | softmax에 넣기 전의 값. 토큰마다 하나씩 있음. 두 토큰의 logit 차가 1 늘면 두 확률의 비가 e배(약 2.7배) 커짐 | ld = logit(Okay) − logit(To)([입력과 첫 토큰](1-tokens-and-first-word.html)) |
| <span style="white-space:nowrap">기하평균</span> | 양수 n개를 모두 곱한 뒤 n제곱근을 구한 값. 로그를 평균한 뒤 되돌린 것과 같음. 배수(몇 배인가)를 평균할 때 씀 | 길이 배수 r([판정 기준](7-judgment-rule.html)) |

## 모델의 부품

| <span style="white-space:nowrap">용어</span> | 뜻 | <span style="white-space:nowrap">더 보기</span> |
|---|---|---|
| <span style="white-space:nowrap">가중치(매개변수)</span> | 학습으로 정해지는 숫자. 이 모델은 약 76억 개 | [MLP](3b-mlp.html) 가중치 표 |
| <span style="white-space:nowrap">Transformer</span> | 같은 모양의 층을 여러 개 쌓은 모델 구조. 이 모델은 28층(0–27층) | [잔차 연결](2-residual-stream.html) |
| <span style="white-space:nowrap">토큰</span> | 입력 글을 나눈 조각. 단어 하나, 단어의 일부, 기호 하나 등 | [입력과 첫 토큰](1-tokens-and-first-word.html) |
| <span style="white-space:nowrap">사전, token id</span> | 토큰 목록과 그 안의 번호. 같은 토큰이 두 번 나오면 두 자리의 id는 같음 | [잔차 연결](2-residual-stream.html) 2절 |
| <span style="white-space:nowrap">위치</span> | 입력에서 몇 번째 토큰인가. 0부터 셈. 이 사이트의 예는 0–93번(94개) | [입력과 첫 토큰](1-tokens-and-first-word.html) |
| <span style="white-space:nowrap">embedding</span> | 토큰마다 3,584차원을 정해 둔 표에서 꺼낸 그 토큰의 행. 각 hidden state의 시작값 | [잔차 연결](2-residual-stream.html) 2절 |
| <span style="white-space:nowrap">층</span> | attention과 MLP 하나씩으로 된 묶음. 위치마다 hidden state를 받아 자기 출력을 더해 내보냄 | [잔차 연결](2-residual-stream.html) 5절, 9절 |
| <span style="white-space:nowrap">residual stream</span> | 위치마다 하나씩 있는 hidden state에 층마다 출력이 더해지며 이어지는 흐름. 층은 덮어쓰지 않고 더함(residual connection) | [잔차 연결](2-residual-stream.html) |
| <span style="white-space:nowrap">RMSNorm</span> | 벡터를 자기 RMS(원소 제곱 평균의 제곱근)로 나눠 norm을 맞춘 뒤 원소마다 학습된 값을 곱하는 계산. attention 앞, MLP 앞, 마지막 층 뒤에 있음 | [MLP](3b-mlp.html) |
| <span style="white-space:nowrap">attention</span> | 한 위치가 자기 자리와 앞 위치들의 정보를 읽어 오는 부품. 층마다 head 28개 | [어텐션 헤드](3-attention-head.html) |
| <span style="white-space:nowrap">attention head</span> | attention을 나눈 단위 하나. 각 위치에서 읽을 비율을 계산하고, 읽은 값을 변환해 그 위치의 hidden state에 더함. 모델 전체에 28 × 28 = 784개 | [어텐션 헤드](3-attention-head.html) |
| <span style="white-space:nowrap">query, key, value</span> | head 안의 세 계산. hidden state에 행렬을 곱해 128차원씩 만듦. query(찾는 쪽)와 key(찾아지는 쪽)의 내적이 어디를 볼지 정하고, value는 뽑힌 위치가 넘겨줄 값 | [어텐션 헤드](3-attention-head.html) 3–5절 |
| <span style="white-space:nowrap">attention weight</span> | head가 위치마다 얼마나 읽을지 정한 값(0–1, 합 1). "어디를 읽나"를 보여 줌 | [어텐션 헤드](3-attention-head.html), [잔차 연결](2-residual-stream.html) 6절, 10절 |
| <span style="white-space:nowrap">o_proj</span> | head 28개가 낸 z(128차원씩)를 이어 붙인 3,584차원을 hidden state에 더할 3,584차원으로 바꾸는 행렬(3,584 × 3,584). 열 128개씩이 head 하나에 대응 | [어텐션 헤드](3-attention-head.html) 7절, [가중치 편집](6-weight-edit.html) |
| <span style="white-space:nowrap">MLP</span> | 자기 hidden state만 보고 계산해 더하는 부품. 층마다 하나, 뉴런 18,944개 | [MLP](3b-mlp.html) |
| <span style="white-space:nowrap">뉴런</span> | MLP 안의 단위 하나. 입력 벡터가 자기 패턴과 얼마나 맞는지 숫자 하나로 재고, 그만큼 자기 열을 더함 | [MLP](3b-mlp.html) |
| <span style="white-space:nowrap">lm_head</span> | 마지막 벡터를 152,064개 logit으로 바꾸는 행렬. attention head와 다른 것 | [어텐션 헤드](3-attention-head.html) |

## 입력과 생성

| <span style="white-space:nowrap">용어</span> | 뜻 | <span style="white-space:nowrap">더 보기</span> |
|---|---|---|
| <span style="white-space:nowrap">채팅 형식</span> | 입력을 system 메시지, user 메시지, assistant 메시지로 나눈 틀. 모델은 assistant 메시지에 답을 씀 | [입력과 첫 토큰](1-tokens-and-first-word.html) |
| <span style="white-space:nowrap">시스템 프롬프트</span> | system 메시지의 글. 이 연구의 기본 입력은 "Please reason step by step, and put your final answer within \boxed{}." | [입력과 첫 토큰](1-tokens-and-first-word.html) |
| <span style="white-space:nowrap">생성</span> | 다음 토큰의 확률에서 하나를 뽑아 붙이고, 다시 다음 토큰을 고르는 일을 되풀이하는 것 | [입력과 첫 토큰](1-tokens-and-first-word.html) |
| <span style="white-space:nowrap">temperature</span> | 뽑기 전에 logit을 나누는 값. 작을수록 확률 높은 토큰이 더 자주 뽑힘. 이 연구는 0.6 | |
| <span style="white-space:nowrap">첫 토큰</span> | 답의 첫 토큰. Long-CoT는 주로 Okay로, 짧은 풀이는 주로 To로 시작함 | [입력과 첫 토큰](1-tokens-and-first-word.html) |
| <span style="white-space:nowrap">Long-CoT</span> | 길게 쓰는 풀이(long chain-of-thought). 중간에 "Wait"처럼 되짚는 말이 나오고 검산을 되풀이함 | [사슬 세기](8-chain-strength.html) |
| <span style="white-space:nowrap">Wait 비율</span> | 답 가운데 "Wait"가 나온 답의 비율. Long-CoT를 쓰는지 보는 보조 지표 | [사슬 세기](8-chain-strength.html) |

## 학습

| <span style="white-space:nowrap">용어</span> | 뜻 | <span style="white-space:nowrap">더 보기</span> |
|---|---|---|
| <span style="white-space:nowrap">학습</span> | 정답 토큰의 확률이 커지도록 가중치를 조금씩 바꾸는 것 | |
| <span style="white-space:nowrap">loss</span> | 정답 토큰에 준 확률의 −log를 평균한 값. 작을수록 정답 토큰을 잘 맞힘. "어떤 토큰의 loss를 뺀다"는 그 토큰은 맞히도록 학습하지 않는다는 뜻 | |
| <span style="white-space:nowrap">SFT(학습 방법)</span> | 이미 학습된 모델을 입력과 모범 답의 쌍으로 더 학습하는 것(지도 미세조정) | |
| <span style="white-space:nowrap">LIMO</span> | 어려운 수학 문제 817개와 그 Long-CoT로 된 공개 학습 자료. 이 연구에서 모델을 추가 학습할 때 사용 | |
| <span style="white-space:nowrap">표준 SFT(모델)</span> | 시스템 프롬프트, 질문, 답을 모두 넣고 답 전체에 loss를 준 모델. 이 글에서 다른 모델과 비교할 때 SFT라고 줄여 씀 | [모델 비교](5-model-diffing.html) |
| <span style="white-space:nowrap">QFFT</span> | 질문을 빼고 답만 넣어 학습하는 방법(Question-Free Fine-Tuning). 쉬운 문제는 짧게, 어려운 문제는 길게 품 | |
| <span style="white-space:nowrap">A1, A2</span> | SFT에서 학습 요소를 뺀 모델. A1은 학습 때 질문 내용만 뺌. A2는 여기에 더해 답의 첫 토큰도 채점에서 제외함 | [모델 비교](5-model-diffing.html) |
| <span style="white-space:nowrap">seed</span> | 학습이나 생성의 무작위 순서를 정하는 번호. "다른 seed로 다시 학습"은 설정은 같고 무작위만 다르게 학습한 것 | [모델 비교](5-model-diffing.html) |
| <span style="white-space:nowrap">KL</span> | 두 확률 분포가 얼마나 다른지 재는 값. 같으면 0 | [헤드 선택](9-head-selection.html) |

## 평가

| <span style="white-space:nowrap">용어</span> | 뜻 | <span style="white-space:nowrap">더 보기</span> |
|---|---|---|
| <span style="white-space:nowrap">벤치마크</span> | 평가용 문항 묶음. GSM8K(초등 수준 문장제), MATH500(고등 경시 수준 500문항, Level 1–5), AIME24, AIME25(미국 수학 경시, 해마다 30문항), AMC(미국 수학 경시), Minerva(대학 수준 과학 계산 문제) | [판정 기준](7-judgment-rule.html) |
| <span style="white-space:nowrap">ACC</span> | 맞힌 비율 | [판정 기준](7-judgment-rule.html) |
| <span style="white-space:nowrap">Tokens</span> | 답의 토큰 수. 풀이 길이 | [판정 기준](7-judgment-rule.html) |
| <span style="white-space:nowrap">%p</span> | 퍼센트끼리의 차. 80%에서 81%로 오르면 +1%p | |
| <span style="white-space:nowrap">95% CI</span> | 새 표본으로 실험을 되풀이해 같은 방법으로 구간을 만들면 그 가운데 95%가 참값을 담도록 만든 구간. 이 연구는 문항을 다시 뽑아 계산을 되풀이하는 bootstrap으로 구함 | [판정 기준](7-judgment-rule.html) |
| <span style="white-space:nowrap">판정 불가</span> | 구간이 넓어 미리 정한 기준을 통과했는지 떨어졌는지 말할 수 없는 경우 | [판정 기준](7-judgment-rule.html) |

## 모델 안을 보는 방법

| <span style="white-space:nowrap">용어</span> | 뜻 | <span style="white-space:nowrap">더 보기</span> |
|---|---|---|
| <span style="white-space:nowrap">logit lens</span> | 중간 층 뒤의 벡터에 마지막 RMSNorm과 lm_head를 적용해, 그 층까지의 계산이 어느 토큰 쪽인지 보는 방법 | [잔차 연결](2-residual-stream.html) 13절 |
| <span style="white-space:nowrap">activation patching</span> | 한 모델의 부품 하나가 쓴 값을 다른 모델의 값으로 바꿔 넣고 출력이 얼마나 바뀌는지 재는 방법 | [활성값 교체](4-activation-patching.html) |
| <span style="white-space:nowrap">model diffing</span> | 학습한 모델끼리 가중치나 내부 값을 직접 견주는 방법 | [모델 비교](5-model-diffing.html) |
| <span style="white-space:nowrap">steering vector</span> | 생성할 때 벡터에 어떤 방향을 더해 행동을 바꾸는 방법. 가중치는 그대로 둠 | [가중치 편집](6-weight-edit.html) |
| <span style="white-space:nowrap">가중치 고치기</span> | 다시 학습하지 않고 가중치 일부를 계산으로 바꾸는 것 | [가중치 편집](6-weight-edit.html) |

<details class="study-quiz"><summary>5번과 7번에 같은 ‘␣step’이 나오면 token id도 두 개일까요?</summary><p>두 자리의 token id는 같습니다. 사전에서 같은 항목을 찾기 때문입니다. 이 입력에서 나타난 순서를 기록하는 위치 번호는 5와 7로 다릅니다.</p></details>

<details class="study-quiz"><summary>행이 세 개이고 열이 두 개인 행렬에 숫자 두 개를 넣으면 몇 개가 나올까요?</summary><p>세 개입니다. 각 행과 입력의 내적에서 숫자가 하나씩 나옵니다. 앞의 예에서는 3, 4, −1입니다.</p></details>
