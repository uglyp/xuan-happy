(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const party = byId('party');
  const action = byId('action');
  const gift = byId('surprise');
  const letter = byId('letter');
  const bunny = byId('bunny');
  const cake = byId('cake');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const sound = new BirthdaySound(byId('song'), byId('music'));
  const effects = new BirthdayEffects(byId('sky-effects'), byId('confetti'), reduced);
  const breath = new BreathInput(sound, byId('blow'), byId('mic-info'), blow);
  const controlBar = party.querySelector('.controls');
  const stage = party.querySelector('.stage');
  const poses = stage.querySelector('.turn img');
  const timers = new Set();
  let scene = 'day';
  let line = 0;
  let note = 0;
  let talking;
  let smile;
  let lastTap = 0;
  let idleTimer;
  let turning;

  document.documentElement.classList.add('js');
  document.title = birthday.nickname + '，十八岁生日快乐！';
  byId('greeting').textContent = birthday.nickname + '，18 岁生日快乐！';
  byId('signature').textContent = birthday.signature;
  for (const words of [birthday.nickname + '，', ...birthday.letter]) {
    const p = document.createElement('p');
    p.textContent = words;
    byId('prose').append(p);
  }

  function later(ms, run) {
    const id = setTimeout(() => {
      timers.delete(id);
      run();
    }, ms);
    timers.add(id);
  }

  function center(el, y = .5) {
    const rect = el.getBoundingClientRect();
    return [(rect.x + rect.width / 2) / party.clientWidth, (rect.y + rect.height * y) / party.clientHeight];
  }

  // 每一帧都是在同一个三维舞台上拍的，只在转头时替换这一小片画面。
  function turnToYou(hug = false) {
    if (scene !== 'day' || reduced.matches || document.hidden || gift.open ||
        !poses.complete || !poses.naturalWidth || !poses.animate) return;
    if (turning && !hug) return;
    turning?.cancel();
    const last = hug ? 15 : 7;
    const frames = Array.from({length: last + 1}, (_, i) => i);
    const hold = Array(hug ? 14 : 4).fill(last);
    const path = [...frames, ...hold, ...frames.reverse()];
    stage.classList.add('turning');
    turning = poses.animate(path.map(frame => ({
      transform: 'translate(' + (-25*(frame%4)) + '%, ' + (-25*Math.floor(frame/4)) + '%)',
      easing: 'steps(1, end)'
    })), {duration: path.length * (hug ? 31 : 58)});
    turning.onfinish = stopTurn;
  }

  function stopTurn() {
    turning?.cancel();
    turning = null;
    stage.classList.remove('turning');
  }

  function idle(first = false) {
    clearTimeout(idleTimer);
    if (document.hidden || reduced.matches) return;
    if (scene === 'day') {
      idleTimer = setTimeout(() => {
        turnToYou(first || Math.random() < .33);
        idle();
      }, first ? 1100 : randomBetween(3800, 6900));
    } else if (scene === 'love') {
      idleTimer = setTimeout(() => {
        if (!letter.open && !gift.open) effects.encore();
        idle();
      }, randomBetween(3000, 5200));
    }
  }

  document.addEventListener('visibilitychange', () => idle());
  reduced.addEventListener?.('change', () => {
    stopTurn();
    idle();
  });
  matchMedia('(max-aspect-ratio: 1/1)').addEventListener?.('change', stopTurn);

  function hideWhisper() {
    clearTimeout(talking);
    clearTimeout(smile);
    stage.classList.remove('hug');
    byId('whisper').classList.remove('show');
  }

  function change(next) {
    hideWhisper();
    stopTurn();
    breath.stop();
    scene = next;
    party.dataset.scene = next;
    const day = scene === 'day';
    const wishing = scene === 'wish';
    const show = scene === 'show';
    const finale = scene === 'love';
    idle(day);
    const title = wishing ? '在心里许个愿吧' : finale ? '十八岁，生日快乐！' : '';
    byId('scene-title').textContent = title;
    byId('scene-subtitle').textContent = wishing ? '闭上眼睛，想好了就吹灭蜡烛' : finale ? '往后的每一年，都想陪你吹蜡烛。' : '';
    byId('hint').hidden = !day;
    byId('blow').hidden = !wishing || !breath.available;
    byId('replay').hidden = !finale;
    byId('back').hidden = day || finale;
    controlBar.inert = show;
    stage.inert = show;
    party.querySelector('.heading').setAttribute('aria-hidden', String(!day));
    party.querySelector('.balloons').inert = !day;
    const label = day ? '许个愿吧' : wishing ? '吹灭生日蜡烛' : '拆开我的信';
    action.querySelector('span').textContent = label;
    action.setAttribute('aria-label', label);
    action.setAttribute('aria-describedby', day ? 'hint' : 'scene-subtitle');
    action.querySelector('use').setAttribute('href', day ? '#wand-icon' : wishing ? '#wind-icon' : '#letter-icon');
    cake.setAttribute('aria-label', day ? '对着蛋糕许愿' : wishing ? '吹灭生日蜡烛' : '再放一朵烟花');
    if (finale) action.focus({ preventScroll: true });
  }

  function wish() {
    if (scene !== 'day') return;
    effects.clear();
    sound.notes([74, 78, 81, 86], .113);
    change('wish');
    for (const [i, flame] of [...party.querySelectorAll('.flame')].entries()) {
      effects.sprinkle(...center(flame), false);
      effects.trail([i ? .92 : .08,.69], center(flame), 0,.84,i ? -.12 : .12,'#ffbe60');
    }
  }

  function blow() {
    if (scene !== 'wish') return;
    const wicks = Array.from(party.querySelectorAll('.flame'), el => center(el,.82));
    change('show');
    sound.breeze();
    effects.celebrate(wicks);
    later(reduced.matches ? 50 : 955, () => sound.notes([69,74,78,81,86,90], .106,.064));
    later(reduced.matches ? 200 : 4070, () => change('love'));
  }

  function reset() {
    timers.forEach(clearTimeout);
    timers.clear();
    effects.clear();
    change('day');
    lightCandles();
    action.focus({ preventScroll: true });
  }

  function noteText() {
    const n = birthday.notes.length;
    byId('secret-message').textContent = birthday.notes[note];
    byId('counter').textContent = (note+1) + ' / ' + n;
    byId('secret-heading').textContent = '送给你的 ' + n + ' 句悄悄话';
  }

  function flip(direction) {
    note = (note + direction + birthday.notes.length) % birthday.notes.length;
    noteText();
    sound.notes([74,78,81,86].slice(note%3,note%3+2),.086,.037);
    if (!reduced.matches) {
      byId('secret-message').animate([
        { opacity: .1, transform: 'translateX(' + (14*direction) + 'px)' },
        { opacity: 1, transform: 'translateX(0)' }
      ], { duration: 270, easing: 'ease-out' });
    }
  }

  function open(dialog) {
    hideWhisper();
    if (breath.active) breath.stop();
    sound.soft = true;
    sound.updateVolume();
    sound.notes(dialog === gift ? [81,86,90,93] : [74,78,81,86,81], .11);
    dialog.showModal();
    dialog.scrollTop = 0;
  }

  function main() {
    if (scene === 'day') wish();
    else if (scene === 'wish') blow();
    else if (scene === 'love') open(letter);
  }

  action.addEventListener('click', main);
  cake.addEventListener('click', () => {
    if (scene === 'love') launch(.5,.32);
    else main();
  });
  byId('back').addEventListener('click', reset);
  byId('replay').addEventListener('click', reset);
  byId('gift').addEventListener('click', () => {
    noteText();
    open(gift);
  });
  byId('prev').addEventListener('click', () => flip(-1));
  byId('next').addEventListener('click', () => flip(1));
  let touchStart;
  gift.addEventListener('pointerdown', event => {
    if (!event.isPrimary || event.target.closest('button')) return;
    touchStart = {x: event.clientX, y: event.clientY, id: event.pointerId};
  });
  gift.addEventListener('pointercancel', () => { touchStart = null; });
  gift.addEventListener('pointerup', event => {
    if (touchStart?.id !== event.pointerId) return;
    const dx = event.clientX - touchStart.x;
    const dy = event.clientY - touchStart.y;
    if (Math.abs(dx) > 36 && Math.abs(dx) > Math.abs(dy)*1.5) flip(dx < 0 ? 1 : -1);
    touchStart = null;
  });

  for (const dialog of [gift, letter]) {
    dialog.querySelector('[data-close]').addEventListener('click', () => dialog.close());
    dialog.addEventListener('click', event => {
      if (event.target !== dialog) return;
      const rect = dialog.getBoundingClientRect();
      if (event.clientX < rect.left || event.clientX > rect.right ||
          event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
    });
    dialog.addEventListener('close', () => {
      sound.soft = false;
      sound.updateVolume();
      if (dialog === gift) note = (note + 1) % birthday.notes.length;
    });
  }

  bunny.addEventListener('click', () => {
    hideWhisper();
    const bubble = byId('whisper');
    bubble.textContent = birthday.bunny[line++ % birthday.bunny.length];
    bubble.classList.add('show');
    if (scene === 'day') {
      stage.classList.add('hug');
      turnToYou(true);
    }
    effects.sprinkle(...center(bunny,.535), true, 0, bubble);
    sound.notes([81,86,90],.09);
    smile = setTimeout(() => stage.classList.remove('hug'), 1200);
    talking = setTimeout(hideWhisper, 3400);
  });

  for (const bunch of party.querySelectorAll('[data-balloons]')) {
    bunch.addEventListener('click', () => {
      const [x,y] = center(bunch,.23);
      effects.sprinkle(x, y, true);
      sound.notes([78,81,86,90], .067);
      if (reduced.matches) return;
      bunch.animate([
        { transform: 'translateY(0)' },
        { transform: 'translateY(-92%) rotate(-12deg)', opacity: 0, offset: .46 },
        { transform: 'translateY(42%) rotate(7deg)', opacity: 0, offset: .47 },
        { transform: 'translateY(0)', opacity: 1 }
      ], { duration: 1340, easing: 'ease-in-out' });
    });
  }

  function launch(x,y) {
    if (performance.now() - lastTap < 165) return;
    lastTap = performance.now();
    effects.send(x,y);
    const tone = randomItem([74,78,81,86]);
    sound.notes([tone], .08, .02);
    later(reduced.matches ? 80 : 430, () => sound.notes([tone+12], .08, .022));
  }

  party.addEventListener('click', event => {
    if (!event.target.closest('#music')) sound.start();
  }, true);
  party.addEventListener('click', event => {
    if (event.target.closest('button')) return;
    const x = event.clientX / party.clientWidth;
    const y = event.clientY / party.clientHeight;
    if (scene === 'day') effects.sprinkle(x, y, true);
    else launch(x,y);
  });
  document.addEventListener('keydown', e => {
    if (e.altKey || e.metaKey || e.ctrlKey || e.repeat) return;
    if (e.key.toLowerCase() === 'm') return byId('music').click();
    if (gift.open) {
      if (e.key === 'ArrowLeft') flip(-1);
      if (e.key === 'ArrowRight') flip(1);
      return;
    }
    if (letter.open) return;
    if (e.key === 'Escape' && scene !== 'day') reset();
    if (e.code === 'Space' && !e.target.closest('button')) {
      e.preventDefault();
      action.click();
    }
  });

  function lightCandles() {
    if (reduced.matches || scene !== 'day' || document.hidden) return;
    const [one, eight] = [...party.querySelectorAll('.flame')].map(el => center(el));
    effects.trail([.08, .08], one, .1, 1.14, -.13, '#ffc036');
    effects.trail([.92, .08], eight, .24, 1.13, .13, '#ff75a4');
    effects.sprinkle(...one, false, 1.21);
    effects.sprinkle(...eight, false, 1.34);
  }

  effects.decorate(party.querySelector('.stardust'));
  party.addEventListener('pointermove', event => {
    if (event.isPrimary && scene !== 'show') effects.trace(event.clientX, event.clientY);
  }, { passive: true });
  change('day');
  lightCandles();
})();
