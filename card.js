// 用与舞台相同的画面和文案制作长图。所有图像都在本机合成。
(() => {
  'use strict';
  const make = document.getElementById('save');
  const dialog = document.getElementById('keepsake');
  const preview = dialog.querySelector('.card-preview');
  const photo = new Image();
  photo.className = 'postcard';
  photo.alt = '生日伙伴陪' + birthday.nickname + '过' + birthday.age + '岁生日';
  const status = document.querySelector('.save-status');
  const link = dialog.querySelector('a');
  const font = '"Chiron GoRound TC", "PingFang SC", "Microsoft YaHei", sans-serif';

  async function loadImage(src) {
    const img = new Image();
    img.src = src;
    await img.decode();
    return img;
  }

  // 为句末标点预留空间，不让逗号、句号跑到新行开头。
  function linesOf(ctx, text, width) {
    let row = '';
    const lines = [];
    for (const char of text) {
      if (row && ctx.measureText(row + char).width > width && !'？！、，。…”）'.includes(char)) {
        lines.push(row);
        row = '';
      }
      row += char;
    }
    lines.push(row);
    return lines;
  }

  async function drawCard() {
    const picture = document.querySelector('.daylight').parentElement;
    const friendElements = [...document.querySelectorAll('.stage .friend')];
    const [stage, sky, lights, flame, friends] = await Promise.all([
      loadImage(picture.querySelector('source').srcset),
      loadImage('assets/phone-sky.webp'),
      loadImage('assets/lights.webp'),
      loadImage('assets/flame.webp'),
      Promise.all(friendElements.map(async element => ({
        styles: getComputedStyle(element),
        image: await loadImage(element.querySelector('.friend-still').src)
      }))),
      document.fonts.ready
    ]);
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');
    const paragraphs = [birthday.nickname + '，', ...birthday.letter];
    ctx.font = '500 39px ' + font;
    const rows = paragraphs.map(p => linesOf(ctx, p, 811));
    const leading = 65;
    const gap = 19;
    const body = rows.reduce((h, lines) => h + lines.length*leading + gap, 0);
    const w = canvas.width = 1080;
    const stageWidth = 1100;
    const stageTop = 221;
    const stageHeight = stageWidth * stage.naturalHeight / stage.naturalWidth;
    const stageLeft = (w-stageWidth)/2;
    const panelTop = Math.round(stageTop + stageHeight*.96 + 42);
    const signatureGap = 40;
    const h = canvas.height = panelTop + 268 + body + signatureGap;
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(sky, 0, 0, w, h);
    const paint = (src, x, y, width) => {
      const img = typeof src === 'string' ? document.querySelector(src) : src;
      ctx.drawImage(img, x, y, width, width * img.naturalHeight / img.naturalWidth);
    };
    function roundedRect(x, y, width, height, radius) {
      ctx.beginPath();
      if (ctx.roundRect) {
        ctx.roundRect(x, y, width, height, radius);
        return;
      }
      ctx.moveTo(x + radius, y);
      ctx.arcTo(x + width, y, x + width, y + height, radius);
      ctx.arcTo(x + width, y + height, x, y + height, radius);
      ctx.arcTo(x, y + height, x, y, radius);
      ctx.arcTo(x, y, x + width, y, radius);
      ctx.closePath();
    }
    function drawCakeAge(text) {
      const plaqueWidth = stageWidth * phone(stageStyles, 'age-width');
      const plaqueHeight = plaqueWidth / parseFloat(stageStyles.getPropertyValue('--age-ratio'));
      const centerX = stageLeft + stageWidth / 2;
      const left = centerX - plaqueWidth / 2;
      const top = stageTop + stageHeight * phone(stageStyles, 'age-top');
      const radius = plaqueHeight * .23;
      const inset = plaqueWidth * .042;
      ctx.save();
      ctx.shadowColor = '#ab44553d';
      ctx.shadowBlur = 3;
      ctx.shadowOffsetY = 2;
      const plaque = ctx.createLinearGradient(left, top, left + plaqueWidth, top + plaqueHeight);
      plaque.addColorStop(0, '#ff98a7');
      plaque.addColorStop(.58, '#fa6986');
      plaque.addColorStop(1, '#f85e7a');
      ctx.fillStyle = plaque;
      roundedRect(left, top, plaqueWidth, plaqueHeight, radius);
      ctx.fill();
      ctx.shadowColor = 'transparent';
      ctx.lineWidth = plaqueWidth * .024;
      ctx.strokeStyle = '#ffead4';
      roundedRect(left + inset, top + inset, plaqueWidth - 2*inset, plaqueHeight - 2*inset, radius - inset);
      ctx.stroke();
      ctx.fillStyle = '#fff5e4';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'alphabetic';
      const size = plaqueWidth * Math.min(.58, 1.24 / Array.from(text).length);
      ctx.font = '870 ' + size + 'px ' + font;
      const metrics = ctx.measureText(text);
      const baseline = top + (plaqueHeight + metrics.actualBoundingBoxAscent - metrics.actualBoundingBoxDescent) / 2;
      ctx.shadowColor = '#cf435f';
      ctx.shadowBlur = 2;
      ctx.shadowOffsetY = 3;
      ctx.fillText(text, centerX, baseline, plaqueWidth * .82);
      ctx.restore();
    }
    paint(lights, -107, -13, 390);
    ctx.save();
    ctx.translate(w, 0);
    ctx.scale(-1, 1);
    paint(lights, -107, -13, 390);
    ctx.restore();
    ctx.save();
    ctx.shadowColor = '#a74a6540';
    ctx.shadowBlur = 16;
    ctx.shadowOffsetY = 11;
    paint('.long-title', 140, 63, 800);
    ctx.restore();
    ctx.textAlign = 'center';
    ctx.fillStyle = '#8a354f';
    ctx.font = '760 49px ' + font;
    const title = document.getElementById('letter-title').textContent;
    const halfTitle = Math.min(293, ctx.measureText(title).width / 2);
    ctx.fillText(title, 540, 293, 586);
    paint('.title-heart.first', 458-halfTitle, 244, 55);
    paint('.title-heart.last', 567+halfTitle, 242, 55);
    paint('.bouquet.left img', -30, 246, 250);
    paint('.bouquet.right img', 815, 244, 275);
    const phone = (styles, property) => parseFloat(styles.getPropertyValue('--phone-' + property)) / 100;
    function shade(x, y, radiusX, radiusY, color) {
      ctx.save();
      ctx.translate(x, y);
      ctx.scale(radiusX, radiusY);
      const gradient = ctx.createRadialGradient(0,0,0,0,0,1);
      gradient.addColorStop(0, color);
      gradient.addColorStop(1, '#b55f6e00');
      ctx.fillStyle = gradient;
      ctx.fillRect(-1,-1,2,2);
      ctx.restore();
    }
    function drawFriend(friend) {
      const size = stageWidth * phone(friend.styles, 'size');
      const x = stageLeft + stageWidth * phone(friend.styles, 'x');
      const y = stageTop + stageHeight * phone(friend.styles, 'bottom');
      shade(x, y-size*.04, size*.34, size*.051, '#9f525b63');
      paint(friend.image, x-size/2, y-size, size);
    }
    shade(w/2, stageTop+stageHeight*.84, stageWidth*.56, stageHeight*.27, '#efb2c4c9');
    shade(w/2, stageTop+stageHeight*.86, stageWidth*.25, stageHeight*.058, '#9f525b72');
    shade(stageLeft+stageWidth*.121, stageTop+stageHeight*.88, stageWidth*.085, stageHeight*.046, '#9f525b62');
    const [bunny, melody, kitty] = friends;
    drawFriend(bunny);
    drawFriend(melody);
    paint(stage, stageLeft, stageTop, stageWidth);
    const stageStyles = getComputedStyle(document.querySelector('.stage'));
    if (!document.querySelector('.age-mark').hidden) drawCakeAge(birthday.age);
    drawFriend(kitty);
    ctx.save();
    ctx.font = '870 48px ' + font;
    ctx.fillStyle = '#c01d50';
    ctx.textBaseline = 'middle';
    ctx.fillText(birthday.monogram, w/2, stageTop + stageHeight * phone(stageStyles, 'mark-top'));
    ctx.restore();
    const flameWidth = stageWidth * phone(stageStyles, 'flame-width');
    const flameHeight = flameWidth * flame.naturalHeight / flame.naturalWidth;
    for (const wick of ['wick-one', 'wick-eight']) {
      const pin = stageLeft + stageWidth * phone(stageStyles, wick);
      const base = stageTop + stageHeight * phone(stageStyles, 'wick-top');
      const middle = base - flameHeight / 2;
      const glow = ctx.createRadialGradient(pin, middle, 0, pin, middle, flameHeight);
      glow.addColorStop(0, '#ffad2480');
      glow.addColorStop(1, '#ffb73800');
      ctx.fillStyle = glow;
      ctx.fillRect(pin-flameHeight, middle-flameHeight, 2*flameHeight, 2*flameHeight);
      paint(flame, pin-flameWidth/2, base-flameHeight, flameWidth);
    }

    ctx.save();
    ctx.fillStyle = '#fffaf6';
    ctx.shadowColor = '#be577842';
    ctx.shadowOffsetY = 13;
    ctx.shadowBlur = 37;
    roundedRect(49, panelTop, w-98, h-panelTop-66, 45);
    ctx.fill();
    ctx.restore();
    ctx.save();
    ctx.strokeStyle = '#f6afbf';
    ctx.lineWidth = 3;
    ctx.setLineDash([8, 12]);
    ctx.lineCap = 'round';
    roundedRect(69, panelTop+20, w-138, h-panelTop-106, 32);
    ctx.stroke();
    ctx.restore();
    paint('.mail', 463, panelTop-42, 154);

    ctx.textAlign = 'left';
    ctx.fillStyle = '#653647';
    ctx.font = '500 39px ' + font;
    let y = panelTop+128;
    for (const lines of rows) {
      for (const line of lines) {
        ctx.fillText(line, 125, y, 839);
        y += leading;
      }
      y += gap;
    }
    y += signatureGap;
    ctx.textAlign = 'right';
    ctx.font = '750 41px ' + font;
    ctx.fillStyle = '#a92b57';
    const nameWidth = Math.min(ctx.measureText(birthday.signature).width, 725);
    paint('.title-heart.first', 895-nameWidth, y-41, 47);
    ctx.fillText(birthday.signature, 956, y, 725);
    if (nameWidth < 461) {
      let left = 130;
      for (const [friend, height] of [['bunny',99],['melody',124],['kitty',83]]) {
        const portrait = document.querySelector('[data-portrait="' + friend + '"]');
        const width = height * portrait.naturalWidth / portrait.naturalHeight;
        paint(portrait,left,y+29-height,width);
        left += width+4;
      }
    }
    return new Promise((resolve, reject) => {
      canvas.toBlob(blob => {
        if (blob) resolve(URL.createObjectURL(blob));
        else reject(new Error('图片生成失败'));
      }, 'image/png');
    });
  }

  make.addEventListener('click', async () => {
    if (make.disabled) return;
    status.textContent = '';
    make.disabled = true;
    make.setAttribute('aria-busy', 'true');
    const label = make.querySelector('span');
    label.textContent = '正在制作…';
    try {
      if (!link.hasAttribute('href')) {
        photo.src = await drawCard();
        await photo.decode();
        preview.append(photo);
        link.href = photo.src;
      }
      if (document.getElementById('letter').open) {
        dialog.showModal();
        preview.scrollTop = 0;
      }
    } catch {
      status.textContent = '这次没能生成图片。可以再试一次，也可以截图保留这封信。';
    } finally {
      make.disabled = false;
      make.removeAttribute('aria-busy');
      label.textContent = link.hasAttribute('href') ? '查看生日卡' : '重新制作';
    }
  });
  dialog.querySelector('.close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const rect = dialog.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right ||
        event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
  });
  dialog.addEventListener('close', () => make.focus({preventScroll: true}));
})();
