import { useMemo } from 'react';
import { startOfDay, differenceInDays, format, isBefore, isToday } from 'date-fns';

export function useStreaks(habits, completions) {
  const streaks = useMemo(() => {
    const result = {};
    
    habits.forEach(habit => {
      const habitCompletions = completions[habit] || {};
      const completedDates = Object.keys(habitCompletions)
        .filter(d => habitCompletions[d])
        .sort();
      
      let currentStreak = 0;
      let longestStreak = 0;
      
      if (completedDates.length > 0) {
        let streak = 1;
        longestStreak = 1;
        
        for (let i = 1; i < completedDates.length; i++) {
          const prev = startOfDay(new Date(completedDates[i - 1]));
          const curr = startOfDay(new Date(completedDates[i]));
          const diff = differenceInDays(curr, prev);
          
          if (diff === 1) {
            streak++;
            longestStreak = Math.max(longestStreak, streak);
          } else {
            streak = 1;
          }
        }
        
        const todayStr = format(new Date(), 'yyyy-MM-dd');
        const yesterdayStr = format(new Date(Date.now() - 86400000), 'yyyy-MM-dd');
        const lastCompleted = completedDates[completedDates.length - 1];
        
        if (lastCompleted === todayStr && habitCompletions[todayStr]) {
          currentStreak = streak;
        } else if (lastCompleted === yesterdayStr && habitCompletions[yesterdayStr]) {
          currentStreak = streak;
        } else if (isBefore(startOfDay(new Date(lastCompleted)), startOfDay(new Date()))) {
          currentStreak = 0;
        }
      }
      
      result[habit] = { current: currentStreak, longest: longestStreak };
    });
    
    return result;
  }, [habits, completions]);

  const getStreak = (habit) => streaks[habit]?.current || 0;

  return { streaks, getStreak };
}

export default useStreaks;