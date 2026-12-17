// 用与舞台相同的画面和文案制作长图。所有图像都在本机合成。
(() => {
  'use strict';
  const make = document.getElementById('save');
  const dialog = document.getElementById('keepsake');
  const photo = new Image();
  photo.className = 'postcard';
  photo.alt = '小兔和草莓蛋糕陪着你的十八岁生日信';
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
    const [stage, sky, lights, flame] = await Promise.all([
      loadImage(picture.querySelector('source').srcset),
      loadImage('assets/phone-sky.webp'),
      loadImage('assets/lights.webp'),
      loadImage('assets/flame.webp'),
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
    const h = canvas.height = 1160 + body;
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(sky, 0, 0, w, h);
    const paint = (src, x, y, width) => {
      const img = typeof src === 'string' ? document.querySelector(src) : src;
      ctx.drawImage(img, x, y, width, width * img.naturalHeight / img.naturalWidth);
    };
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
    ctx.fillText(document.getElementById('letter-title').textContent, 540, 293);
    paint('.title-heart.first', 270, 244, 55);
    paint('.title-heart.last', 758, 242, 55);
    paint('.bouquet.left img', -30, 246, 250);
    paint('.bouquet.right img', 815, 244, 275);
    paint(stage, -78, 222, 1236);
    for (const x of [.4742, .5516]) {
      const pin = 1236*x-78;
      const base = 222 + 1236*.63*.253;
      const glow = ctx.createRadialGradient(pin, base-30, 0, pin, base-30, 63);
      glow.addColorStop(0, '#ffad24ca');
      glow.addColorStop(1, '#ffb73800');
      ctx.fillStyle = glow;
      ctx.fillRect(pin-64,base-94,128,128);
      paint(flame, pin-18, base-65, 36);
    }

    ctx.save();
    ctx.fillStyle = '#fffaf6';
    ctx.shadowColor = '#be577842';
    ctx.shadowOffsetY = 13;
    ctx.shadowBlur = 37;
    ctx.beginPath();
    ctx.roundRect(49, 892, w-98, h-958, 45);
    ctx.fill();
    ctx.restore();
    ctx.save();
    ctx.strokeStyle = '#f6afbf';
    ctx.lineWidth = 3;
    ctx.setLineDash([8, 12]);
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.roundRect(69, 912, w-138, h-998, 32);
    ctx.stroke();
    ctx.restore();
    paint('.mail', 463, 850, 154);

    ctx.textAlign = 'left';
    ctx.fillStyle = '#653647';
    ctx.font = '500 39px ' + font;
    let y = 1020;
    for (const lines of rows) {
      for (const line of lines) {
        ctx.fillText(line, 125, y, 839);
        y += leading;
      }
      y += gap;
    }
    ctx.textAlign = 'right';
    ctx.font = '750 41px ' + font;
    ctx.fillStyle = '#a92b57';
    const nameWidth = Math.min(ctx.measureText(birthday.signature).width, 725);
    paint('.title-heart.first', 895-nameWidth, y-41, 47);
    ctx.fillText(birthday.signature, 956, y, 725);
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
        dialog.prepend(photo);
        link.href = photo.src;
      }
      if (document.getElementById('letter').open) dialog.showModal();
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
