---
title: 교차항을 빼면 왜 학습 조건에 따라 효과가 달라질까?
method_name: MLP 교차항 분리
date: 2026-12-22
project: QFFT
status: 진행 중
idea: 후보
idea_rank: 2
published: true
rank_reason: 168문항에서 MLP 교차항을 빼면 정답 수가 QF에서 74개에서 86개로, SF에서 81개에서 82개로 바뀌었다. SFT 대비 효율 개선은 미확인이다.
summary: 풀이 도중 모델은 숫자 두 묶음을 만들고 같은 칸끼리 곱한다. 그 두 묶음이 함께 바뀌어서 생긴 부분만 빼면, 더 짧게 풀면서도 필요한 계산을 마칠 수 있을까? 같은 모델이 같은 문제에 답한 과정을 비교했다.
method_examples:
  - title: 안내소 P는 지도를 몇 장 받았을까?
    kind: 실제 실험 예시
    problem: 자체 생성한 영어 문항의 번역이다. T는 19장씩 든 상자 26개를 받았다. Y는 T보다 35장 더, P는 Y보다 28장 덜 받았다. W는 P보다 50장 덜 받았다. 구할 값은 P의 지도 수다.
    comparison: 정답은 26 × 19 + 35 − 28 = 501장이다. 같은 모델에 QF-free 가중치를 적용하고, 두 변화량의 곱을 포함할 때와 뺄 때를 비교했다.
    assessment: 포함하면 7,236토큰을 써서 491장으로 틀렸다. 빼면 2,137토큰으로 501장을 맞혔다. 첫 후속 24문항에서 선택한 사례이며 질문은 한국어로 옮겼다.
---

<div class="qp-note"><strong>QFFT · 모델 내부 실험</strong><a href="../research/qfft-adaptive-reasoning.html#priorities">연구 가능성 순위로 돌아가기</a></div>

<nav class="qp-nav" aria-label="실험 설명 목차"><a href="#gate-guide">지도 문제로 배우는 8단계</a><a href="#dataset">문항 출처와 중복</a><a href="#branches">Gate와 Up</a><a href="#weights">추출 위치</a><a href="#try">직접 계산</a><a href="#map-case">지도 문제</a><a href="#reverse">반대 사례</a><a href="#evidence">전체 결과</a></nav>

<section id="gate-guide" aria-labelledby="gate-guide-title">
<link rel="stylesheet" href="../static/qfft-gate-guide.css">
<h2 id="gate-guide-title">지도 문제로 따라가는 MLP 실험</h2>
<div class="gg-controls" hidden>
<button type="button" data-move="-1" aria-label="이전 장">이전</button>
<select aria-label="설명할 단계 선택"></select>
<button type="button" data-move="1" aria-label="다음 장">다음</button>
<button type="button" class="gg-all" aria-pressed="false">모두 보기</button>
</div>
<div class="gg-status" role="status"></div>
<article data-name="연구 질문">
<h3>같은 지문에서 물어보는 곳만 바꾸면?</h3>
<p>T는 지도 19장씩 든 상자 26개를 받았다. Y는 T보다 35장 더, P는 Y보다 28장 덜 받았다. W는 P보다 50장 덜 받았다. 어디까지 계산해야 할까?</p>
<div class="gg-trace">
<div><b>T를 물으면</b><span>26 × 19</span><strong>494장</strong></div>
<div><b>Y를 물으면</b><span>494 + 35</span><strong>529장</strong></div>
<div class="gg-focus"><b>P를 물으면</b><span>529 − 28</span><strong>501장</strong></div>
</div>
<p>목표가 T라면 첫 줄에서 멈춰도 된다. P를 묻는다면 세 번째 줄까지 계산하면 되고 W의 정보는 쓰지 않아도 된다.</p>
<p class="gg-point">모든 문제에 같은 조작을 해도 간단한 질문은 짧게 풀고, 계산이 더 필요한 질문은 끝까지 맞힐 수 있을까?</p>
<a href="#item-design">영어 원문에서 한 토큰만 바꾼 방법 보기</a>
</article>
<article data-name="학습과 추론">
<h3>누가 지도를 세고, 누가 가중치를 제공할까?</h3>
<p>긴 풀이를 학습한 <strong>표준 SFT 모델</strong>이 답을 쓴다. 시스템 지시와 “P는 지도를 몇 장 받았나?”라는 질문을 모두 넣는다. 아래 두 모델은 학습할 때 본 입력이 달랐다.</p>
<div class="gg-pair">
<div><b>QF-free의 학습</b><div class="gg-sample"><span>시스템 지시</span><del>질문</del></div><span>질문을 빼고 풀이를 학습했다.</span></div>
<div><b>SF-free의 학습</b><div class="gg-sample"><del>시스템 지시</del><span>질문</span></div><span>시스템 지시를 빼고 풀이를 학습했다.</span></div>
</div>
<p>F는 답의 첫 글자 조각인 첫 응답 토큰이다. 두 모델 모두 이 토큰을 맞히는 데는 점수를 매기지 않았다. 이후 풀이를 학습할 때는 첫 토큰도 읽을 수 있었다.</p>
<p class="gg-point">한 번에 한 모델에서 두 계산에 쓰는 가중치만 가져온다. 이 두 계산의 이름이 Gate와 Up이다. 제공 모델의 풀이와 정답은 가져오지 않는다.</p>
<a href="#weights">학습 조건과 추론 입력의 차이 보기</a>
</article>
<article data-name="추출 위치">
<h3>풀이 도중 어느 값을 읽을까?</h3>
<p>표준 SFT가 다음 토큰을 고를 때마다 각 층에서 두 가지 일이 일어난다. 어텐션은 앞에서 필요한 정보를 읽고, MLP는 그 정보를 바탕으로 새 값을 계산한다.</p>
<div class="gg-track">
<div><b>6번 층 어텐션</b><span>지문과 지금까지 쓴 풀이의 정보를 모은다.</span></div>
<div class="gg-focus"><b>6번 층 MLP 입력 x</b><span>모은 정보를 기존 상태에 더한 뒤 크기를 정규화한 숫자 3,584개를 읽는다.</span></div>
<div><b>6번 층 MLP 출력</b><span>이 자리에 보정값을 더한다. 이후 층을 거쳐 다음 토큰의 확률이 달라질 수 있다.</span></div>
</div>
<p class="gg-point">0부터 센 6번 층에서 Gate와 Up 가중치를 미리 가져온다. 매번 새로 읽은 x에 표준 SFT와 제공 모델의 가중치를 각각 적용한다.</p>
<a href="#edit-map">모델 안에서 읽는 곳과 바꾸는 곳 보기</a>
</article>
<article data-name="Gate와 Up">
<h3>같은 입력 x가 왜 두 갈래로 나뉠까?</h3>
<p>MLP는 한 갈래에서 값을 만들고, 다른 갈래에서 그 값에 곱할 계수를 만든다. 표준 SFT의 18,944칸 중 한 칸을 설명용 숫자로 나타냈다.</p>
<div class="gg-fork">
<div>입력 x 하나</div>
<div class="gg-pair">
<div><b>Gate가 만든 계수</b><strong>2</strong><span>가중치로 계산한 뒤 SiLU 함수를 거친다.</span></div>
<div><b>Up이 만든 값</b><strong>3</strong><span>별도 가중치로 입력을 더 많은 칸에 펼친다.</span></div>
</div>
<div>같은 칸끼리 곱한다 <strong>2 × 3 = 6</strong></div>
</div>
<p class="gg-point">Gate가 0이면 이 칸의 값은 사라지고 2이면 두 배가 된다. 음수도 가능하다. 어느 계수도 풀이의 토큰 수를 직접 지정하지 않는다.</p>
<a href="#token-map">여러 칸의 곱과 Down 연산 보기</a>
</article>
<article data-name="교차항 계산">
<h3>둘을 따로 바꾼 효과를 더하면 왜 13일까?</h3>
<p>같은 x에 QF-free의 가중치를 썼더니 Gate가 2에서 3으로, Up이 3에서 5로 바뀌었다고 가정하자. 첫 줄의 6을 기준으로 변화량을 계산한다.</p>
<div class="gg-trace">
<div><b>표준 SFT</b><span>2 × 3 = 6</span><strong>기준</strong></div>
<div><b>Gate만 교체</b><span>3 × 3 = 9</span><strong>+3</strong></div>
<div><b>Up만 교체</b><span>2 × 5 = 10</span><strong>+4</strong></div>
<div class="gg-focus"><b>둘 다 교체</b><span>3 × 5 = 15</span><strong>+9</strong></div>
</div>
<p>두 변화량을 따로 더하면 6 + 3 + 4 = <b>13</b>이다. 두 가중치를 함께 써서 곱하면 <b>15</b>가 된다. 남는 2는 Gate의 증가분 1과 Up의 증가분 2가 서로 곱해져 생겼다.</p>
<p class="gg-point">교차항 = (3 − 2) × (5 − 3) = 2</p>
<a href="#try">다섯 조건을 직접 눌러 계산하기</a>
</article>
<article data-name="출력 보정">
<h3>MLP 출력에는 어떤 변화량을 더할까?</h3>
<p>표준 SFT에는 이미 기준값 6이 반영돼 있다. 두 조건 모두 <strong>기준에서 얼마나 바뀌었는지</strong>만 계산해 더한다.</p>
<div class="gg-pair">
<div><b>교차항 포함</b><strong>15 − 6 = 9</strong><span>Gate 효과 3, Up 효과 4와 교차항 2를 모두 남긴다.</span></div>
<div><b>교차항 제외</b><strong>13 − 6 = 7</strong><span>Gate 효과 3과 Up 효과 4를 남기고 교차항 2만 뺀다.</span></div>
</div>
<p>실제로는 18,944칸의 변화량을 표준 SFT의 <b>Down</b> 가중치로 섞어 3,584개로 줄인 뒤 원래 MLP 출력에 더한다. 이 과정을 SF-free 가중치로도 반복한다.</p>
<p class="gg-point">교차항은 칸마다 크기와 부호가 다르다. 어떤 칸에서는 빼면 값이 커진다. 풀이가 짧아질지는 생성 결과를 봐야 안다.</p>
<a href="#replay">이 문제에서 실제로 다시 계산한 첫 칸의 값 보기</a>
</article>
<article data-name="개입 시점">
<h3>보정을 시작하자마자 답이 바뀔까?</h3>
<p>다시 지도 문제를 보자. QF-free 가중치를 쓴 두 실행에서 첫 97개 응답 토큰과 난수열을 맞췄다. 이제 교차항 포함 여부만 다르게 설정한다.</p>
<div class="gg-track">
<div><b>97번째 토큰을 읽을 때</b><span>6번 층에서 첫 보정을 한다. 98번째 토큰부터 다른 선택을 할 수 있다.</span></div>
<div class="gg-focus"><b>164번째 토큰을 쓸 때</b><span>이 문제에서 실제로 처음 다른 토큰을 골랐다. 이후에는 각자 쓴 풀이를 읽고 다음 토큰을 고른다.</span></div>
<div><b>609번째 토큰을 쓴 뒤</b><span>최대 512회의 보정이 끝난다. 이미 쓴 문장과 모델이 저장한 내부 정보는 그대로 남는다.</span></div>
</div>
<p class="gg-point">164번째는 두 문장이 갈라진 위치다. 어떤 계산이 정답을 바꿨는지 확인하려면 그 지점 전후를 따로 검증해야 한다.</p>
<a href="#time-map">토큰별 개입 시점과 최종 답 보기</a>
</article>
<article data-name="결과 해석">
<h3>같은 지도 문제에서 왜 두 결과가 나올까?</h3>
<p>정답은 501장이다. 각 열에서 위아래를 비교하면 같은 가중치로 계산한 교차항을 뺐을 때 달라진 결과가 보인다.</p>
<div class="gg-trace gg-results">
<div><b>가중치</b><b>QF-free</b><b>SF-free</b></div>
<div><b>포함</b><span>491장<small>7,236토큰</small></span><span>501장<small>1,446토큰</small></span></div>
<div class="gg-focus"><b>제외</b><span>501장<small>2,137토큰</small></span><span>501장<small>1,625토큰</small></span></div>
</div>
<p>QF-free에서는 정답을 회복하고 5,099토큰을 아꼈다. SF-free에서는 두 번 다 맞혔고 179토큰을 더 썼다. 가중치가 다르면 같은 x에서도 두 변화량의 곱이 달라질 수 있다.</p>
<p class="gg-point">이 한 문제로 학습 조건이 원인이라고 단정하기 어렵다. 다른 상황에서도 차이가 반복되는지, 짧게 끝낸 대신 정답을 놓친 문제는 몇 개인지 확인해야 한다.</p>
<a href="#reverse">정답을 놓친 사례 보기</a> <a href="#evidence">전체 문항 결과 보기</a>
</article>
</section>

<script>
(() => {
  const guide = document.getElementById('gate-guide');
  const controls = guide.querySelector('.gg-controls');
  const pages = Array.from(guide.querySelectorAll('article'));
  const status = guide.querySelector('.gg-status');
  const selector = controls.querySelector('select');
  const all = controls.querySelector('.gg-all');
  const prev = controls.querySelector('[data-move="-1"]');
  const next = controls.querySelector('[data-move="1"]');
  let current = 0;
  pages.forEach((page, i) => selector.add(new Option((i + 1) + ' / ' + pages.length + '  ' + page.dataset.name, i)));
  function show(i, expanded = false) {
    current = Math.max(0, Math.min(pages.length - 1, i));
    pages.forEach((page, j) => page.hidden = !expanded && j !== current);
    selector.selectedIndex = current;
    all.setAttribute('aria-pressed', String(expanded));
    all.textContent = expanded ? '한 장씩' : '모두 보기';
    prev.disabled = expanded || current === 0;
    next.disabled = expanded || current === pages.length - 1;
    status.textContent = expanded ? '전체 설명을 펼쳤습니다.' : selector.selectedOptions[0].text + '. ' + pages[current].querySelector('h3').textContent;
  }
  prev.addEventListener('click', () => show(current - 1));
  next.addEventListener('click', () => show(current + 1));
  selector.addEventListener('change', () => show(selector.selectedIndex));
  all.addEventListener('click', () => show(current, all.getAttribute('aria-pressed') !== 'true'));
  show(0);
  controls.hidden = false;
})();
</script>

<h2 id="dataset">어떤 문항으로 실험하나?</h2>

**연구팀이 규칙으로 만든 영어 문제**를 사용한다. 같은 상황에서 목표만 바꾸면 문장이 길어져서 풀이도 길어진 것인지, 실제로 더 계산할 정보가 생긴 것인지 구별하기 쉽다. 벤치마크 질문은 이 실험에서 중복을 검사하는 데만 썼다.

| 용도 | 상황 × 질문 | 사용한 유형 |
|---|---:|---|
| 위치 탐색과 보정 | 96 × 3 = 288 | 셔틀 환승, 회전 다이얼, 스튜디오 요금 각 96문항 |
| 개발 점검 | 8 × 3 = 24 | 직사각형 밭의 넓이와 변 길이 |
| 후속 평가 | 56 × 3 = 168 | 안내소 지도, 병 채우기, 수조 물 혼합, 창고 운송 각 42문항 |

세 묶음 사이에는 같은 상황과 같은 문제 유형이 없다. 288문항은 위치 탐색과 문항 차이 보호에 쓰는 보정 자료다. 교차항은 매번 현재 풀이의 내부 값에서 계산한다. 첫 후속 24문항은 후속 평가 168문항에 포함되며 네 유형에서 6개씩 뽑았다.

<figure class="qd-fig" id="item-design">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-22-pathways/dataset.svg" target="_blank" rel="noopener" aria-label="같은 지문에서 T, Y, P만 바꾼 지도 문제 세 개와 후속 168문항의 사용 이력. 고정 문맥 검사 중복 72개, 다른 생성 기록 중복 24개, 두 기록에 없던 72개. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-22-pathways/dataset.svg" width="760" height="483" alt="같은 지문에서 T, Y, P만 바꾼 지도 문제 세 개와 후속 168문항의 사용 이력. 고정 문맥 검사 중복 72개, 다른 생성 기록 중복 24개, 두 기록에 없던 72개."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-22-pathways/dataset.svg" width="760" height="483" alt=""></span></a>
<figcaption><strong>문항 구성과 재사용 범위.</strong> 왼쪽은 첫 후속 평가의 영어 문항을 한국어로 줄여 쓴 예다. 오른쪽은 외부 벤치마크와의 중복 검사와 별도로, 우리 연구의 이전 응답 파일에서 같은 질문을 찾은 결과다. <a href="../uploads/qfft/figures/2026-12-22-pathways/dataset.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

**벤치마크·학습 자료와의 대조.** GSM8K, MATH, AIME, AMC, Minerva, GPQA, Omni-MATH, ProcessBench, LIMO, 공개 s1K-1.1 등을 모은 고유 질문 27,811개와 비교했다. 이번 480문항에서 정규화한 질문 전체, 숫자를 가린 질문 전체, 연속 8개 단어·숫자 일치는 각각 0건이었다. 표현이 다른 동형 문제나 사전학습 자료 중복까지 배제할 수는 없다.

**이전 실험과의 대조.** 첫 후속 24문항에는 고정 문맥 검사에서 이미 사용한 문제만 들어 있다. 후속 168문항 중 이전 두 실험의 저장 응답에 없던 **72문항**은 따로 집계한다. 이들도 기존 네 유형의 생성 규칙을 공유한다.

[생성 시드와 문항 선택 기준](../research/qfft-reasoning-pathways.html#dataset) · [대조 자료별 건수와 유사도 검사](../research/qfft-reasoning-pathways.html#dedup) · [기존 MATH 평가의 중복 이력](../research/qfft-adaptive-reasoning.html#math-overlap)

<h2 id="branches">1. Gate와 Up은 무엇을 할까?</h2>

모델이 지도 문제를 풀면서 다음 토큰을 쓰려 한다고 하자. 토큰은 모델이 한 번에 고르는 글자나 단어 조각이다. 먼저 **어텐션**이 질문과 지금까지 쓴 풀이에서 정보를 읽어 온다. 이어서 **MLP**가 그때의 정보를 숫자로 받아 새 값을 계산한다. 그림의 6번 층은 0부터 세었을 때 일곱 번째 층이다.

<figure class="qd-fig" id="token-map">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-22-pathways/channels.svg" target="_blank" rel="noopener" aria-label="표준 SFT가 현재 토큰을 읽은 상태를 두 갈래에 넣는다. Gate의 계수 2, 0, 0.5를 Up의 값 3, 4, −8에 차례로 곱해 6, 0, −4를 얻는다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-22-pathways/channels.svg" width="760" height="460" alt="표준 SFT가 현재 토큰을 읽은 상태를 두 갈래에 넣는다. Gate의 계수 2, 0, 0.5를 Up의 값 3, 4, −8에 차례로 곱해 6, 0, −4를 얻는다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-22-pathways/channels.svg" width="760" height="460" alt=""></span></a>
<figcaption><strong>그림 1. 한 토큰에서 일어나는 일.</strong> 왼쪽은 모델 내부 위치, 오른쪽은 설명용 숫자다. 실제 모델에서는 같은 위치의 값 18,944쌍을 곱한다. <a href="../uploads/qfft/figures/2026-12-22-pathways/channels.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

- **Up은 곱해질 값을 만든다.** 입력 하나에 여러 가중치를 곱하고 더해서 3,584개 숫자를 18,944개로 펼친다. 예시의 첫 칸은 3이다. Up이라는 이름은 숫자의 **개수**가 늘어난다는 뜻이다.
- **Gate는 각 값에 곱할 계수를 만든다.** 같은 입력을 별도 가중치로 계산한 뒤 SiLU라는 함수를 통과시킨다. 첫 칸은 2이므로 3이 6이 된다. 둘째 칸은 0이어서 4가 사라진다. 계수는 음수이거나 1보다 클 수도 있다.
- **Down은 곱한 결과를 다시 섞는다.** 18,944개 곱을 가중치로 합쳐 3,584개 숫자로 되돌린다. 모델은 이 출력을 앞서 계산한 상태에 더하고 다음 층으로 보낸다.

여기서 Gate는 각 칸의 크기와 부호를 조절한다. 어떤 칸이 검산을 담당하는지, 또는 몇 토큰을 쓸지 직접 정하는지는 이 연산만으로 알 수 없다.

<h2 id="weights">2. 어디서 무엇을 가져와 어디에 넣을까?</h2>

**답을 쓰는 모델은 항상 같은 표준 미세조정 모델(LIMO-SFT)이다.** 비교에 쓰는 두 모델은 학습할 때 본 입력이 다르다. QF-free는 질문을, SF-free는 시스템 지시를 뺐다. 둘 다 첫 응답 토큰은 뒤의 풀이를 위한 문맥으로 남기고 그 토큰 자체를 맞히는 손실만 제외했다. 이 실험의 추론 입력에는 시스템 지시와 질문이 모두 들어간다.

<figure class="qd-fig" id="edit-map">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-22-pathways/exchange.svg" target="_blank" rel="noopener" aria-label="SFT의 입력 하나에 두 모델의 Gate, Up 행렬을 각각 적용한다. 변화량의 곱만 포함하거나 제외한 값을 SFT의 Down으로 변환해 6번 층 MLP 출력에 더한다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-22-pathways/exchange.svg" width="760" height="466" alt="SFT의 입력 하나에 두 모델의 Gate, Up 행렬을 각각 적용한다. 변화량의 곱만 포함하거나 제외한 값을 SFT의 Down으로 변환해 6번 층 MLP 출력에 더한다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-22-pathways/exchange.svg" width="760" height="466" alt=""></span></a>
<figcaption><strong>그림 2. 가져오는 값과 바꾸는 자리.</strong> 아래첨자 0은 표준 SFT, 1은 가중치를 제공한 모델을 가리킨다. Δ는 두 값의 차이이고 ×는 같은 칸끼리 곱한다는 뜻이다. <a href="../uploads/qfft/figures/2026-12-22-pathways/exchange.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

1. **실행 전에 가져올 것**은 QF-free 또는 SF-free 한 모델의 6번 층 Gate와 Up 가중치 행렬 두 개다. 한 번에 한 모델씩 시험한다.
2. **매 토큰에서 읽을 것**은 표준 SFT가 지금까지 쓴 풀이를 반영한 6번 층 MLP 입력 x다. 그 x에 SFT의 두 행렬과 제공 모델의 두 행렬을 각각 적용해 Gate와 Up이 얼마나 달라졌는지 구한다.
3. **바꿀 것**은 그 순간 SFT의 6번 층 MLP가 내보내는 값이다. 변화량을 SFT의 원래 Down 행렬로 변환해 출력에 더한다. 그 뒤에는 SFT가 다시 다음 토큰을 고른다.

기존 CueUnbind는 21번 층의 뉴런 64개와 어텐션 헤드의 가중치를 편집했다. 이번에는 6번 층의 18,944개 좌표 전부에서 두 분기의 결합 효과를 계산한다. 개입은 생성 중에만 적용하며 모델 파일은 그대로 둔다.

<details class="qp-details"><summary>6번 층을 고른 근거와 코드에서 확인할 위치</summary><p>28개 층 사이의 경계 27곳에서 다음 층의 Query·Key·Value를 비교했다. 81개 조합 중 6번 층 MLP와 7번 층 Value의 연결이 후보 선별과 재검사를 통과했다. 인접 층에서도 비슷한 신호가 있어 비교용으로 4번 층을 따로 시험하도록 설계했다. <a href="../research/qfft-reasoning-pathways.html#paths">후보 선별 방법</a></p><p>가중치 이름은 <code>gate_proj.weight</code>와 <code>up_proj.weight</code>다. 각 행렬은 18,944행 × 3,584열이다. <code>down_proj.weight</code>는 SFT의 3,584행 × 18,944열 행렬을 고정한다. 이 글에서는 MLP 전체에 개입한다. <a href="2026-12-22-b-value-transmission.html">7번 층 Value만 바꾸는 실험</a>은 별도 조건이다.</p></details>

<h2 id="try">3. 교차항만 뺀다는 뜻을 계산해 보자</h2>

**설명용 예시**로 한 칸만 살펴보자. Gate가 2에서 3으로, Up이 3에서 5로 변했다. 처음 값은 2 × 3 = 6이다. 아래에서 ‘Gate만’과 ‘Up만’을 눌러 본 뒤 ‘교차항 제외’와 ‘교차항 포함’을 비교할 수 있다.

<fieldset class="qp-calc"><legend>계산 예제 · 성분 하나만 남긴 가상 입력</legend><p>Gate는 2에서 3으로, Up은 3에서 5로 바꾼다. 아래 다섯 조건을 선택해 보자.</p>
<input type="radio" id="qp-base" name="qp-op"><label for="qp-base">기준</label>
<input type="radio" id="qp-gate" name="qp-op"><label for="qp-gate">Gate만</label>
<input type="radio" id="qp-up" name="qp-op"><label for="qp-up">Up만</label>
<input type="radio" id="qp-add" name="qp-op"><label for="qp-add">교차항 제외</label>
<input type="radio" id="qp-both" name="qp-op" checked><label for="qp-both">교차항 포함</label>
<div class="qd-area" aria-hidden="true"><span></span><span>Up 3</span><span>변화 +2</span><span>Gate<br>2</span><div class="qd-fixed">기준<b>6</b></div><div class="qd-up">Up 효과<b>4</b></div><span>변화<br>+1</span><div class="qd-gate">Gate 효과<b>3</b></div><div class="qd-cross">교차항<b>2</b></div></div>
<small class="qd-legend">가로는 Up, 세로는 Gate다. 선택한 조건에 포함된 영역의 넓이를 더한다.</small>
<div class="qp-output" aria-live="polite"><div class="qp-base"><b>2 × 3 = 6</b><span>원래 연산의 출력은 6이다.</span></div><div class="qp-gate"><b>3 × 3 = 9</b><span>Gate만 바꾸면 기준보다 3 커진다.</span></div><div class="qp-up"><b>2 × 5 = 10</b><span>Up만 바꾸면 기준보다 4 커진다.</span></div><div class="qp-add"><b>6 + 3 + 4 = 13</b><span>기준에 각 분기가 따로 만든 변화량만 더했다.</span></div><div class="qp-both"><b>3 × 5 = 15</b><span>따로 바꾼 효과의 합 13보다 2 크다. 이 2가 교차항이다.</span></div></div></fieldset>

Gate만 바꿔서 늘어난 값은 9 − 6 = **3**, Up만 바꿔서 늘어난 값은 10 − 6 = **4**다. 둘을 더하면 6 + 3 + 4 = **13**이다. 그런데 동시에 바꿔서 곱하면 3 × 5 = **15**다. 나머지 **2**가 두 변화량을 곱한 **교차항**이다.

<div class="qp-eq"><strong>교차항 = (3 − 2) × (5 − 3) = 2</strong><small>교차항을 빼도 Gate가 바뀐 부분과 Up이 바뀐 부분은 각각 남아 있다.</small></div>

교차항을 빼면 항상 숫자가 작아질까? Gate가 2에서 3으로 오르지만 Up이 3에서 1로 내리면 교차항은 1 × (−2) = −2다. 이때는 3에서 −2를 빼서 **5로 커진다**. 실제 모델에서는 양수와 음수가 섞이고 Down에서 다시 합쳐진다. 그래서 풀이 길이가 어느 쪽으로 변할지는 실제로 생성해 봐야 한다.

<details class="qp-details"><summary>벡터 식과 실제 코드의 다섯 조건</summary><p>g = SiLU(W<sub>Gate</sub>x), u = W<sub>Up</sub>x로 두고, SFT의 출력을 g₀, u₀, 제공 가중치로 계산한 출력을 g₁, u₁이라 한다. 각 좌표에서 Δg = g₁ − g₀, Δu = u₁ − u₀이다. ⊙는 같은 좌표끼리 곱하는 연산이다.</p><p>기준 곱은 g₀ ⊙ u₀이고 Gate만 바꾼 효과 G = Δg ⊙ u₀, Up만 바꾼 효과 U = g₀ ⊙ Δu, 교차항 I = Δg ⊙ Δu다. SFT의 원래 MLP 출력에 아래 보정량을 더한다. D는 SFT의 Down 행렬이다.</p><ul><li><code>base</code>는 그대로 둔다.</li><li><code>gate</code>는 D(G), <code>up</code>은 D(U)를 더한다.</li><li><code>both</code>는 D(G + U + I)를 더한다.</li><li><code>main</code>은 D(G + U)를 더한다.</li></ul><p>코드는 전체 변화량에서 D(I)를 빼서 마지막 조건을 얻는다. 같은 x에서 한 번 계산한 값에 대한 분해다. 조건별로 상태와 생성 토큰이 달라진 뒤의 정답률이나 토큰 수가 이 식대로 합쳐지지는 않는다.</p></details>

<h2 id="map-case">4. 실제 문제에서 어디부터 달라졌을까?</h2>

첫 예시의 지도 문제로 돌아가자. 영어로 출제한 질문을 한국어로 옮겼다. T는 19장씩 26상자를 받았고 Y는 T보다 35장 많다. P는 Y보다 28장 적고 W는 P보다 50장 적다. **구하는 값은 P의 지도 수**다.

<div class="qp-example"><small>정답 검산 · W의 정보는 필요하지 않다</small><div class="qp-chain"><b>T = 494장</b><span>35장 더함 →</span><b>Y = 529장</b><span>28장 뺌 →</span><b>P = 501장</b></div></div>

각 조건의 첫 97개 응답 토큰과 난수열을 맞췄다. 97번째 토큰을 모델에 다시 넣을 때 보정을 시작하므로 98번째 출력부터 달라질 수 있다. 같은 확률분포를 만들지 않더라도 같은 토큰을 선택할 수 있어, 개입 직후 바로 문장이 달라지지는 않을 수 있다.

<figure class="qd-fig" id="time-map">
<a class="qd-view" href="../uploads/qfft/figures/2026-12-22-pathways/fork.svg" target="_blank" rel="noopener" aria-label="응답 97번째 토큰을 입력할 때부터 개입했다. 지도 문제의 QF-free 조건에서 164번째 토큰이 처음 달라졌다. 교차항을 넣었을 때 7,236토큰을 써서 491장으로 틀렸고 뺐을 때 2,137토큰을 써서 501장으로 맞혔다. 그림을 새 창에서 확대"><span><img src="../uploads/qfft/figures/2026-12-22-pathways/fork.svg" width="760" height="502" alt="응답 97번째 토큰을 입력할 때부터 개입했다. 지도 문제의 QF-free 조건에서 164번째 토큰이 처음 달라졌다. 교차항을 넣었을 때 7,236토큰을 써서 491장으로 틀렸고 뺐을 때 2,137토큰을 써서 501장으로 맞혔다."></span><span aria-hidden="true"><img src="../uploads/qfft/figures/2026-12-22-pathways/fork.svg" width="760" height="502" alt=""></span></a>
<figcaption><strong>그림 3. 실제 지도 문항의 생성 기록.</strong> 왼쪽은 QF-free 가중치를 쓴 두 실행의 시간 순서다. 오른쪽은 같은 문항을 다섯 조건으로 풀었을 때의 최종 답과 길이다. 각 막대의 길이는 실제로 쓴 토큰 수에 비례한다. <a href="../uploads/qfft/figures/2026-12-22-pathways/fork.svg" target="_blank" rel="noopener">원본 SVG ↗</a></figcaption></figure>

QF-free의 두 출력은 163번째 토큰까지 같았다. 164번째에 다른 토큰을 고른 뒤부터는 각자 쓴 풀이가 다음 입력이 된다. SF-free에서는 250번째에 처음 다른 토큰을 골랐다. 609번째 출력을 만든 뒤에는 더 이상 보정하지 않지만 이미 쓴 풀이와 저장된 내부 정보는 남는다. 이 기록만으로 164번째에 계산 오류가 고쳐졌다고 판단할 수는 없다.

<h3 id="replay">같은 문항을 다시 읽혔을 때의 Gate와 Up</h3>

저장된 질문과 첫 97개 응답 토큰을 로컬 모델에 다시 넣었다. 6번 층 MLP의 **첫 번째 좌표**를 고정해 살펴보면, 설명용 숫자보다 훨씬 작은 차이가 보인다.

| 가중치 출처 | Gate 계수 | Up 값 | 교차항 |
|---|---:|---:|---:|
| 표준 SFT | 0.853225 | −1.568494 | 기준 |
| QF-free | 0.854335 | −1.579447 | −0.00001216 |
| SF-free | 0.861123 | −1.587012 | −0.00014625 |

QF-free에서 Gate의 차이는 약 +0.001110, Up의 차이는 약 −0.010953이다. 둘을 곱한 음수 항을 빼면 이 칸의 곱은 **−1.349377에서 −1.349365로 조금 커진다.** 이 좌표 하나가 답을 바꿨다는 뜻은 아니다. 실제 실험은 18,944개 좌표를 함께 바꾼다.

<details class="qp-details"><summary>내부 값의 출처와 재계산의 한계</summary><p>첫 후속 묶음의 지도 문항에서 두 제공 모델 각각 11개 조건의 첫 97토큰이 같음을 확인했다. 채팅 형식을 포함한 101개 입력 토큰과 97개 응답 토큰을 한꺼번에 읽히고 마지막 위치의 MLP 입력을 사용했다. 첫 좌표는 배열 인덱스 0이다. 표는 반올림 전 값으로 계산했다.</p><p>위 표는 CPU에서 32비트 부동소수점으로 다시 계산했다. GPU에서 응답을 만들 때는 bfloat16과 캐시를 사용했으므로 당시 내부 값과 마지막 자릿수까지 일치한다고 가정하지 않는다. 그림 3의 정답과 길이는 실제 GPU 출력 기록에서 얻었다.</p></details>

<h2 id="reverse">5. 반대로 정답을 놓친 경우는?</h2>

**병 채우기 문제 · 첫 후속 평가.** 네 기계 중 D는 30초 동안 87병을 채운다. 다른 기계와의 속도 비교도 주어졌지만 D가 1분에 채우는 수는 87 × 2 = **174병**이다. 문제의 핵심 조건만 옮겼다.

| 가중치 출처 | 교차항 포함 | 교차항 제외 |
|---|---|---|
| QF-free | 174병 · 6,045토큰 | 174병 · 6,190토큰 |
| SF-free | 174병 · 2,648토큰 | 미완결 · 8,192토큰 |

SF-free 조건은 교차항을 빼자 허용된 토큰 수 안에 답을 끝내지 못했다. 이런 응답은 오답으로 집계한다. 첫 후속 24문항에서 SF-free가 새로 놓친 두 문제는 모두 이처럼 **끝까지 답을 쓰지 못한 경우**였다.

**같은 문제에서 두 조건이 반대로 움직인 예 · 개발 평가.** 한 직사각형의 넓이는 3,465㎡이고 세로는 77m다. 다른 세 밭의 정보도 있지만 질문은 이 밭의 가로 길이다. 정답은 3,465 ÷ 77 = **45m**다.

| 가중치 출처 | 교차항 포함 | 교차항 제외 |
|---|---|---|
| QF-free | 미완결 · 8,192토큰 | 45m · 5,572토큰 |
| SF-free | 45m · 5,118토큰 | 미완결 · 8,192토큰 |

표준 SFT는 6,172토큰을 써서 45m를 맞혔다. 한쪽은 정답을 회복하고 다른 쪽은 잃은 문항은 개발 24문항에서 이 한 건이었다. 첫 후속 24문항에서는 두 조건이 **서로 다른 문항**에서 정답을 얻거나 잃었다. 세 예시는 결과가 갈리는 경우를 설명하려고 골랐다.

<h2 id="evidence">6. 전체 문항에서도 필요한 계산을 잘 배분했나?</h2>

### 전체 168문항에서 두 가지 기준으로 본 결과

2026년 12월 22일 16시 43분 한국 시각 기준이다. 두 실험 모두 **56개 상황 168문항**을 끝냈다. 같은 질문을 한 번씩 셌다. 같은 문항의 표준 SFT 응답은 두 실행에서 토큰까지 일치했다. 첫 후속 24문항은 이 집계에 포함했으며 개발 24문항은 따로 뒀다.

| SFT가 사용한 연산 | 정답 | 정답률 | 평균 토큰 | 완결 |
|---|---:|---:|---:|---:|
| 원래 SFT | 81 | 48.21% | 5,160 | 110 |
| QF 가중치, 교차항 포함 | 74 | 44.05% | 5,341 | 98 |
| QF 가중치, 교차항 제외 | 86 | 51.19% | 5,332 | 104 |
| SF 가중치, 교차항 포함 | 81 | 48.21% | 5,277 | 112 |
| SF 가중치, 교차항 제외 | 82 | 48.81% | 5,357 | 103 |

**채점 기준.** 종료 토큰이 있고 마지막 `\boxed{…}` 안의 정수가 맞아야 정답이다. 11개 조건을 두 번씩 기록한 3,696개 응답을 원시 토큰부터 다시 채점했다. 1,353개는 8,192토큰까지 답을 끝내지 못했다. 끝난 답 중 108개에서는 지정한 형식의 정수를 읽을 수 없었다. 문장에 정답 숫자가 있어도 형식이 맞지 않으면 오답으로 셌다. 같은 SFT 응답도 이 점검 횟수에는 두 번 들어 있다.

**두 조건의 차이.** QF-free 가중치로 교차항을 제외하면 18문항을 새로 맞히고 6문항을 놓쳤다. SF-free에서는 11문항을 새로 맞히고 10문항을 놓쳤다. 초기 24문항에서 보였던 SF 정답 감소는 전체에서 이어지지 않았다.

**원래 모델을 개선했나?** QF 제외 조건의 정답은 표준 SFT보다 5개 많지만 평균 출력도 173토큰 길었다. 아래 표의 마지막 행에서 두 구간 모두 0을 포함한다. 교차항을 포함했을 때 SFT보다 떨어진 성능을 회복하는 효과와 SFT 자체를 개선하는 효과를 구분해야 한다.

| 비교 방향 | 정답률 차이와 95% 구간 (%p) | 평균 토큰 차이와 95% 구간 |
|---|---:|---:|
| QF 제외 − 포함 | +7.14 [+2.38, +11.90] | −9 [−272, +245] |
| SF 제외 − 포함 | +0.60 [−4.76, +5.95] | +80 [−275, +419] |
| QF의 변화 − SF의 변화 | +6.55 [+0.60, +12.50] | −89 [−496, +323] |
| QF 제외 − 원래 SFT | +2.98 [−2.38, +8.33] | +173 [−125, +462] |

같은 지문의 세 질문을 묶어서 56개 상황을 복원 추출했다. 같은 추출 목록으로 모든 조건의 차이를 5,000번 구한 뒤 아래쪽과 위쪽 2.5%를 잘랐다. 생성 시드는 65001, 재표집 시드는 66122다. 여러 조건을 살펴본 뒤 계산한 탐색 구간이며 다른 생성 시드의 변동은 반영하지 못한다.

**완결의 영향.** QF에서 새로 맞힌 18개 중 12개는 이전에 8,192토큰 상한까지 끝내지 못했던 답이다. 놓친 6개 중 5개는 반대로 미완결로 바뀌었다. 양쪽 모두 끝낸 80개만 보면 정답은 69개에서 74개, 평균 길이는 2,832토큰에서 3,113토큰으로 바뀌었다. 완결 여부가 개입의 영향을 받으므로 이 부분집합은 원인 해석을 돕는 참고치다.

<h3 id="matched-trio">같은 지문에서 질문 하나만 바꿔 보면</h3>

실제 병 채우기 문항 세 개를 한국어로 옮겼다. N은 15초에 64병을 채운다. N이 24병을 채우는 동안 Y는 72병을 채우고, Y가 30병을 채우는 동안 X는 25병을 채운다. 마지막에 **어느 기계가 1분 동안 채우는 양**을 묻는지만 달라진다. 뒤에 나오는 기계 S의 정보는 세 답에 필요하지 않다.

| 질문 대상 | 정답 계산 | SFT 토큰 | QF 포함 | QF 제외 |
|---|---|---:|---:|---:|
| N | 64 × 4 = 256 | 2,787 | 8,192 미완결 | 2,358 |
| Y | 256 × 72 ÷ 24 = 768 | 2,258 | 2,899 | 4,194 |
| X | 768 × 25 ÷ 30 = 640 | 3,345 | 3,453 | 4,101 |

미완결로 표시한 답을 제외하면 모두 정답이다. QF에서 가장 단순한 N만 짧아지고 Y와 X는 더 길어졌다. 원래 SFT는 세 문항 모두 맞혔으며 Y와 X를 더 짧게 풀었다. 이 사례 하나로 계산을 적절히 배분했다고 볼 수 없는 이유다.

| 질문 순서별 56문항 | QF 정답 수 | 평균 토큰 변화 | 완결 수 |
|---|---:|---:|---:|
| 첫째 목표 | 23 → 32 | −436 | 31 → 39 |
| 둘째 목표 | 26 → 27 | −130 | 32 → 35 |
| 셋째 목표 | 25 → 27 | +540 | 35 → 30 |

표의 화살표는 QF에서 교차항을 포함했다가 제외한 결과다. 순서는 정답을 구하는 기준 계산의 단계 수를 나타낸다. 모델이 체감한 난도는 따로 측정해야 한다. 셋째와 첫째의 길이 변화 차이는 +976토큰이었다. 95% 구간은 +138~+1,851토큰이다. 실제로 첫째가 짧아지고 셋째가 길어진 상황은 56개 중 13개였다. 첫째의 완결 수는 8개 늘었는데 셋째는 5개 줄었다.

**길어진 부분은 어디인가?** 같은 응답에서 길이를 최대 4,096토큰까지만 세면 두 목표의 차이는 +71토큰으로 줄었다. 95% 구간은 −261~+410토큰이다. 4,096토큰 예산으로 새로 풀게 한 실험은 아니다. 긴 출력의 후반부가 이 차이에 크게 기여했다.

**원래 SFT가 기준이라면?** QF 제외는 첫째에서도 8토큰, 셋째에서 290토큰을 더 썼다. 두 변화의 차이는 +282토큰이고 95% 구간은 −253~+825토큰이다. 모델이 필요한 계산을 더 잘 판단하게 됐다고 보기에는 이르다.

<h3 id="less-exposed">예전 두 실험의 저장 응답에 없던 72문항</h3>

| 같은 72문항 | 정답 | 평균 토큰 | 완결 |
|---|---:|---:|---:|
| 원래 SFT | 39 | 5,037 | 48 |
| QF 포함 | 33 | 5,367 | 38 |
| QF 제외 | 36 | 5,362 | 44 |
| SF 포함 | 37 | 4,906 | 55 |
| SF 제외 | 34 | 5,244 | 46 |

두 제외 조건 모두 이 72문항에서 원래 SFT보다 정답이 적고 출력은 더 길었다. 이미 사용한 96문항에서는 QF 제외가 원래 SFT보다 8개 더 맞혔지만, 이 72문항에서는 3개 덜 맞혔다. 앞선 두 실험에서 찾지 못한 문항도 같은 네 가지 생성 규칙을 썼다. 외부 문제로 일반화했다는 증거는 아직 없다.

### 첫 24문항에서는 어떤 차이가 났나?

각 행은 24문항이다. 화살표는 교차항을 포함한 조건에서 제외한 조건으로 바꾼 결과다. 평균 출력은 토큰 단위로 반올림했다.

| 문항 | 가중치 | 정답 | 평균 출력 | 완결 |
|---|---|---:|---:|---:|
| 개발 | QF-free | 17 → 20 | 4,429 → 4,122 | 18 → 21 |
| 개발 | SF-free | 19 → 15 | 4,230 → 5,098 | 20 → 15 |
| 후속 첫 묶음 | QF-free | 11 → 13 | 5,186 → 4,895 | 16 → 15 |
| 후속 첫 묶음 | SF-free | 13 → 11 | 5,390 → 5,558 | 15 → 12 |

첫 후속 24문항에서 QF-free로 교차항을 빼면 새로 맞힌 답이 2개이고 새로 놓친 답은 없었다. SF-free에서는 새로 맞힌 답이 없고 2개를 놓쳤다. 표준 SFT의 후속 결과는 정답 9개, 평균 5,043토큰, 완결 17개다. **11 → 13개는 두 편집 간 차이**이고 표준 SFT와의 비교는 9 → 13개다.

첫 후속 평가의 QF-free 조건에서는 교차항을 뺀 뒤 평균 출력이 291토큰 줄었다. 하지만 실제로 짧아진 문항은 **24개 중 8개**였다. 전체 순감소 6,987토큰 가운데 지도 문제 한 건이 5,099토큰을 차지했다. SF-free에서는 4개만 짧아졌다. 평균 길이가 줄었다는 사실만으로 문항별로 필요한 계산을 더 잘 판단한다고 결론 내리기 어렵다.

<h2 id="next-check">7. 왜 이런 차이가 생겼는지 어떻게 검증할까?</h2>

현재 가설은 **학습 입력에 따라 Gate와 Up이 함께 바뀌는 방식이 달라지고, 이 차이가 풀이를 이어 가거나 끝내는 데 영향을 준다**는 것이다. 이 설명과 우연한 생성 차이를 구분할 검사가 남아 있다.

1. **사용 이력을 나눈다.** 이전 두 실험에 등장한 96문항과 나머지 72문항을 분리해 집계했다. 다음 검증에서는 문제를 만드는 규칙도 바꿔야 한다.
2. **원인을 좁힌다.** 질문만 뺀 모델, 시스템 지시만 뺀 모델, 첫 토큰 손실만 제외한 모델을 대조한다. 학습 시드와 데이터, 층을 바꿔도 차이가 이어지는지 확인한다.
3. **계산량과 완결을 함께 본다.** 여러 생성 시드에서 같은 예산으로 정답과 완결을 비교한다. 더 생각하면 맞힐 수 있는 문항에서 이득이 남는지는 추가 계산을 허용하는 대조로 따로 검증해야 한다.

[Gate와 Up의 원형인 GLU와 SwiGLU 논문](https://arxiv.org/abs/2002.05202) · [Qwen2 MLP 구현](https://github.com/huggingface/transformers/blob/main/src/transformers/models/qwen2/modeling_qwen2.py) · [11개 조건과 전체 실험 설계](../research/qfft-reasoning-pathways.html#design)
