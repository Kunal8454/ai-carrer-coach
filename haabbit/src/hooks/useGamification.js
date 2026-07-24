import { useState, useEffect, useCallback, useMemo } from 'react';

const XP_PER_COMPLETION = 10;
const XP_STREAK_BONUS = 5;
const XP_PER_LEVEL = 100;
const MAX_LEVEL = 50;

const LEVEL_TITLES = [
  'Beginner', 'Starter', 'Novice', 'Learner', 'Practitioner',
  'Builder', 'Achiever', 'Warrior', 'Champion', 'Master',
  'Expert', 'Virtuoso', 'Legend', 'Mythic', 'Transcendent',
];

export function useGamification(habits, completions, streaks) {
  const [xpData, setXpData] = useState(() => {
    try {
      const stored = localStorage.getItem('routinekraft-gamification');
      return stored ? JSON.parse(stored) : { totalXP: 0, lastCalculated: '' };
    } catch {
      return { totalXP: 0, lastCalculated: '' };
    }
  });

  // Calculate XP from all completions
  const calculatedXP = useMemo(() => {
    let xp = 0;
    Object.keys(completions).forEach(habit => {
      const days = completions[habit];
      if (days) {
        Object.keys(days).forEach(dayKey => {
          if (days[dayKey]) xp += XP_PER_COMPLETION;
        });
      }
    });

    // Streak bonuses
    if (streaks) {
      Object.keys(streaks).forEach(habit => {
        const streak = streaks[habit];
        if (streak?.current > 0) {
          xp += streak.current * XP_STREAK_BONUS;
        }
      });
    }

    return xp;
  }, [completions, streaks]);

  useEffect(() => {
    setXpData(prev => {
      const updated = { ...prev, totalXP: calculatedXP };
      try {
        localStorage.setItem('routinekraft-gamification', JSON.stringify(updated));
      } catch {}
      return updated;
    });
  }, [calculatedXP]);

  const level = useMemo(() => Math.min(Math.floor(calculatedXP / XP_PER_LEVEL) + 1, MAX_LEVEL), [calculatedXP]);
  const xpInLevel = calculatedXP % XP_PER_LEVEL;
  const xpToNextLevel = XP_PER_LEVEL;
  const xpProgress = (xpInLevel / xpToNextLevel) * 100;

  const levelTitle = useMemo(() => {
    const titleIndex = Math.min(Math.floor((level - 1) / (MAX_LEVEL / LEVEL_TITLES.length)), LEVEL_TITLES.length - 1);
    return LEVEL_TITLES[titleIndex];
  }, [level]);

  return {
    totalXP: calculatedXP,
    level,
    levelTitle,
    xpInLevel,
    xpToNextLevel: XP_PER_LEVEL,
    xpProgress,
  };
}

export default useGamification;
