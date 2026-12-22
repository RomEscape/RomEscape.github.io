(() => {
  const find = document.querySelector('.study-find');
  if (find) {
    const search = find.querySelector('input');
    const rows = Array.from(document.querySelectorAll('.study-rows li'));
    const clean = text => text.normalize('NFC').toLowerCase().replace(/[\s,_-]/g, '').replace(/queunbind/g, 'cueunbind');
    const terms = rows.map(li => clean(li.closest('.study-track').id + li.textContent + li.dataset.terms));
    function filter() {
      const words = search.value.trim().split(/\s+/).map(clean);
      let total = 0;
      rows.forEach((li, i) => {
        li.hidden = !words.every(word => terms[i].includes(word));
        if (!li.hidden) total += 1;
      });
      document.querySelectorAll('.study-block,.study-track').forEach(el => {
        el.hidden = !el.querySelector('li:not([hidden])');
      });
      find.querySelector('output').textContent = total ? total + '편' : '일치하는 글이 없습니다';
    }
    find.hidden = false;
    search.addEventListener('input', filter);
    document.querySelectorAll('.study-deck').forEach(link => link.addEventListener('click', () => {
      search.value = '';
      filter();
    }));
    filter();
  }

  // Each activity illustrates the numbers in the surrounding lesson. No model runs in the browser.
  function lab(host, title, labels, start, render, note) {
    host.className = 'study-lab';
    host.innerHTML = '<h3>' + title + '</h3><div class="lab-opts" role="group" aria-label="' + title +
      '"></div><div class="lab-figure" aria-hidden="true"></div><output aria-live="polite"></output><p class="lab-note">' + note + '</p>';
    const opts = host.querySelector('.lab-opts');
    const buttons = labels.map((text, i) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = text;
      button.addEventListener('click', () => select(i));
      opts.append(button);
      return button;
    });
    function select(i) {
      buttons.forEach((b, j) => b.setAttribute('aria-pressed', String(i === j)));
      const [figure, result] = render(i);
      host.querySelector('.lab-figure').innerHTML = figure;
      host.querySelector('output').innerHTML = result;
    }
    select(start);
  }

  document.querySelectorAll('[data-study="head"]').forEach(el => {
    lab(el, '지시문을 읽을 수 있는 헤드를 바꿔 보세요', ['모두 읽음', '20개만 가림', '784개 모두 가림'], 1, i => {
      const l = [4.28125, -1.77, -3.21875][i];
      const label = (l > 0 ? '+' : '−') + Math.abs(l).toFixed(2);
      return ['<div class="study-scale"><div class="study-pin" style="left:' + ((l + 4) / 9 * 100) + '%">' +
        label + '</div></div><div class="study-ends">← we<span>0</span><b>I →</b></div>',
        '<b>L = ' + label + '　' + (l > 0 ? 'I' : 'we') + ' 쪽</b>' +
        ['모든 헤드가 지시문을 읽는 기준점입니다.', '처음보다 약 6.05만큼 we 쪽으로 이동했습니다. 전체 변화 7.50의 약 81%입니다.',
          '처음보다 7.50만큼 we 쪽으로 이동했습니다. 문제와 풀이 토큰은 여전히 읽습니다.'][i]];
    }, '20문항에서 측정한 평균 로짓 차이입니다. I와 we의 상대 점수만 비교합니다.');
  });

  document.querySelectorAll('[data-study="mlp"]').forEach(el => {
    lab(el, '두 뉴런의 반응에 따라 달라지는 이동량', ['기준 활성', '절반만 활성', '둘 다 0', '반대 부호'], 0, i => {
      const [x, y] = [[2,1],[1,0.5],[0,0],[-2,-1]][i];
      const shift = -0.8 * x - 0.4 * y;
      return ['<div class="study-vector"><span>원래 상태<b>(4,3,2)</b></span>+<span>추가분<b>(' + shift +
        ',0,0)</b></span>=<span>편집 후<b>(' + (4 + shift) + ',3,2)</b></span></div>',
        '<b>활성 (' + x + ', ' + y + ')일 때 첫 좌표가 ' + (4 + shift) + '입니다.</b>' +
        '−0.8 × (' + x + ') − 0.4 × (' + y + ') = ' + shift + '　' +
        (shift < 0 ? 'To 쪽으로 이동합니다.' : shift > 0 ? '반대로 Okay 쪽으로 이동합니다.' : '움직이지 않습니다.')];
    }, '손계산 예시입니다. 같은 상태에서 두 뉴런이 보태는 변화만 비교합니다.');
  });

  document.querySelectorAll('[data-study="path"]').forEach(el => {
    lab(el, '잠재 자리 여섯 개가 통과하는 층', ['CODI', 'Middleflow'], 1, middle => {
      let grid = '<div class="study-grid"><b>층</b><b>질문</b>';
      for (let j = 1; j <= 6; j++) grid += '<b>z' + j + '</b>';
      grid += '<b>답</b>';
      for (let row = 15; row >= 0; row--) {
        const on = !middle || (row >= 7 && row <= 13);
        grid += '<span>L' + row + '</span><i class="full"></i>' +
          ('<i class="' + (on ? 'on' : '') + '"></i>').repeat(6) + '<i class="full"></i>';
      }
      return [grid + '</div>', middle ?
        '<b>Middleflow　6 × 7 = 42회</b>각 잠재 자리는 L7부터 L13까지 통과합니다. CODI보다 54회 줄었습니다.' :
        '<b>CODI　6 × 16 = 96회</b>각 잠재 자리가 L0부터 L15까지 모든 층을 통과합니다.'];
    }, '아래 L0부터 위로 읽으세요. 보라색은 잠재 벡터가 계산되는 층입니다. 양쪽은 질문과 답의 경로를 각각 한 열로 줄인 것으로 위 합계에서 제외합니다.');
  });

  function layerGrid(selected) {
    let grid = '<div class="study-grid"><b>층</b><b>질문</b>';
    for (let step = 1; step <= 6; step++) grid += '<b>z' + step + '</b>';
    grid += '<b>답</b>';
    for (let layer = 15; layer >= 0; layer--) {
      grid += '<span>L' + layer + '</span><i class="full"></i>';
      for (let step = 1; step <= 6; step++) {
        grid += '<i class="' + (selected(layer, step) ? 'on' : '') + '"></i>';
      }
      grid += '<i class="full"></i>';
    }
    return grid + '</div>';
  }

  document.querySelectorAll('[data-study="reread"]').forEach(el => {
    const variants = [
      {label: '기본', times: 0, layers: 0, detail: '처음 읽은 질문만 참고합니다.'},
      {label: '#24 전 층 한 번', times: 1, layers: 16, detail: 'z6 뒤에 L0~L15로 질문을 다시 읽습니다.'},
      {label: '#32 중간층 한 번', times: 1, layers: 7, detail: 'z6 뒤에 L7~L13으로 다시 읽습니다. 답을 만들 때 활용할 수 있습니다.'},
      {label: '#31 중간층 매번', times: 6, layers: 7, detail: '각 칸 뒤에 L7~L13으로 다시 읽습니다. z2부터는 앞서 다시 읽은 질문도 참고할 수 있습니다.'}
    ];
    lab(el, '각 잠재 칸이 끝난 뒤 질문을 다시 읽는 층', variants.map(v => v.label), 3, i => {
      const {times, layers, detail} = variants[i];
      const figure = layerGrid((layer, step) =>
        (times === 6 || (times === 1 && step === 6)) && (layers === 16 || (layer >= 7 && layer <= 13)));
      const depth = times ? '42 + ' + times + ' × ' + layers + ' = ' : '';
      return [figure, '<b>순차 처리 깊이　' + depth + (42 + times * layers) + '층</b>' + detail];
    }, '보라색은 각 칸 직후 질문을 다시 읽는 층입니다. 공통으로 쓰는 잠재 계산 42회는 그림에서 생략했습니다. 양끝의 회색은 첫 질문과 답입니다.');
  });

  document.querySelectorAll('[data-study="routing"]').forEach(el => {
    // Each row is one latent step, in execution order. The first two paths
    // are the first two GSM8K evaluation records, not simulated scores.
    const paths = [
      [[8,9,11,12,13,14,15], [7,8,9,10,11,13,14], [6,7,8,9,10,11,13],
       [5,6,8,9,10,11,13], [5,6,7,8,9,10,13], [5,6,7,8,9,10,13]],
      [[7,8,9,10,12,13,14], [7,8,9,10,11,13,14], [6,7,8,9,10,11,13],
       [6,7,8,9,10,11,13], [5,7,8,9,10,11,13], [5,6,7,8,9,10,13]],
      Array(6).fill([7,8,9,10,11,12,13])
    ];
    lab(el, 'GSM8K에서 선택한 층과 고정한 층', ['첫 문항', '둘째 문항', 'L7~L13 고정'], 0, i => {
      const path = paths[i];
      return [layerGrid((layer, step) => path[step - 1].includes(layer)),
        '<b>여섯 칸에서 일곱 층씩 총 42회</b>' +
        (i === 2 ? '모든 칸에서 L7부터 L13까지 같은 순서로 실행합니다.' :
          '첫 칸에서는 L' + path[0].join(', L') + ' 순서로, 마지막 칸에서는 L' + path[5].join(', L') + ' 순서로 실행합니다.')];
    }, '아래 L0부터 위로 읽으세요. 보라색은 각 잠재 칸에서 실행한 층입니다. 첫 두 문항은 평가 때 기록한 실제 선택이고, 고정 경로는 비교 조건입니다.');
  });
})();
