---
title: 다음 층으로 전달되는 내용만 바꿔도 같은 효과가 날까?
method_name: Value 단독 개입
date: 2026-12-22
project: QFFT
status: 진행 중
idea: 후보
idea_rank: 3
published: true
rank_reason: 168문항에서 Value의 교차항을 빼면 QF 정답은 88개에서 82개로, SF 정답은 84개에서 77개로 바뀌었다. MLP 전체와 구별해 확인할 경로다.
summary: 앞층 MLP 전체에 적용한 변화를 다음 층의 Value에만 전달했다. 같은 시점의 Query와 Key를 유지해 읽어 오는 내용이 정답과 비용에 미치는 영향을 비교한다.
method_examples:
  - title: 같은 24문항에서 개입 위치만 바꾸기
    kind: 실제 실험 예시
    problem: 첫 후속 24문항에서 QF-free 가중치로 계산한 두 분기의 변화를 사용했다.
    comparison: 교차항을 포함하고 6번 층 MLP 전체 또는 7번 층 Value에만 변화를 더했다.
    assessment: MLP 전체에서 정답 11개와 평균 5,186토큰, Value에서 정답 17개와 평균 5,393토큰이었다. 더 많이 계산한 효과를 분리해야 한다.
---

**문항 출처.** 자체 생성한 영어 문제로 평가한다. 개발은 직사각형 밭 24문항이다. 첫 후속 24문항은 안내소 지도·병 채우기·수조 물 혼합·창고 운송 각 6문항이며 이전 고정 문맥 검사에서 사용했다. [전체 분할과 재사용 범위](../research/qfft-reasoning-pathways.html#dataset) · [벤치마크와의 중복 검사](../research/qfft-reasoning-pathways.html#dedup)

## 어디에 더하는가?

[두 경로의 그림](../research/qfft-reasoning-pathways.html#route-figure)에서 오른쪽 경로만 사용한다. 6번 층의 원래 출력을 유지하고 변화량을 원래 정규화 분모와 7번 층 Value 행렬로 변환한다. 이렇게 얻은 값만 Value에 더한다. 해당 시점에서 읽을 위치의 비중은 같고 이후 토큰이 읽는 캐시는 달라질 수 있다.

## Value 안에서 교차항을 뺀 결과

화살표는 교차항 포함에서 제외로 바꾼 결과다. 각 비교는 같은 24문항을 사용했다.

| 문항 | 가중치 | 정답 | 평균 토큰 | 완결 |
|---|---|---:|---:|---:|
| 개발 | QF-free | 17 → 16 | 4,495 → 5,041 | 18 → 17 |
| 개발 | SF-free | 17 → 20 | 5,084 → 4,249 | 18 → 20 |
| 후속 첫 묶음 | QF-free | 17 → 12 | 5,393 → 5,741 | 18 → 12 |
| 후속 첫 묶음 | SF-free | 12 → 11 | 5,100 → 5,281 | 16 → 15 |

SF-free에서 교차항 제거로 정답 수가 늘고 출력이 짧아졌던 결과는 첫 후속 비교에서 이어지지 않았다. QF-free에서는 교차항을 유지한 Value 조건이 후속 24문항의 표준 SFT보다 8개 더 맞혔지만 평균 출력은 약 350토큰 길었다.

## 후속 168문항의 결과

교차항을 포함한 조건과 제외한 조건의 순서다. 첫 24문항도 누적치에 한 번씩 포함했다.

| 가중치 출처 | 정답 | 평균 토큰 | 완결 |
|---|---:|---:|---:|
| QF-free | 88 → 82 | 5,328 → 5,391 | 112 → 100 |
| SF-free | 84 → 77 | 5,255 → 5,293 | 109 → 106 |

[전체 11개 조건 비교](../research/qfft-reasoning-pathways.html#paired-results)에서 같은 문항의 MLP 직접 개입 결과와 비교할 수 있다.

## 다음 판정 기준

이전 두 실험의 저장 응답에 없던 72문항을 따로 보면 QF 가중치로 Value의 교차항을 유지했을 때 정답은 39개, 제외했을 때는 37개다. 원래 SFT는 39개를 맞혔다. MLP 전체에 개입할 때와 길이 변화가 같아지는지도 다른 학습과 생성 시드에서 확인한다.

[QFFT 연구 가능성 순위](../research/qfft-adaptive-reasoning.html#priorities) · [전체 실험 설계와 평가 범위](../research/qfft-reasoning-pathways.html#design)
