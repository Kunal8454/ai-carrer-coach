import { useState, useEffect, useRef, useCallback } from 'react';

export default function PomodoroTimer() {
  const [minutes, setMinutes] = useState(25);
  const [seconds, setSeconds] = useState(0);
  const [isRunning, setIsRunning] = useState(false);
  const [mode, setMode] = useState('focus'); // 'focus' | 'break'
  const [sessionsCompleted, setSessionsCompleted] = useState(0);
  const intervalRef = useRef(null);
  const audioCtxRef = useRef(null);

  const FOCUS_TIME = 25;
  const BREAK_TIME = 5;

  const totalSeconds = mode === 'focus' ? FOCUS_TIME * 60 : BREAK_TIME * 60;
  const currentSeconds = minutes * 60 + seconds;
  const progress = ((totalSeconds - currentSeconds) / totalSeconds) * 100;

  const playAlarm = useCallback(() => {
    try {
      if (!audioCtxRef.current) {
        audioCtxRef.current = new (window.AudioContext || window.webkitAudioContext)();
      }
      const ctx = audioCtxRef.current;
      [440, 554, 659].forEach((freq, i) => {
        setTimeout(() => {
          const osc = ctx.createOscillator();
          const gain = ctx.createGain();
          osc.type = 'sine';
          osc.frequency.setValueAtTime(freq, ctx.currentTime);
          gain.gain.setValueAtTime(0.15, ctx.currentTime);
          gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.3);
          osc.connect(gain).connect(ctx.destination);
          osc.start();
          osc.stop(ctx.currentTime + 0.3);
        }, i * 200);
      });
    } catch {}
  }, []);

  useEffect(() => {
    if (!isRunning) return;

    intervalRef.current = setInterval(() => {
      setSeconds(prev => {
        if (prev === 0) {
          setMinutes(m => {
            if (m === 0) {
              // Timer complete
              clearInterval(intervalRef.current);
              setIsRunning(false);
              playAlarm();
              
              if (mode === 'focus') {
                setSessionsCompleted(s => s + 1);
                setMode('break');
                setMinutes(BREAK_TIME);
                setSeconds(0);
              } else {
                setMode('focus');
                setMinutes(FOCUS_TIME);
                setSeconds(0);
              }
              return 0;
            }
            return m - 1;
          });
          return 59;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(intervalRef.current);
  }, [isRunning, mode, playAlarm]);

  const toggleTimer = () => setIsRunning(!isRunning);

  const resetTimer = () => {
    setIsRunning(false);
    clearInterval(intervalRef.current);
    setMode('focus');
    setMinutes(FOCUS_TIME);
    setSeconds(0);
  };

  const circumference = 2 * Math.PI * 45;
  const dashOffset = circumference - (progress / 100) * circumference;

  return (
    <div className={`pomodoro-timer ${mode}`}>
      <div className="pomodoro-header">
        <span className="pomodoro-title">⏱️ Focus Timer</span>
        <span className="pomodoro-sessions">{sessionsCompleted} sessions</span>
      </div>
      
      <div className="pomodoro-ring-container">
        <svg className="pomodoro-ring" viewBox="0 0 100 100">
          <circle cx="50" cy="50" r="45" fill="none" stroke="rgba(255,255,255,0.05)" strokeWidth="4" />
          <circle 
            cx="50" cy="50" r="45" 
            fill="none" 
            stroke={mode === 'focus' ? '#39ff14' : '#39ff14'}
            strokeWidth="4"
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={dashOffset}
            transform="rotate(-90 50 50)"
            style={{ transition: 'stroke-dashoffset 0.5s ease' }}
          />
        </svg>
        <div className="pomodoro-time">
          <span className="pomodoro-minutes">{String(minutes).padStart(2, '0')}</span>
          <span className="pomodoro-colon">:</span>
          <span className="pomodoro-seconds">{String(seconds).padStart(2, '0')}</span>
        </div>
        <div className="pomodoro-mode">{mode === 'focus' ? '🎯 Focus' : '☕ Break'}</div>
      </div>

      <div className="pomodoro-controls">
        <button className="btn btn-secondary pomodoro-btn" onClick={resetTimer} title="Reset">
          ↺
        </button>
        <button className={`btn ${isRunning ? 'btn-secondary' : 'btn-primary'} pomodoro-btn pomodoro-main-btn`} onClick={toggleTimer}>
          {isRunning ? '⏸ Pause' : '▶ Start'}
        </button>
      </div>
    </div>
  );
}
