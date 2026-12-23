/* Sky Island only. Carefree — Kevin MacLeod, CC BY 4.0. */
(() => {
  'use strict';
  const audio = document.getElementById('skyMusic');
  const button = document.getElementById('musicToggle');
  const panel = document.getElementById('musicDialog');
  const slider = document.getElementById('musicVolume');
  const level = document.getElementById('musicLevel');
  const status = document.getElementById('musicStatus');
  let context, gain, source, wanted = false, pending = false, request = 0, volume = .25;
  let mediaReady = false;
  const playingText = '循环播放中 · 切换标签页或 App 不会主动暂停。';
  const pausedText = '已暂停 · 点「♪ 音乐」或系统播放按钮继续。';
  try {
    const saved = localStorage.getItem('skyMusicVolume');
    if (saved !== null && Number.isFinite(Number(saved))) volume = Math.max(0, Math.min(1, Number(saved)));
  } catch {}
  function isPlaying() {
    return wanted && !audio.paused && (!context || context.state === 'running');
  }
  function paint() {
    const playing = isPlaying();
    button.textContent = pending ? '♪ 取消加载' : playing ? '♪ 暂停' : '♪ 音乐';
    button.setAttribute('aria-pressed', String(wanted));
    button.setAttribute('aria-label', pending ? '取消音乐加载' : playing ? '暂停空岛音乐' : '播放空岛音乐');
    if (mediaReady) {
      try { navigator.mediaSession.playbackState = playing ? 'playing' : 'paused'; } catch {}
    }
  }
  function setVolume() {
    slider.value = Math.round(volume * 100);
    slider.disabled = false;
    slider.title = '';
    level.textContent = slider.value + '%';
    if (gain) gain.gain.setValueAtTime(volume, context.currentTime);
    else {
      audio.volume = volume;
      // Older iOS only permits device-volume controls for native audio.
      if (Math.abs(audio.volume - volume) > .01) {
        slider.disabled = true;
        slider.title = '请用设备音量键或控制中心调整';
        level.textContent = '请用设备音量键调整';
      }
    }
  }
  function preparePlayback() {
    let playbackSession = false;
    try {
      if (navigator.audioSession) {
        navigator.audioSession.type = 'playback';
        playbackSession = navigator.audioSession.type === 'playback';
      }
    } catch {}
    const AudioContext = window.AudioContext || window.webkitAudioContext;
    // Use Web Audio volume only when Safari can explicitly keep it in the
    // playback category. Otherwise keep the native <audio> background path.
    if (!context && playbackSession && AudioContext) {
      context = new AudioContext();
      gain = context.createGain();
      source = context.createMediaElementSource(audio);
      source.connect(gain);
      gain.connect(context.destination);
      audio.volume = 1;
      context.addEventListener('statechange', () => {
        if (wanted && !pending) status.textContent = isPlaying() ? playingText : '音乐被系统暂时中断 · 点播放可继续。';
        paint();
      });
    }
    if (!mediaReady && navigator.mediaSession) {
      mediaReady = true;
      try {
        if (window.MediaMetadata) navigator.mediaSession.metadata = new window.MediaMetadata({
          title: 'Sky Island · Carefree', artist: 'Kevin MacLeod', album: 'Island Adventures'
        });
      } catch {}
      for (const [action, handler] of [
        ['play', () => playMusic()],
        ['pause', () => window.pauseSkyMusic()],
        ['stop', () => window.pauseSkyMusic()]
      ]) {
        try { navigator.mediaSession.setActionHandler(action, handler); } catch {}
      }
    }
  }
  function suspendContext() {
    if (context && context.state !== 'closed') context.suspend().catch(() => {});
  }
  window.pauseSkyMusic = () => {
    wanted = false; pending = false; request++;
    audio.pause(); suspendContext();
    status.textContent = pausedText;
    paint();
  };
  async function playMusic() {
    if (pending || isPlaying()) return;
    const thisRequest = ++request;
    wanted = true; pending = true;
    status.textContent = '正在加载音乐…'; button.title = ''; paint();
    try {
      preparePlayback();
      setVolume();
      if (audio.error) audio.load();
      // Both calls start directly in a tap or system media-control handler.
      await Promise.all([context ? context.resume() : Promise.resolve(), audio.play()]);
      if (thisRequest !== request) {
        if (!wanted) { audio.pause(); suspendContext(); }
        return;
      }
      pending = false;
      if (audio.paused) wanted = false;
      status.textContent = isPlaying() ? playingText : pausedText;
      paint();
    } catch (error) {
      if (thisRequest !== request) return;
      window.pauseSkyMusic();
      status.textContent = '音乐暂时未能播放，请再点一次「♪ 音乐」。';
      button.textContent = '♪ 重试'; button.title = status.textContent;
    }
  }
  window.toggleSkyMusic = () => {
    if (pending || isPlaying()) { window.pauseSkyMusic(); return; }
    return playMusic();
  };
  window.musicOptions = () => { panel.showModal(); };
  slider.addEventListener('input', () => {
    volume = Number(slider.value) / 100; setVolume();
    try { localStorage.setItem('skyMusicVolume', String(volume)); } catch {}
  });
  audio.addEventListener('pause', () => {
    if (!pending) {
      wanted = false; request++; suspendContext();
      status.textContent = pausedText; paint();
    }
  });
  audio.addEventListener('error', () => {
    if (!wanted) return;
    window.pauseSkyMusic();
    status.textContent = '音乐加载失败，请检查网络后再试。';
    button.textContent = '♪ 重试'; button.title = status.textContent;
  });
  // Intentionally do not pause on visibilitychange, blur, or pagehide:
  // switching tabs/apps must not cancel playback. Unloading the document
  // stops its media; leaving this island still calls pauseSkyMusic explicitly.
  setVolume(); paint();
})();

