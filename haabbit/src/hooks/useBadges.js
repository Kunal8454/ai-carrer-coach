import { useMemo } from 'react';

const ALL_BADGES = [
  { id: 'first-check', name: 'First Step', icon: '👣', desc: 'Complete your first habit', check: (stats) => stats.totalCompletions >= 1 },
  { id: 'three-streak', name: 'First Flame', icon: '🔥', desc: '3-day streak on any habit', check: (stats) => stats.maxStreak >= 3 },
  { id: 'week-warrior', name: 'Week Warrior', icon: '⚡', desc: '7-day streak on any habit', check: (stats) => stats.maxStreak >= 7 },
  { id: 'perfect-day', name: 'Perfect Day', icon: '🌟', desc: '100% completion in a single day', check: (stats) => stats.perfectDays >= 1 },
  { id: 'five-perfect', name: 'Consistency King', icon: '👑', desc: '5 perfect days', check: (stats) => stats.perfectDays >= 5 },
  { id: 'two-week', name: 'Unstoppable', icon: '🚀', desc: '14-day streak on any habit', check: (stats) => stats.maxStreak >= 14 },
  { id: 'month-streak', name: 'Iron Will', icon: '🏆', desc: '30-day streak on any habit', check: (stats) => stats.maxStreak >= 30 },
  { id: 'hundred-checks', name: 'Century', icon: '💯', desc: '100 total check-ins', check: (stats) => stats.totalCompletions >= 100 },
  { id: 'five-hundred', name: 'Dedicated', icon: '💎', desc: '500 total check-ins', check: (stats) => stats.totalCompletions >= 500 },
  { id: 'ten-habits', name: 'Ambitious', icon: '🎯', desc: 'Track 10 or more habits', check: (stats) => stats.habitCount >= 10 },
  { id: 'diamond-month', name: 'Diamond Month', icon: '💠', desc: '90%+ monthly completion', check: (stats) => stats.monthlyPct >= 90 },
  { id: 'early-bird', name: 'Early Bird', icon: '🌅', desc: '7-day streak on "Wake up early"', check: (stats) => stats.specificStreaks?.['Wake up early'] >= 7 },
  { id: 'bookworm', name: 'Bookworm', icon: '📚', desc: '14-day Reading streak', check: (stats) => stats.specificStreaks?.['Reading'] >= 14 },
  { id: 'zen-master', name: 'Zen Master', icon: '🧘', desc: '21-day Meditation streak', check: (stats) => stats.specificStreaks?.['Meditation'] >= 21 },
  { id: 'level-ten', name: 'Rising Star', icon: '⭐', desc: 'Reach Level 10', check: (stats) => stats.level >= 10 },
];

export function useBadges(habits, completions, streaks, level = 1) {
  const stats = useMemo(() => {
    let totalCompletions = 0;
    let maxStreak = 0;
    let perfectDays = 0;
    const specificStreaks = {};
    const dailyTotals = {};

    // Count completions and streaks
    Object.keys(completions).forEach(habit => {
      const days = completions[habit];
      if (!days) return;
      Object.keys(days).forEach(dayKey => {
        if (days[dayKey]) {
          totalCompletions++;
          dailyTotals[dayKey] = (dailyTotals[dayKey] || 0) + 1;
        }
      });
    });

    // Streaks
    Object.keys(streaks || {}).forEach(habit => {
      const s = streaks[habit];
      if (s?.current > maxStreak) maxStreak = s.current;
      if (s?.longest > maxStreak) maxStreak = s.longest;
      specificStreaks[habit] = Math.max(s?.current || 0, s?.longest || 0);
    });

    // Perfect days
    Object.keys(dailyTotals).forEach(dayKey => {
      if (dailyTotals[dayKey] >= habits.length && habits.length > 0) {
        perfectDays++;
      }
    });

    // Monthly percentage (current month)
    const now = new Date();
    const monthStr = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`;
    let monthCompleted = 0;
    let monthTotal = 0;
    Object.keys(dailyTotals).forEach(dayKey => {
      if (dayKey.startsWith(monthStr)) {
        monthCompleted += dailyTotals[dayKey];
        monthTotal += habits.length;
      }
    });
    const monthlyPct = monthTotal > 0 ? Math.round((monthCompleted / monthTotal) * 100) : 0;

    return {
      totalCompletions,
      maxStreak,
      perfectDays,
      habitCount: habits.length,
      monthlyPct,
      specificStreaks,
      level,
    };
  }, [habits, completions, streaks, level]);

  const badges = useMemo(() => {
    return ALL_BADGES.map(badge => ({
      ...badge,
      unlocked: badge.check(stats),
    }));
  }, [stats]);

  const unlockedCount = badges.filter(b => b.unlocked).length;

  return { badges, unlockedCount, totalBadges: ALL_BADGES.length };
}

export default useBadges;
