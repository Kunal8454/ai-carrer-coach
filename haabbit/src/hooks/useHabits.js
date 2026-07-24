import { useCallback, useMemo } from 'react';

export function useHabits(completions, setCompletions) {
  const completionsMap = useMemo(() => completions, [completions]);

  const toggleCompletion = useCallback((habit, dateStr) => {
    setCompletions(prev => {
      const habitCompletions = prev[habit] || {};
      const next = {
        ...prev,
        [habit]: {
          ...habitCompletions,
          [dateStr]: !habitCompletions[dateStr],
        },
      };
      return next;
    });
  }, [setCompletions]);

  const getCompletion = useCallback((habit, dateStr) => {
    return completionsMap[habit]?.[dateStr] ?? false;
  }, [completionsMap]);

  return {
    completions: completionsMap,
    toggleCompletion,
    getCompletion,
  };
}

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
          const prev = new Date(completedDates[i - 1]);
          const curr = new Date(completedDates[i]);
          const diff = Math.round((curr - prev) / (1000 * 60 * 60 * 24));
          
          if (diff === 1) {
            streak++;
            longestStreak = Math.max(longestStreak, streak);
          } else {
            streak = 1;
          }
        }
        
        const today = new Date();
        today.setHours(0, 0, 0, 0);
        const lastDate = new Date(completedDates[completedDates.length - 1]);
        lastDate.setHours(0, 0, 0, 0);
        const diffFromToday = Math.round((today - lastDate) / (1000 * 60 * 60 * 24));
        
        const todayStr = today.toISOString().split('T')[0];
        
        if (diffFromToday === 0 && habitCompletions[todayStr]) {
          currentStreak = streak;
        } else if (diffFromToday === 1 && habitCompletions[todayStr]) {
          currentStreak = streak;
        } else if (diffFromToday > 1) {
          currentStreak = 0;
        }
      }
      
      result[habit] = { current: currentStreak, longest: longestStreak };
    });
    
    return result;
  }, [habits, completions]);

  const getStreak = (habit) => streaks[habit] || { current: 0, longest: 0 };

  return { streaks, getStreak };
}