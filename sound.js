// 背景曲使用本地音频，交互音效在用户首次触摸后合成。
class BirthdaySound {
  constructor(song, button) {
    this.song = song;
    this.button = button;
    this.wanted = false;
    this.touched = false;
    this.listening = false;
    this.soft = false;
    this.ctx = null;
    this.updateVolume();
    button.addEventListener('click', () => {
      this.touched = true;
      this.wanted = !this.wanted;
      this.sync();
    });
    for (const event of ['play', 'playing', 'pause', 'error']) {
      song.addEventListener(event, () => this.label());
    }
    document.addEventListener('visibilitychange', () => this.sync());
    window.addEventListener('pagehide', () => this.silence());
    window.addEventListener('pageshow', () => this.sync());
  }

  start() {
    if (this.touched) return;
    this.touched = true;
    this.wanted = true;
    this.sync();
  }

  context() {
    const Audio = window.AudioContext || window.webkitAudioContext;
    if (!Audio) return null;
    if (!this.ctx) {
      this.ctx = new Audio();
      this.output = this.ctx.createGain();
      this.output.gain.value = this.wanted ? 1 : 0;
      this.output.connect(this.ctx.destination);
    }
    if (this.ctx.state === 'suspended') this.ctx.resume().catch(() => {});
    return this.ctx;
  }

  label() {
    const active = this.wanted && !this.song.paused;
    const label = this.listening ? '吹气时音乐已暂停' : active ? '暂停音乐' : '播放音乐';
    this.button.setAttribute('aria-pressed', String(active));
    this.button.setAttribute('aria-label', label + '，按 M 键切换');
    this.button.title = label + '（按 M 键切换）';
  }

  updateVolume() {
    this.song.volume = this.soft ? .31 : .53;
  }

  silence() {
    this.song.pause();
    if (this.output) this.output.gain.value = 0;
  }

  sync() {
    if (!this.wanted || document.hidden || this.listening) {
      this.silence();
    } else {
      // 保留浏览器要求的用户手势，不能在异步回调里首次启动音乐。
      const attempt = this.song.play();
      attempt?.catch((error) => {
        if (error.name === 'AbortError' || this.listening || document.hidden) return;
        this.wanted = false;
        this.label();
      });
      try {
        if (this.context()) this.output.gain.value = 1;
      } catch {
        // 不支持音效的浏览器仍能用原生播放器播放背景曲。
      }
    }
    this.button.disabled = this.listening;
    this.label();
  }

  notes(pitches, interval = .086, volume = .046) {
    if (!this.wanted || !this.ctx || this.listening || document.hidden) return;
    const now = this.ctx.currentTime;
    pitches.forEach((pitch, index) => {
      const start = now + index * interval;
      for (const [ratio, amp] of [[1, 1], [2.005, .18], [3.994, .06]]) {
        const oscillator = this.ctx.createOscillator();
        const gain = this.ctx.createGain();
        const envelope = gain.gain;
        const end = start + 1.55 / Math.sqrt(ratio);
        oscillator.frequency.value = 440 * 2 ** ((pitch - 69) / 12) * ratio;
        envelope.setValueAtTime(0, start);
        envelope.linearRampToValueAtTime(amp * volume, start + .008);
        envelope.exponentialRampToValueAtTime(.00001, end);
        oscillator.connect(gain).connect(this.output);
        oscillator.start(start);
        oscillator.stop(end + .02);
      }
    });
  }

  breeze() {
    if (!this.wanted || !this.ctx || document.hidden) return;
    const ctx = this.ctx;
    const buffer = ctx.createBuffer(1, Math.floor(ctx.sampleRate * .72), ctx.sampleRate);
    const samples = buffer.getChannelData(0);
    for (let i = 0; i < samples.length; i++) samples[i] = Math.random() * 2 - 1;
    const source = ctx.createBufferSource();
    const tone = ctx.createBiquadFilter();
    const gain = ctx.createGain();
    const t = ctx.currentTime;
    source.buffer = buffer;
    tone.type = 'bandpass';
    tone.Q.value = .53;
    tone.frequency.setValueAtTime(450, t);
    tone.frequency.exponentialRampToValueAtTime(1630, t + .18);
    tone.frequency.exponentialRampToValueAtTime(340, t + .65);
    gain.gain.setValueAtTime(0, t);
    gain.gain.linearRampToValueAtTime(.084, t + .14);
    gain.gain.exponentialRampToValueAtTime(.0001, t + .7);
    source.connect(tone).connect(gain).connect(this.output);
    source.start();
  }
}

// 只在明确点选麦克风后分析实时音量，结束或离开时立即释放音轨。
class BreathInput {
  constructor(sound, button, message, onBlow) {
    this.sound = sound;
    this.button = button;
    this.message = message;
    this.onBlow = onBlow;
    this.token = 0;
    this.available = Boolean(window.isSecureContext && navigator.mediaDevices?.getUserMedia &&
      (window.AudioContext || window.webkitAudioContext));
    button.addEventListener('click', () => this.active ? this.stop() : this.listen());
    window.addEventListener('pagehide', () => {
      if (this.active) this.stop();
    });
    document.addEventListener('visibilitychange', () => {
      if (document.hidden && this.active) this.stop();
    });
  }

  stop(reason = '') {
    this.token++;
    this.active = false;
    clearTimeout(this.timeout);
    cancelAnimationFrame(this.frame);
    this.source?.disconnect();
    this.source = null;
    this.stream?.getTracks().forEach(track => track.stop());
    this.stream = null;
    if (this.sound.listening) {
      this.sound.listening = false;
      this.sound.sync();
    }
    this.button.querySelector('span').textContent = '试试对着麦克风吹气';
    this.button.removeAttribute('aria-pressed');
    this.message.hidden = !reason;
    this.message.textContent = reason;
    this.button.hidden = Boolean(reason) || !this.available;
    this.button.style.removeProperty('--level');
  }

  async listen() {
    const token = ++this.token;
    this.active = true;
    this.button.querySelector('span').textContent = '正在等麦克风许可，点此取消';
    this.button.setAttribute('aria-pressed', 'true');
    this.timeout = setTimeout(() => this.stop('也可以直接点上面的按钮吹灭蜡烛'), 24000);
    try {
      const ctx = this.sound.context();
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: false, autoGainControl: false }
      });
      if (token !== this.token || document.hidden) {
        stream.getTracks().forEach(track => track.stop());
        return;
      }
      this.stream = stream;
      this.sound.listening = true;
      this.sound.sync();
      this.source = ctx.createMediaStreamSource(stream);
      const analyser = ctx.createAnalyser();
      analyser.fftSize = 2048;
      this.source.connect(analyser);
      this.button.querySelector('span').textContent = '对着麦克风吹一口气，点此取消';
      clearTimeout(this.timeout);
      this.timeout = setTimeout(() => this.stop('没听到吹气声，点上面的按钮也能吹灭哦'), 12000);
      const buffer = new Float32Array(analyser.fftSize);
      const start = performance.now();
      let strength = 0;
      let last = start;
      let ambient = .006;
      const measure = (now) => {
        if (token !== this.token) return;
        analyser.getFloatTimeDomainData(buffer);
        let power = 0;
        for (const v of buffer) power += v * v;
        const rms = Math.sqrt(power / buffer.length);
        const elapsed = Math.min(60, now - last);
        last = now;
        if (now - start < 310) {
          ambient = Math.min(.042, ambient * .75 + rms * .25);
        } else {
          const threshold = Math.max(.032, ambient * 2.5);
          strength = Math.max(0, strength + (rms > threshold ? elapsed : -elapsed * 1.6));
          this.button.style.setProperty('--level', String(Math.min(1, rms / threshold)));
          if (strength > 182) {
            this.stop();
            this.onBlow();
            return;
          }
        }
        this.frame = requestAnimationFrame(measure);
      };
      this.frame = requestAnimationFrame(measure);
    } catch {
      if (token === this.token) this.stop('麦克风没有开启，点上面的按钮也能吹灭哦');
    }
  }
}
