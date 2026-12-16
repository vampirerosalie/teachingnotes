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
  try {
    const saved = localStorage.getItem('skyMusicVolume');
    if (saved !== null && Number.isFinite(Number(saved))) volume = Math.max(0, Math.min(1, Number(saved)));
  } catch {}
  function paint() {
    button.textContent = pending ? '♪ 取消加载' : wanted && !audio.paused ? '♪ 暂停' : '♪ 音乐';
    button.setAttribute('aria-pressed', String(wanted));
    button.setAttribute('aria-label', pending ? '取消音乐加载' : wanted ? '暂停空岛音乐' : '播放空岛音乐');
  }
  function setVolume() {
    slider.value = Math.round(volume * 100);
    level.textContent = slider.value + '%';
    if (gain) gain.gain.setValueAtTime(volume, context.currentTime);
    else audio.volume = volume;
  }
  window.pauseSkyMusic = () => {
    wanted = false; pending = false; request++;
    audio.pause(); paint();
  };
  window.toggleSkyMusic = async () => {
    if (wanted) { window.pauseSkyMusic(); return; }
    const thisRequest = ++request;
    wanted = true; pending = true; status.textContent = '正在加载音乐…'; paint();
    try {
      const AudioContext = window.AudioContext || window.webkitAudioContext;
      if (!context && AudioContext) {
        context = new AudioContext();
        gain = context.createGain();
        source = context.createMediaElementSource(audio);
        source.connect(gain); gain.connect(context.destination);
        audio.volume = 1;
      }
      setVolume();
      if (audio.error) audio.load();
      // Both calls start in the tap handler, including on iPad Safari.
      await Promise.all([context ? context.resume() : Promise.resolve(), audio.play()]);
      if (thisRequest !== request) return;
      pending = false;
      status.textContent = '循环播放中 · 翻页不会中断。';
      paint();
    } catch (error) {
      if (thisRequest !== request) return;
      window.pauseSkyMusic();
      status.textContent = '音乐暂时未能播放，请再点一次「♪ 音乐」。';
      button.textContent = '♪ 重试';
      button.title = status.textContent;
    }
  };
  window.musicOptions = () => { panel.showModal(); };
  slider.addEventListener('input', () => {
    volume = Number(slider.value) / 100; setVolume();
    try { localStorage.setItem('skyMusicVolume', String(volume)); } catch {}
  });
  audio.addEventListener('pause', () => {
    if (!pending) { wanted = false; status.textContent = '已暂停 · 点「♪ 音乐」继续。'; paint(); }
  });
  audio.addEventListener('error', () => {
    if (!wanted) return;
    window.pauseSkyMusic();
    status.textContent = '音乐加载失败，请检查网络后再试。';
    button.textContent = '♪ 重试'; button.title = status.textContent;
  });
  document.addEventListener('visibilitychange', () => { if (document.hidden) window.pauseSkyMusic(); });
  window.addEventListener('pagehide', window.pauseSkyMusic);
  setVolume(); paint();
})();
