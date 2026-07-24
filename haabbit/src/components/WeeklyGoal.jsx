import { useMemo } from 'react';

export default function WeeklyGoal({ target = 80, currentPercentage = 0 }) {
  const isGoalMet = currentPercentage >= target;
  const progressPct = Math.min((currentPercentage / target) * 100, 100);

  const status = useMemo(() => {
    if (isGoalMet) return { text: 'Goal Achieved! 🎉', color: '#39ff14' };
    if (currentPercentage >= target * 0.7) return { text: 'Almost there! 💪', color: '#ffb800' };
    return { text: 'Keep going! 🔥', color: '#39ff14' };
  }, [isGoalMet, currentPercentage, target]);

  return (
    <div className={`weekly-goal ${isGoalMet ? 'achieved' : ''}`}>
      <div className="weekly-goal-header">
        <span className="weekly-goal-title">🎯 Weekly Goal</span>
        <span className="weekly-goal-target">{target}%</span>
      </div>
      <div className="weekly-goal-bar-track">
        <div 
          className="weekly-goal-bar-fill"
          style={{ 
            width: `${progressPct}%`,
            background: `linear-gradient(90deg, ${status.color}, ${status.color}88)`,
          }}
        />
        <div className="weekly-goal-marker" style={{ left: `${Math.min(target, 100)}%` }} />
      </div>
      <div className="weekly-goal-info">
        <span className="weekly-goal-current">{currentPercentage}%</span>
        <span className="weekly-goal-status" style={{ color: status.color }}>{status.text}</span>
      </div>
    </div>
  );
}
