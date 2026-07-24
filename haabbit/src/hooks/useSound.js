import { useRef, useCallback } from 'react';

export function useSound() {
  const ctxRef = useRef(null);

  const getCtx = useCallback(() => {
    if (!ctxRef.current) {
      try {
        ctxRef.current = new (window.AudioContext || window.webkitAudioContext)();
      } catch { return null; }
    }
    if (ctxRef.current.state === 'suspended') {
      ctxRef.current.resume();
    }
    return ctxRef.current;
  }, []);

  const playTone = useCallback((freq, duration, type = 'sine', volume = 0.1) => {
    const ctx = getCtx();
    if (!ctx) return;
    try {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, ctx.currentTime);
      gain.gain.setValueAtTime(volume, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + duration);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(ctx.currentTime);
      osc.stop(ctx.currentTime + duration);
    } catch {}
  }, [getCtx]);

  const playComplete = useCallback(() => {
    playTone(880, 0.1, 'sine', 0.08);
    setTimeout(() => playTone(1320, 0.12, 'sine', 0.1), 80);
  }, [playTone]);

  const playUncheck = useCallback(() => {
    playTone(330, 0.08, 'triangle', 0.05);
  }, [playTone]);

  const playStreak = useCallback(() => {
    playTone(660, 0.08, 'sine', 0.06);
    setTimeout(() => playTone(880, 0.08, 'sine', 0.07), 100);
    setTimeout(() => playTone(1320, 0.12, 'sine', 0.09), 200);
  }, [playTone]);

  const playLevelUp = useCallback(() => {
    [523, 659, 784, 1047].forEach((freq, i) => {
      setTimeout(() => playTone(freq, 0.15, 'sine', 0.08), i * 100);
    });
  }, [playTone]);

  return { playComplete, playUncheck, playStreak, playLevelUp };
}

export default useSound;
