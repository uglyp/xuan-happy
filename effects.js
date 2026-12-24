// 背层承载烟花，前层承载纸屑、星光和从蜡烛飞出去的光点。
const randomBetween = (min, max) => min + Math.random() * (max - min);
const fullTurn = Math.PI * 2;
const randomItem = list => list[Math.floor(Math.random() * list.length)];
const clamp01 = value => Math.max(0, Math.min(1, value));

class BirthdayEffects {
  constructor(back, front, reducedMotion) {
    this.back = back.getContext('2d');
    this.front = front.getContext('2d');
    this.surface = front;
    this.reducedMotion = reducedMotion;
    this.tasks = [];
    this.sprites = new Map();
    this.gold = ['#ffe4a1', '#ffb857', '#fffde5'];
    this.rose = ['#ff75a6', '#ff69ac', '#ffd9ef', '#ff4778'];
    this.violet = ['#a9a1ff', '#ea8cff', '#ffd6f4'];
    this.mint = ['#78e9fa', '#9affda', '#fffed5'];
    this.tints = ['#ff4077', '#ff98b7', '#ffda58', '#b9b7ff', '#70dbde', '#fff5de'];
    this.frame = 0;
    this.heart = new Path2D('M0 7 C-17 -3 -5 -13 0 -6 C5 -13 17 -3 0 7Z');
    this.star = new Path2D('M0 -9 Q1 -1 8 0 Q1 1 0 9 Q-1 1 -8 0 Q-1 -1 0 -9Z');
    this.resize = () => {
      const width = Math.max(1, front.clientWidth);
      const height = Math.max(1, front.clientHeight);
      const ratio = Math.min(window.devicePixelRatio || 1, 2, 2200 / Math.max(width, height));
      if (width === this.width && height === this.height && ratio === this.ratio) return;
      this.width = width;
      this.height = height;
      this.ratio = ratio;
      this.unit = Math.min(this.width * .92, this.height, 1260);
      for (const ctx of [this.back, this.front]) {
        if (!ctx) continue;
        ctx.canvas.width = Math.max(1, Math.floor(width * ratio));
        ctx.canvas.height = Math.max(1, Math.floor(height * ratio));
        ctx.setTransform(ctx.canvas.width / width, 0, 0, ctx.canvas.height / height, 0, 0);
      }
    };
    this.resize();
    window.addEventListener('resize', this.resize);
    if (window.ResizeObserver) new ResizeObserver(this.resize).observe(front);
    this.tick = this.tick.bind(this);
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) this.clear();
    });
    reducedMotion.addEventListener?.('change', () => this.clear());
  }

  position(clientX, clientY) {
    const rect = this.surface.getBoundingClientRect();
    return [(clientX - rect.left) / (rect.width || 1), (clientY - rect.top) / (rect.height || 1)];
  }

  // 光晕按颜色缓存，绘制每一帧时只改变大小和亮度。
  light(ctx, x, y, r, color, intensity) {
    if (intensity < .004 || r <= 0) return;
    let sprite = this.sprites.get(color);
    if (!sprite) {
      sprite = document.createElement('canvas');
      sprite.width = sprite.height = 96;
      const paint = sprite.getContext('2d');
      const glow = paint.createRadialGradient(48, 48, 0, 48, 48, 48);
      for (const [point, shade] of [[0, '#fffefc'], [.094, color], [.21, color+'96'], [.44, color+'34'], [1, color+'00']]) {
        glow.addColorStop(point, shade);
      }
      paint.fillStyle = glow;
      paint.fillRect(0, 0, 96, 96);
      this.sprites.set(color, sprite);
    }
    ctx.globalAlpha = clamp01(intensity);
    ctx.drawImage(sprite, x - r, y - r, 2 * r, 2 * r);
  }

  clear() {
    this.tasks = [];
    this.pointer = null;
    cancelAnimationFrame(this.frame);
    this.frame = 0;
    for (const ctx of [this.front, this.back]) ctx?.clearRect(0, 0, this.width, this.height);
  }

  decorate(layer) {
    // 此处只生成一次，星屑在合成层独立飘落，空闲时无需刷新全屏画布。
    for (let i = 0; i < 44; i++) {
      const mote = document.createElement('i');
      const duration = randomBetween(8.5, 17);
      mote.style.setProperty('--fall', duration + 's');
      mote.style.setProperty('--offset', -duration * ((i*.38197) % 1) + 's');
      mote.style.setProperty('--x', ((i * 73.51 + 4) % 100) + '%');
      mote.style.setProperty('--swing', randomBetween(-6, 6) + 'vmin');
      mote.style.setProperty('--size', randomBetween(6, 16) + 'px');
      layer.append(mote);
    }
  }

  trace(clientX, clientY) {
    if (this.reducedMotion.matches || document.hidden) return;
    const now = performance.now();
    const prev = this.pointer;
    if (prev && (now - prev.time < 26 || Math.hypot(clientX-prev.x, clientY-prev.y) < 7)) return;
    this.pointer = { x: clientX, y: clientY, time: now };
    const [left, top] = this.position(clientX, clientY);
    const ctx = this.front;
    const color = randomItem(['#fff3bd', '#ff78ac', '#ffb736', '#ffffff']);
    const shape = Math.random() < .21 ? this.heart : this.star;
    const curl = randomBetween(-18,18);
    const scale = randomBetween(.33, .95);
    this.schedule(0, .62, (_, f) => {
      ctx.save();
      const k = (1-f)**.78;
      ctx.translate(this.width*left+curl*f, this.height*top-32*f+12*f*f);
      this.light(ctx,0,0,24*k,color,k*.65);
      ctx.rotate(f*curl*.14);
      ctx.scale(scale*k, scale*k);
      ctx.globalAlpha = k;
      ctx.fillStyle = color;
      ctx.fill(shape);
      ctx.restore();
    });
  }

  schedule(delay, duration, draw, stationary = false) {
    if ((this.reducedMotion.matches && !stationary) || document.hidden || !this.front || !this.back) return;
    this.tasks.push({ start: performance.now() + delay * 1000, duration, draw });
    if (this.tasks.length > 42) this.tasks.shift();
    if (!this.frame) this.frame = requestAnimationFrame(this.tick);
  }

  tick(now) {
    this.front.clearRect(0, 0, this.width, this.height);
    if (!this.reducedMotion.matches) this.back.clearRect(0, 0, this.width, this.height);
    this.tasks = this.tasks.filter(task => {
      const time = (now - task.start) / 1000;
      if (time >= task.duration) return false;
      if (time >= 0) task.draw(time, time / task.duration);
      return true;
    });
    this.frame = this.tasks.length ? requestAnimationFrame(this.tick) : 0;
  }

  trail(start, end, delay, duration, curl, tint) {
    const ctx = this.front;
    const at = t => {
      const phase = clamp01(t);
      const u = 1 - (1 - phase) ** 1.64;
      return [
        (start[0] + (end[0] - start[0]) * u) * this.width + Math.sin(phase * Math.PI * 1.45) * curl * (1 - phase) * this.unit,
        (start[1] + (end[1] - start[1]) * u) * this.height
      ];
    };
    this.schedule(delay, duration + .4, (time) => {
      const glowScale = Math.min(1, this.unit / 640);
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      for (let k = 64; k >= 0; k--) {
        const t = (time - k * .006) / duration;
        if (t < 0 || t > 1) continue;
        const [x, y] = at(t);
        const fraction = k / 64;
        const jitter = this.unit * fraction * .014;
        const sx = x + jitter * Math.sin(13.41 * k + t * 8);
        const sy = y + jitter * Math.cos(17.33 * k + t * 4);
        this.light(ctx, sx, sy, (1 - fraction) * 7 + 2, tint, (1 - fraction) * .88);
        if (k === 0) {
          this.light(ctx, x, y, 25 * glowScale, tint, .85);
          this.light(ctx, x, y, 62 * glowScale, tint, .22);
        }
      }
      ctx.restore();
    });
  }

  // 烟火粒子带有空气阻力、重力和亮度衰减，轨迹与刷新率无关。
  burst(x, y, radius, colors, delay = 0, shape = 'round') {
    const heart = shape === 'heart';
    const n = heart ? 172 : this.width < 600 ? 65 : 98;
    const particles = [];
    for (let i = 0; i < n; i++) {
      const theta = fullTurn * (i + Math.random() * .4) / n;
      const length = heart ? randomBetween(.945, 1.045) : Math.random() < .68 ? randomBetween(.8, 1.04) : randomBetween(.3, .84);
      const dx = heart ? Math.sin(theta) ** 3 : Math.cos(theta);
      const dy = heart ? -(13 * Math.cos(theta) - 5 * Math.cos(2*theta) - 2 * Math.cos(3*theta) - Math.cos(4*theta) + 2.4) / 16 : Math.sin(theta);
      particles.push({
        dx: dx * length, dy: dy * length,
        life: heart ? randomBetween(1.82, 2.69) : randomBetween(1.04, 2.26),
        size: randomBetween(.58, 1.24), speed: heart ? 5 : randomBetween(2.5, 4.1),
        color: randomItem(colors), phase: Math.random() * fullTurn, bright: i % 7 === 0
      });
    }
    const ctx = this.back;
    const paint = (time) => {
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      ctx.lineCap = 'round';
      const centerX = this.width * x;
      const centerY = this.height * y;
      const size = this.unit * radius;
      this.light(ctx, centerX, centerY, size * 1.75, colors[0], .28 * Math.exp(-time * 2.55));
      this.light(ctx, centerX, centerY, size * .48, '#ffead2', .99 * Math.exp(-time * 10));
      for (const p of particles) {
        const age = time / p.life;
        if (age >= 1) continue;
        const glow = .69 + .31 * Math.sin(22*time + p.phase);
        const alpha = Math.min(1, (1 - age) * 2.2) * glow;
        const dist = (1 - Math.exp(-time * p.speed)) * size;
        const g = (heart ? .026 : .156) * size;
        const hx = centerX + dist * p.dx;
        const hy = centerY + dist * p.dy + g * time * time;
        const prev = Math.max(0, time - .12 * (1 + age));
        const past = (1 - Math.exp(-prev * p.speed)) * size;
        const tx = centerX + past * p.dx;
        const ty = centerY + past * p.dy + g * prev * prev;
        ctx.strokeStyle = p.color;
        ctx.lineWidth = p.size * 1.8;
        ctx.globalAlpha = alpha * .8;
        ctx.beginPath();
        ctx.moveTo(hx, hy);
        ctx.lineTo((hx + tx) / 2, (hy + ty) / 2);
        ctx.stroke();
        ctx.globalAlpha = alpha * .36;
        ctx.lineTo(tx, ty);
        ctx.stroke();
        this.light(ctx, hx, hy, p.size * (p.bright ? 15 : 8.4), p.color, alpha * .94);
        if (p.bright) {
          ctx.save();
          ctx.translate(hx, hy);
          const sparkle = .29 + glow * .42;
          ctx.scale(sparkle, sparkle);
          ctx.fillStyle = '#fff8df';
          ctx.globalAlpha = alpha;
          ctx.fill(this.star);
          ctx.restore();
        }
      }
      ctx.restore();
    };
    if (this.reducedMotion.matches) {
      if (ctx) paint(.85);
    } else {
      this.schedule(delay, 2.71, paint);
    }
  }

  // 把年龄采样成亮点，让烟花中的数字也跟随 URL 参数变化。
  ageText(text, y, delay) {
    this.lettering(this.textPoints(text, 98), y, delay);
  }

  textPoints(text, maxWidth = 98) {
    const stamp = document.createElement('canvas');
    stamp.width = stamp.height = 128;
    const brush = stamp.getContext('2d');
    if (!brush) return [];
    const family = getComputedStyle(document.body).fontFamily;
    let size = 96;
    brush.textAlign = 'center';
    brush.textBaseline = 'middle';
    do {
      brush.font = '680 ' + size + 'px ' + family;
      size -= 2;
    } while (brush.measureText(text).width > maxWidth && size > 18);
    brush.font = '680 ' + (size + 2) + 'px ' + family;
    brush.fillStyle = '#fff';
    brush.fillText(text, 64, 64);
    const pixels = brush.getImageData(0, 0, 128, 128).data;
    const points = [];
    for (let row = 0; row < 128; row += 4) {
      for (let column = 0; column < 128; column += 4) {
        if (pixels[(row * 128 + column) * 4 + 3] > 126) {
          points.push([(column - 64) / 72, (row - 64) / 72]);
        }
      }
    }
    return points;
  }

  lettering(points, center, delay) {
    const seeds = points.map(([horizontal, vertical], index) => ({
      horizontal, vertical, color: randomItem(this.gold), wait: index/points.length * .32,
      phase: Math.random()*fullTurn, drift: randomBetween(-1,1), size: randomBetween(.69,1.26)
    }));
    const ctx = this.back;
    this.schedule(delay, 2.37, (time) => {
      const scale = this.unit * .128;
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      for (const seed of seeds) {
        const life = time-seed.wait;
        if (life < 0) continue;
        const fly = Math.max(0, life - 1.27) ** 2;
        const intensity = clamp01(life * 8) * clamp01((1.93-life)*2) * (.74 + .26*Math.cos(time*11+seed.phase));
        const left = this.width/2+scale*(seed.horizontal+fly*seed.drift);
        const top = this.height*center+scale*(seed.vertical+fly*(1.6+seed.drift));
        this.light(ctx, left, top, seed.size * Math.max(6,scale*.137), seed.color, intensity);
        this.light(ctx, left, top, seed.size * Math.max(2,scale*.033), '#fffdea', intensity);
      }
      ctx.restore();
    });
  }

  dedication(nickname, delay = 0) {
    const portrait = this.width < this.height;
    const center = portrait ? .285 : .209;
    if (this.reducedMotion.matches) {
      const ctx = this.back;
      if (!ctx) return;
      ctx.save();
      const family = getComputedStyle(document.body).fontFamily;
      let size = this.unit * .073;
      ctx.font = '760 ' + size + 'px ' + family;
      while (ctx.measureText(nickname).width > this.width * .18 && size > 18) {
        size -= 1;
        ctx.font = '760 ' + size + 'px ' + family;
      }
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.shadowColor = '#ffbb48';
      ctx.shadowBlur = 12;
      ctx.fillStyle = '#fff4c4';
      ctx.fillText(nickname, this.width/2, this.height*(portrait ? .338 : .281));
      ctx.restore();
      return;
    }
    const points = this.textPoints(nickname, 98);
    this.burst(.5,center,portrait ? .264 : .213,this.rose,delay,'heart');
    this.lettering(points,center-.006,delay+.13);
  }

  confetti(delay = 0) {
    const count = this.width < 600 ? 96 : 174;
    const paper = Array.from({ length: count }, (_, i) => ({
      x: Math.random(), speed: randomBetween(.74, 1.26), width: randomBetween(.53, 1.16),
      rotation: randomBetween(-4, 4), phase: randomBetween(0, fullTurn), wait: Math.random() * 1.6,
      tint: randomItem(this.tints), path: i % 9 === 0 ? this.heart : i % 11 === 0 ? this.star : null
    }));
    const ctx = this.front;
    this.schedule(delay, 5.3, time => {
      ctx.save();
      const size = Math.min(this.width / 552, 1.25);
      for (const p of paper) {
        const t = (time - p.wait)*p.speed;
        if (t < 0 || t > 4.2) continue;
        const y = -.05 + t*.237 + .036*t*t;
        const x = p.x * this.width + Math.sin(t*3+p.phase)*this.unit*.067;
        if (y > 1.05) continue;
        ctx.save();
        ctx.translate(x, y*this.height);
        ctx.rotate(p.phase+p.rotation*t);
        ctx.scale(size*p.width*Math.sin(p.phase + t*6),size*p.width);
        ctx.fillStyle = p.tint;
        ctx.globalAlpha = clamp01((5.3-time)/1.5)*.89;
        if (p.path) ctx.fill(p.path);
        else ctx.fillRect(-3, -6, 6, 12);
        ctx.restore();
      }
      ctx.restore();
    });
  }

  sprinkle(left, top, hearts = false, delay = 0, bubble = null) {
    const ctx = this.front;
    const stationary = this.reducedMotion.matches;
    if (stationary && !hearts) return;
    const sprinkles = Array.from({ length: stationary ? 1 : hearts ? 16 : 11 }, (_, index) => ({
      phase: (Math.random()+index)*2.4,
      tint: stationary ? '#ff4778' : randomItem(hearts ? this.rose : this.gold),
      scale: randomBetween(.42,1.14), distance: randomBetween(.45, 1),
      shape: hearts && (stationary || index%2) ? this.heart : this.star
    }));
    this.schedule(delay, stationary ? .54 : hearts ? 1.42 : .95, (_, progress) => {
      const spread = stationary ? 0 : Math.min(this.unit*(hearts ? .13 : .16), hearts ? 120 : 147);
      const inset = spread + 12;
      const originX = this.width*left;
      const originY = this.height*top;
      const rise = hearts ? Math.min(this.unit*.17, 96) : 24;
      const targetX = hearts ? Math.max(inset, Math.min(this.width-inset, originX)) : originX;
      const targetY = hearts ? Math.max(inset, Math.min(this.height-inset, originY-(stationary ? 0 : rise))) : originY-rise;
      const travel = stationary ? 1 : 1-(1-progress)**3;
      const alpha = Math.sin(progress*Math.PI)**.59;
      ctx.save();
      if (bubble?.classList.contains('show')) {
        // 让爱心从对白后面飘过，保持文字清晰。
        const rect = bubble.getBoundingClientRect();
        const canvas = this.surface.getBoundingClientRect();
        const scaleX = this.width / canvas.width;
        const scaleY = this.height / canvas.height;
        const hole = [(rect.left-canvas.left)*scaleX, (rect.top-canvas.top)*scaleY, rect.width*scaleX, rect.height*scaleY];
        ctx.beginPath();
        ctx.rect(0, 0, this.width, this.height);
        if (ctx.roundRect) ctx.roundRect(...hole, 22);
        else ctx.rect(...hole);
        ctx.clip('evenodd');
      }
      for (const particle of sprinkles) {
        const distance = travel*spread*particle.distance;
        const px = originX + (targetX-originX)*travel + Math.cos(particle.phase)*distance;
        const py = originY + (targetY-originY)*(hearts ? travel : progress) + Math.sin(particle.phase)*distance;
        if (!stationary) this.light(ctx,px,py,15,particle.tint,.3*alpha);
        ctx.save();
        ctx.globalAlpha = alpha;
        ctx.translate(px,py);
        const scale = stationary ? 1 : alpha*particle.scale;
        ctx.scale(scale,scale);
        if (!stationary) ctx.rotate(Math.sin(particle.phase+progress*3)*.53);
        ctx.fillStyle = particle.tint;
        ctx.fill(particle.shape);
        ctx.restore();
      }
      ctx.restore();
    }, stationary);
  }

  send(x, y) {
    const colors = randomItem([this.gold, this.rose, this.mint, this.violet]);
    if (this.reducedMotion.matches) this.clear();
    this.trail([x-.08, .94], [x,y], 0,.46,.17,colors[0]);
    this.burst(x,y,randomBetween(.107,.211),colors,.43,Math.random()<.27 ? 'heart' : 'round');
  }

  encore() {
    const side = Math.random() < .5 ? 1 : -1;
    const portrait = this.width < this.height;
    const x = .5 + side * (portrait ? .26 : .32);
    const y = portrait ? .342 : .276;
    const shade = randomItem([this.violet, this.rose, this.gold, this.mint]);
    this.trail([x + .09*side,.74], [x,y], 0,.63,-side*.11,shade[0]);
    this.burst(x,y,.16,shade,.61, Math.random()<.52 ? 'heart' : 'round');
  }

  celebrate(wicks, age, nickname) {
    this.clear();
    if (this.reducedMotion.matches) {
      this.burst(.18,.33,.142,this.gold);
      this.burst(.82,.33,.15,this.rose,0,'heart');
      this.dedication(nickname);
      return;
    }
    const center = this.width < this.height ? .285 : .209;
    const left = this.width < this.height ? .18 : .192;
    this.trail(wicks[0], [.5,center], .15,.94,-.22,this.gold[0]);
    this.trail(wicks[1], [.5,center], .29,.8,.22,this.gold[0]);
    this.burst(left,.26,.171,this.gold,.71);
    this.burst(1-left,.245,.174,this.violet,.896);
    this.burst(.5,center,this.width < this.height ? .264 : .213,this.rose,1.036,'heart');
    this.ageText(age,center,1.14);
    this.dedication(nickname,3.04);
    this.burst(.094,.5,.127,this.rose,1.67);
    this.burst(.911,.476,.147,this.mint,1.93);
    this.burst(left+.063,.13,.114,this.violet,2.52);
    this.burst(.916-left,.122,.106,this.gold,2.74);
    this.burst(left,.34,.152,this.gold,3.82);
    this.burst(1-left,.33,.166,this.rose,4.01,'heart');
    this.confetti(4.32);
  }
}
