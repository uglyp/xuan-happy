(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const party = byId('party');
  const action = byId('action');
  const gift = byId('surprise');
  const letter = byId('letter');
  const notePosition = byId('note-position');
  const message = byId('secret-message');
  const portraits = [...gift.querySelectorAll('[data-portrait]')];
  const cake = byId('cake');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const sound = new BirthdaySound(byId('song'), byId('music'));
  const effects = new BirthdayEffects(byId('sky-effects'), byId('confetti'), reduced);
  const breath = new BreathInput(sound, byId('blow'), byId('mic-info'), blow);
  const controlBar = party.querySelector('.controls');
  const stage = party.querySelector('.stage');
  const candles = stage.querySelector('.candles');
  const ageMark = stage.querySelector('.age-mark');
  const wicks = [...candles.querySelectorAll('.wick')];
  const friends = [...stage.querySelectorAll('.friend')];
  const sheets = new Map(friends.map(friend => [friend.dataset.friend, friend.querySelector('.friend-poses')]));
  const motion = new Map();
  const frames = Array.from({length: 16}, (_, frame) => ({
    transform: 'translate(' + (-25*(frame%4)) + '%, ' + (-25*Math.floor(frame/4)) + '%)',
    easing: 'steps(1, end)'
  }));
  const timers = new Set();
  let scene = 'day';
  let note = 0;
  let talking;
  let lastTap = 0;
  let idleTimer;
  let nextFriend = 0;

  document.documentElement.classList.add('js');
  document.title = birthday.nickname + '，' + birthday.age + '岁生日快乐！';
  byId('greeting').textContent = birthday.nickname + '，' + birthday.age + ' 岁生日快乐！';
  document.querySelector('meta[name="description"]').content =
    '生日伙伴陪' + birthday.nickname + '过 ' + birthday.age + ' 岁生日。点开礼盒，读一读藏在蝴蝶结里的 ' + birthday.notes.length + ' 句悄悄话。';
  // 横竖屏的蛋糕原图都已带有立体「18」蜡烛，只有定制年龄需要覆盖数字。
  ageMark.firstElementChild.textContent = birthday.age;
  ageMark.hidden = birthday.age === '18';
  ageMark.style.setProperty('--age-length', Array.from(birthday.age).length);
  stage.querySelector('.cake-mark').textContent = birthday.monogram;
  byId('letter-title').textContent = '写给' + birthday.age + '岁的' + birthday.nickname;
  byId('keepsake').querySelector('a').download = byId('letter-title').textContent + '.png';
  byId('card-title').textContent = birthday.age + ' 岁生日纪念卡';
  notePosition.max = birthday.notes.length;
  notePosition.disabled = birthday.notes.length < 2;
  byId('secret-heading').textContent = '给' + birthday.nickname + '的 ' + birthday.notes.length + ' 句悄悄话';
  for (const portrait of portraits) {
    const copy = portrait.cloneNode();
    copy.hidden = false;
    letter.querySelector('.letter-art').append(copy);
  }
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

  function pointOn(element, vertical = .5) {
    const {left, top, width, height} = element.getBoundingClientRect();
    return effects.position(left + width / 2, top + height * vertical);
  }

  function tapPoint(event) {
    return event.detail > 0 ? effects.position(event.clientX, event.clientY) : pointOn(event.currentTarget);
  }

  function loadMotion() {
    if (reduced.matches) return;
    for (const sheet of sheets.values()) {
      if (!sheet.hasAttribute('src')) sheet.src = sheet.dataset.src;
    }
  }

  function stopMotion(name) {
    motion.get(name)?.cancel();
    motion.delete(name);
    sheets.get(name).closest('.friend').classList.remove('is-moving');
  }

  function stopAllMotion() {
    for (const name of motion.keys()) stopMotion(name);
  }

  function playFriend(name, after) {
    const sheet = sheets.get(name);
    if (reduced.matches || document.hidden || !sheet.animate) return false;
    stopMotion(name);
    const friend = sheet.closest('.friend');
    let animation;
    if (sheet.complete && sheet.naturalWidth) {
      animation = sheet.animate(frames, {duration: name === 'melody' ? 1360 : 1110});
      friend.classList.add('is-moving');
    } else if (after || name !== 'kitty') {
      animation = friend.querySelector('.friend-still').animate([
        {transform: 'none'},
        {transform: 'translateY(-3%) rotate(-4deg)'},
        {transform: 'none'}
      ], {duration: 490, easing: 'ease-in-out'});
    } else {
      return false;
    }
    motion.set(name, animation);
    animation.onfinish = () => {
      if (motion.get(name) !== animation) return;
      stopMotion(name);
      after?.();
    };
    return true;
  }

  function idle(first = false) {
    clearTimeout(idleTimer);
    if (document.hidden || reduced.matches) return;
    if (scene === 'day') {
      idleTimer = setTimeout(() => {
        if (!gift.open && !letter.open && !motion.size && !byId('whisper').classList.contains('show')) {
          const name = friends[nextFriend++ % friends.length].dataset.friend;
          playFriend(name);
        }
        idle();
      }, first ? 1380 : randomBetween(2650, 3950));
    } else if (scene === 'love') {
      idleTimer = setTimeout(() => {
        if (!letter.open && !gift.open) effects.encore();
        idle();
      }, randomBetween(3000, 5200));
    }
  }

  document.addEventListener('visibilitychange', () => {
    if (document.hidden) stopAllMotion();
    idle();
  });
  reduced.addEventListener?.('change', () => {
    stopAllMotion();
    loadMotion();
    idle();
  });

  function hideWhisper() {
    clearTimeout(talking);
    byId('whisper').classList.remove('show');
  }

  function change(next) {
    hideWhisper();
    stopAllMotion();
    breath.stop();
    scene = next;
    party.dataset.scene = next;
    const day = scene === 'day';
    const wishing = scene === 'wish';
    const show = scene === 'show';
    const finale = scene === 'love';
    idle(day);
    const title = wishing ? '在心里许个愿吧' : finale ? birthday.nickname + '，生日快乐！' : '';
    byId('scene-title').textContent = title;
    byId('scene-subtitle').textContent = wishing ? '闭上眼睛，想好了就吹灭蜡烛' : finale ? '往后的每一年，都想陪你吹蜡烛。' : '';
    byId('hint').hidden = !day;
    byId('open-gift').hidden = !day;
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
    cake.setAttribute('aria-label', day ? '对着写有「' + birthday.monogram + '」的蛋糕许愿' :
      wishing ? '吹灭生日蜡烛' : '再放一次名字烟花');
    if (finale) {
      action.focus({ preventScroll: true });
      friends.forEach((friend, index) => later(180+270*index, () => {
        if (scene === 'love' && !gift.open && !letter.open && !motion.has(friend.dataset.friend)) {
          playFriend(friend.dataset.friend);
        }
      }));
    }
  }

  function wish() {
    if (scene !== 'day') return;
    effects.clear();
    sound.notes([74, 78, 81, 86], .113);
    change('wish');
    for (const [index, wick] of wicks.entries()) {
      const base = pointOn(wick, 1);
      effects.sprinkle(...base);
      effects.trail([index ? .92 : .08,.69], base, 0,.84,index ? -.12 : .12,'#ffbe60');
    }
  }

  function blow() {
    if (scene !== 'wish') return;
    const bases = wicks.map(wick => pointOn(wick, 1));
    candles.setAttribute('data-blown', '');
    change('show');
    sound.breeze();
    effects.celebrate(bases, birthday.age, birthday.nickname);
    later(reduced.matches ? 50 : 955, () => sound.notes([69,74,78,81,86,90], .106,.064));
    later(reduced.matches ? 200 : 5370, () => change('love'));
  }

  function reset() {
    timers.forEach(clearTimeout);
    timers.clear();
    effects.clear();
    nextFriend = 0;
    candles.removeAttribute('data-blown');
    change('day');
    lightCandles();
    action.focus({ preventScroll: true });
  }

  function noteText() {
    const n = birthday.notes.length;
    message.textContent = birthday.notes[note];
    message.scrollTop = 0;
    byId('counter').textContent = (note+1) + ' / ' + n;
    notePosition.value = note + 1;
    notePosition.style.setProperty('--fill', (100 * note / Math.max(1, n - 1)) + '%');
    notePosition.setAttribute('aria-valuetext', '第 ' + (note + 1) + ' 句，共 ' + n + ' 句');
    const current = birthday.envelopes[note] || 'bunny';
    for (const portrait of portraits) portrait.hidden = portrait.dataset.portrait !== current;
  }

  function flip(direction) {
    note = (note + direction + birthday.notes.length) % birthday.notes.length;
    noteText();
    sound.notes([74,78,81,86].slice(note%3,note%3+2),.086,.037);
    if (!reduced.matches) {
      message.animate([
        { opacity: .1, transform: 'translateX(' + (14*direction) + 'px)' },
        { opacity: 1, transform: 'translateX(0)' }
      ], { duration: 270, easing: 'ease-out' });
    }
  }

  function open(dialog) {
    hideWhisper();
    stopAllMotion();
    if (breath.active) breath.stop();
    sound.soft = true;
    sound.updateVolume();
    sound.notes(dialog === gift ? [81,86,90,93] : [74,78,81,86,81], .11);
    dialog.showModal();
    if (dialog === letter) letter.querySelector('.paper').scrollTop = 0;
  }

  function main() {
    if (scene === 'day') wish();
    else if (scene === 'wish') blow();
    else if (scene === 'love') open(letter);
  }

  action.addEventListener('click', main);
  cake.addEventListener('click', () => {
    if (scene !== 'love') return main();
    effects.clear();
    if (!reduced.matches) {
      change('show');
      later(2370, () => change('love'));
    }
    effects.dedication(birthday.nickname);
    sound.notes([78,81,86,90,93],.105);
  });
  byId('back').addEventListener('click', reset);
  byId('replay').addEventListener('click', reset);
  function openGift() {
    noteText();
    open(gift);
  }
  byId('gift').addEventListener('click', openGift);
  byId('open-gift').addEventListener('click', openGift);
  byId('kitty').addEventListener('click', event => {
    if (reduced.matches) return openGift();
    hideWhisper();
    effects.sprinkle(...tapPoint(event), true);
    sound.notes([81,86,90], .09);
    if (!playFriend('kitty', openGift)) openGift();
  });
  byId('prev').addEventListener('click', () => flip(-1));
  byId('next').addEventListener('click', () => flip(1));
  const noteSheet = gift.querySelector('.note');
  notePosition.addEventListener('input', () => {
    note = notePosition.valueAsNumber - 1;
    noteText();
  });
  let touchStart;
  noteSheet.addEventListener('pointerdown', event => {
    if (!event.isPrimary || event.button !== 0 || event.target.closest('.note-nav')) return;
    noteSheet.setPointerCapture(event.pointerId);
    touchStart = {x: event.clientX, y: event.clientY, id: event.pointerId};
  });
  noteSheet.addEventListener('pointermove', event => {
    if (touchStart?.id !== event.pointerId || reduced.matches) return;
    const dx = event.clientX - touchStart.x;
    message.style.translate = Math.max(-28, Math.min(28, dx * .35)) + 'px';
  });
  noteSheet.addEventListener('lostpointercapture', event => {
    if (touchStart?.id !== event.pointerId) return;
    message.style.removeProperty('translate');
    touchStart = null;
  });
  noteSheet.addEventListener('pointerup', event => {
    if (touchStart?.id !== event.pointerId) return;
    const dx = event.clientX - touchStart.x;
    const dy = event.clientY - touchStart.y;
    if (Math.abs(dx) > 36 && Math.abs(dx) > Math.abs(dy)*1.5) flip(dx < 0 ? 1 : -1);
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

  function celebrateFriend(event, phrase, tune) {
    hideWhisper();
    const bubble = byId('whisper');
    bubble.dataset.friend = event.currentTarget.id;
    bubble.textContent = phrase;
    bubble.classList.add('show');
    effects.sprinkle(...tapPoint(event), true, 0, bubble);
    sound.notes(tune,.09);
    talking = setTimeout(hideWhisper, 3400);
  }

  function greet(name, phrases, tune) {
    let line = 0;
    byId(name).addEventListener('click', event => {
      celebrateFriend(event, phrases[line++ % phrases.length], tune);
      playFriend(name);
    });
  }
  greet('bunny', birthday.bunny, [81,86,90]);
  greet('melody', birthday.melody, [86,90,93,90]);

  for (const bunch of party.querySelectorAll('[data-balloons]')) {
    bunch.addEventListener('click', event => {
      effects.sprinkle(...tapPoint(event), true);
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
    const point = tapPoint(event);
    if (scene === 'day') effects.sprinkle(...point, true);
    else launch(...point);
  });
  document.addEventListener('keydown', e => {
    if (e.altKey || e.metaKey || e.ctrlKey || e.repeat) return;
    if (e.key.toLowerCase() === 'm') return byId('music').click();
    if (gift.open) {
      if (e.target === notePosition) return;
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
    const [one, eight] = wicks.map(wick => pointOn(wick, 1));
    effects.trail([.08, .08], one, .1, 1.14, -.13, '#ffc036');
    effects.trail([.92, .08], eight, .24, 1.13, .13, '#ff75a4');
    effects.sprinkle(...one, false, 1.21);
    effects.sprinkle(...eight, false, 1.34);
  }

  effects.decorate(party.querySelector('.stardust'));
  party.addEventListener('pointermove', event => {
    if (event.isPrimary && event.pointerType !== 'touch' && scene !== 'show') effects.trace(event.clientX, event.clientY);
  }, { passive: true });
  loadMotion();
  change('day');
  lightCandles();
})();
