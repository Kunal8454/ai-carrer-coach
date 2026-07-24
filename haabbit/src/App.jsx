import { useState, useEffect, useMemo, useCallback, useRef } from 'react';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend,
} from 'recharts';
import {
  format, startOfMonth, endOfMonth, eachDayOfInterval, startOfWeek, endOfWeek,
  eachWeekOfInterval, isSameMonth, isSameDay, addMonths, subMonths, startOfDay,
  endOfDay, isBefore, isAfter, isToday, parseISO, formatISO, differenceInDays,
  isSameWeek, startOfISOWeek, endOfISOWeek,
} from 'date-fns';
import { useLocalStorage } from './hooks/useLocalStorage';
import { useHabits } from './hooks/useHabits';
import { useStreaks } from './hooks/useStreaks';
import { useTheme } from './hooks/useTheme';
import { useSound } from './hooks/useSound';
import { useGamification } from './hooks/useGamification';
import { useBadges } from './hooks/useBadges';
import HabitGrid from './components/HabitGrid';
import WeeklyBreakdown from './components/WeeklyBreakdown';
import TopHabits from './components/TopHabits';
import DailyCompletion from './components/DailyCompletion';
import CompletionTrendChart from './components/CompletionTrendChart';
import OverallCompletionDonut from './components/OverallCompletionDonut';
import MonthSwitcher from './components/MonthSwitcher';
import HabitModal from './components/HabitModal';
import StreakCounter from './components/StreakCounter';
import ProgressGraph from './components/ProgressGraph';
import FloatingParticles from './components/FloatingParticles';
import ThemeToggle from './components/ThemeToggle';
import QuoteCard from './components/QuoteCard';
import KeyboardHelp from './components/KeyboardHelp';
import ConfettiCelebration from './components/ConfettiCelebration';
import YearlyHeatmap from './components/YearlyHeatmap';
import YearlyOverview from './components/YearlyOverview';
import XPBar from './components/XPBar';
import BadgesModal from './components/BadgesModal';
import ProfileCard from './components/ProfileCard';
import WeeklyGoal from './components/WeeklyGoal';
import HabitTemplates from './components/HabitTemplates';
import DataManager from './components/DataManager';
import PomodoroTimer from './components/PomodoroTimer';
import './App.css';

const DEFAULT_HABITS = [
  'Gym', 'Wake up early', 'Reading', 'No Alcohol',
  'Water intake', 'Meditation', 'Walking', 'Journaling',
];

function App() {
  const appRef = useRef(null);
  const [currentMonth, setCurrentMonth] = useState(() => startOfMonth(new Date()));
  const [habits, setHabits] = useLocalStorage('routinekraft-habits', DEFAULT_HABITS);
  const [completions, setCompletions] = useLocalStorage('routinekraft-completions', {});
  const [habitMeta, setHabitMeta] = useLocalStorage('routinekraft-habit-meta', {});
  const [habitNotes, setHabitNotes] = useLocalStorage('routinekraft-notes', {});
  const [showHabitModal, setShowHabitModal] = useState(false);
  const [editingHabit, setEditingHabit] = useState(null);
  const [viewMode, setViewMode] = useState('week');
  const [selectedDate, setSelectedDate] = useState(null);
  const [showKeyboardHelp, setShowKeyboardHelp] = useState(false);
  const [showConfetti, setShowConfetti] = useState(false);
  const [showBadgesModal, setShowBadgesModal] = useState(false);
  const [showTemplatesModal, setShowTemplatesModal] = useState(false);
  const [sidebarTab, setSidebarTab] = useState('stats'); // 'stats' | 'tools'

  const { theme, toggleTheme } = useTheme();
  const { playComplete, playUncheck, playStreak, playLevelUp } = useSound();
  const { completions: habitCompletions, toggleCompletion: rawToggleCompletion, getCompletion } = useHabits(completions, setCompletions);
  const { streaks, getStreak } = useStreaks(habits, habitCompletions);
  const { totalXP, level, levelTitle, xpInLevel, xpToNextLevel, xpProgress } = useGamification(habits, habitCompletions, streaks);
  const { badges, unlockedCount, totalBadges } = useBadges(habits, habitCompletions, streaks, level);

  // Wrap toggleCompletion with sound + confetti
  const toggleCompletion = useCallback((habit, dateKey) => {
    const wasCompleted = habitCompletions[habit]?.[dateKey];
    rawToggleCompletion(habit, dateKey);

    if (wasCompleted) {
      playUncheck();
    } else {
      playComplete();
      // Check if ALL habits are now completed for this date
      setTimeout(() => {
        let allDone = true;
        habits.forEach(h => {
          if (h === habit) return; // This one was just toggled ON
          if (!habitCompletions[h]?.[dateKey]) allDone = false;
        });
        if (allDone && habits.length > 1) {
          setShowConfetti(true);
          playStreak();
        }
      }, 100);
    }
  }, [rawToggleCompletion, habitCompletions, habits, playComplete, playUncheck, playStreak]);

  const monthStart = startOfMonth(currentMonth);
  const monthEnd = endOfMonth(currentMonth);
  const daysInMonth = eachDayOfInterval({ start: monthStart, end: monthEnd });
  const weeksInMonth = eachWeekOfInterval({ start: monthStart, end: monthEnd }, { weekStartsOn: 1 });
  const monthKey = format(currentMonth, 'yyyy-MM');

  const monthlyCompletions = useMemo(() => {
    const result = {};
    daysInMonth.forEach(day => {
      const dayKey = formatISO(day, { representation: 'date' });
      let completed = 0;
      habits.forEach(habit => {
        if (habitCompletions[habit]?.[dayKey]) completed++;
      });
      result[dayKey] = {
        completed, total: habits.length,
        percentage: habits.length > 0 ? Math.round((completed / habits.length) * 100) : 0,
      };
    });
    return result;
  }, [habits, habitCompletions, daysInMonth, monthKey]);

  const weeklyData = useMemo(() => {
    const weeks = {};
    weeksInMonth.forEach((weekStart, index) => {
      const weekEnd = endOfWeek(weekStart, { weekStartsOn: 1 });
      const weekDays = eachDayOfInterval({ start: weekStart, end: weekEnd })
        .filter(day => isSameMonth(day, currentMonth));
      let totalCompleted = 0, totalPossible = 0;
      weekDays.forEach(day => {
        const dayKey = formatISO(day, { representation: 'date' });
        habits.forEach(habit => {
          totalPossible++;
          if (habitCompletions[habit]?.[dayKey]) totalCompleted++;
        });
      });
      weeks[`Week ${index + 1}`] = {
        completed: totalCompleted, total: totalPossible,
        percentage: totalPossible > 0 ? Math.round((totalCompleted / totalPossible) * 100) : 0,
      };
    });
    return weeks;
  }, [habits, habitCompletions, weeksInMonth, currentMonth]);

  const overallStats = useMemo(() => {
    let totalCompleted = 0, totalPossible = 0;
    daysInMonth.forEach(day => {
      const dayKey = formatISO(day, { representation: 'date' });
      habits.forEach(habit => {
        totalPossible++;
        if (habitCompletions[habit]?.[dayKey]) totalCompleted++;
      });
    });
    return {
      completed: totalCompleted, total: totalPossible,
      percentage: totalPossible > 0 ? Math.round((totalCompleted / totalPossible) * 100) : 0,
    };
  }, [habits, habitCompletions, daysInMonth]);

  // Current week's completion for WeeklyGoal
  const currentWeekPct = useMemo(() => {
    const now = new Date();
    const weekStart = startOfWeek(now, { weekStartsOn: 1 });
    const weekEnd = endOfWeek(now, { weekStartsOn: 1 });
    const weekDays = eachDayOfInterval({ start: weekStart, end: weekEnd });
    let completed = 0, total = 0;
    weekDays.forEach(day => {
      if (isAfter(day, now)) return;
      const dayKey = formatISO(day, { representation: 'date' });
      habits.forEach(habit => {
        total++;
        if (habitCompletions[habit]?.[dayKey]) completed++;
      });
    });
    return total > 0 ? Math.round((completed / total) * 100) : 0;
  }, [habits, habitCompletions]);

  const habitStats = useMemo(() => {
    return habits.map(habit => {
      let completed = 0;
      daysInMonth.forEach(day => {
        const dayKey = formatISO(day, { representation: 'date' });
        if (habitCompletions[habit]?.[dayKey]) completed++;
      });
      return {
        name: habit, emoji: habitMeta[habit]?.emoji || '',
        completed, total: daysInMonth.length,
        percentage: daysInMonth.length > 0 ? Math.round((completed / daysInMonth.length) * 100) : 0,
        streak: getStreak(habit),
      };
    }).sort((a, b) => b.percentage - a.percentage);
  }, [habits, habitCompletions, daysInMonth, getStreak, habitMeta]);

  const dailyTrendData = useMemo(() => {
    return daysInMonth.map(day => {
      const dayKey = formatISO(day, { representation: 'date' });
      const data = monthlyCompletions[dayKey] || { completed: 0, total: habits.length, percentage: 0 };
      return { day: format(day, 'dd'), date: dayKey, ...data, isToday: isToday(day) };
    });
  }, [monthlyCompletions, daysInMonth, habits.length]);

  const weeklyTrendData = useMemo(() => {
    return Object.entries(weeklyData).map(([week, data]) => ({ week, ...data }));
  }, [weeklyData]);

  // Handlers
  const handleAddHabit = useCallback((name, emoji) => {
    const trimmed = name.trim();
    if (trimmed && !habits.includes(trimmed)) {
      setHabits([...habits, trimmed]);
      if (emoji) setHabitMeta(prev => ({ ...prev, [trimmed]: { emoji } }));
    }
    setShowHabitModal(false);
    setEditingHabit(null);
  }, [habits, setHabits, setHabitMeta]);

  const handleEditHabit = useCallback((oldName, newName, emoji) => {
    const trimmed = newName.trim();
    if (trimmed && trimmed !== oldName && !habits.includes(trimmed)) {
      setHabits(habits.map(h => h === oldName ? trimmed : h));
      if (habitCompletions[oldName]) {
        setCompletions(prev => {
          const next = { ...prev }; next[trimmed] = next[oldName]; delete next[oldName]; return next;
        });
      }
    }
    const finalName = (trimmed && trimmed !== oldName && !habits.includes(trimmed)) ? trimmed : oldName;
    setHabitMeta(prev => {
      const next = { ...prev };
      if (oldName !== finalName) delete next[oldName];
      if (emoji !== undefined) next[finalName] = { ...next[finalName], emoji: emoji || '' };
      return next;
    });
    setShowHabitModal(false);
    setEditingHabit(null);
  }, [habits, habitCompletions, setHabits, setCompletions, setHabitMeta]);

  const handleDeleteHabit = useCallback((name) => {
    if (!window.confirm(`Delete "${name}" and all of its check-ins?`)) return;
    setHabits(habits.filter(h => h !== name));
    setCompletions(prev => { const next = { ...prev }; delete next[name]; return next; });
    setHabitMeta(prev => { const next = { ...prev }; delete next[name]; return next; });
  }, [habits, setHabits, setCompletions, setHabitMeta]);

  const handleApplyTemplate = useCallback((templateHabits) => {
    const newNames = templateHabits.map(h => h.name).filter(n => !habits.includes(n));
    if (newNames.length > 0) {
      setHabits([...habits, ...newNames]);
      const metaUpdates = {};
      templateHabits.forEach(h => {
        if (!habits.includes(h.name) && h.emoji) {
          metaUpdates[h.name] = { emoji: h.emoji };
        }
      });
      if (Object.keys(metaUpdates).length > 0) {
        setHabitMeta(prev => ({ ...prev, ...metaUpdates }));
      }
    }
  }, [habits, setHabits, setHabitMeta]);

  const handleImportData = useCallback((data) => {
    setHabits(data.habits || []);
    setCompletions(data.completions || {});
    if (data.habitMeta) setHabitMeta(data.habitMeta);
    if (data.joinDate) localStorage.setItem('routinekraft-join-date', data.joinDate);
    if (data.gamification) localStorage.setItem('routinekraft-gamification', JSON.stringify(data.gamification));
  }, [setHabits, setCompletions, setHabitMeta]);

  // Drag & Drop reorder
  const handleReorder = useCallback((fromIndex, toIndex) => {
    const newHabits = [...habits];
    const [moved] = newHabits.splice(fromIndex, 1);
    newHabits.splice(toIndex, 0, moved);
    setHabits(newHabits);
  }, [habits, setHabits]);

  const handlePrevMonth = useCallback(() => setCurrentMonth(subMonths(currentMonth, 1)), [currentMonth]);
  const handleNextMonth = useCallback(() => setCurrentMonth(addMonths(currentMonth, 1)), [currentMonth]);
  const handleToday = useCallback(() => setCurrentMonth(startOfMonth(new Date())), []);
  const currentMonthLabel = format(currentMonth, 'MMMM yyyy');

  // Keyboard shortcuts
  useEffect(() => {
    const handleKeyDown = (e) => {
      if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
      if (showHabitModal || showBadgesModal || showTemplatesModal) return;
      switch (e.key) {
        case 'n': case 'N': e.preventDefault(); setEditingHabit(null); setShowHabitModal(true); break;
        case 't': case 'T': e.preventDefault(); handleToday(); break;
        case 'ArrowLeft': e.preventDefault(); handlePrevMonth(); break;
        case 'ArrowRight': e.preventDefault(); handleNextMonth(); break;
        case '?': e.preventDefault(); setShowKeyboardHelp(p => !p); break;
        case 'Escape': setShowKeyboardHelp(false); break;
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [showHabitModal, showBadgesModal, showTemplatesModal, handleToday, handlePrevMonth, handleNextMonth]);

  // 3D tilt effect
  useEffect(() => {
    const root = appRef.current;
    const motionQuery = window.matchMedia('(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)');
    if (!root || !motionQuery.matches) return;
    const panels = root.querySelectorAll('.app-header, .section');
    const cleanups = [];
    panels.forEach((panel) => {
      const move = (e) => {
        const b = panel.getBoundingClientRect();
        const x = (e.clientX - b.left) / b.width;
        const y = (e.clientY - b.top) / b.height;
        panel.style.setProperty('--rotate-x', `${(0.5 - y) * 1.15}deg`);
        panel.style.setProperty('--rotate-y', `${(x - 0.5) * 1.15}deg`);
      };
      const leave = () => {
        panel.style.setProperty('--rotate-x', '0deg');
        panel.style.setProperty('--rotate-y', '0deg');
      };
      panel.addEventListener('pointermove', move);
      panel.addEventListener('pointerleave', leave);
      cleanups.push(() => { panel.removeEventListener('pointermove', move); panel.removeEventListener('pointerleave', leave); });
    });
    return () => cleanups.forEach(c => c());
  }, []);

  return (
    <div className="app" ref={appRef}>
      <div className="spatial-grid" aria-hidden="true" />
      <FloatingParticles />
      <ConfettiCelebration show={showConfetti} onComplete={() => setShowConfetti(false)} />

      <header className="app-header">
        <div className="header-left">
          <div className="brand-mark" aria-hidden="true">
            <span className="brand-plane brand-plane-back" />
            <span className="brand-plane brand-plane-mid" />
            <span className="brand-plane brand-plane-front" />
          </div>
          <div className="brand-copy">
            <h1 className="app-title">RoutineKraft</h1>
            <span className="app-subtitle">Habit Tracker</span>
          </div>
        </div>
        <div className="header-center">
          <MonthSwitcher
            currentMonth={currentMonthLabel}
            onPrev={handlePrevMonth}
            onNext={handleNextMonth}
            onToday={handleToday}
            isCurrentMonth={isSameMonth(currentMonth, new Date())}
          />
        </div>
        <div className="header-right">
          <XPBar level={level} levelTitle={levelTitle} xpInLevel={xpInLevel} xpToNextLevel={xpToNextLevel} xpProgress={xpProgress} totalXP={totalXP} />
          <ThemeToggle theme={theme} onToggle={toggleTheme} />
          <OverallCompletionDonut percentage={overallStats.percentage} />
          <button className="btn-add-habit" onClick={() => { setEditingHabit(null); setShowHabitModal(true); }} aria-label="Add new habit">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
              <line x1="12" y1="5" x2="12" y2="19" /><line x1="5" y1="12" x2="19" y2="12" />
            </svg>
            <span>Add Habit</span>
          </button>
          <button className="btn-templates" onClick={() => setShowTemplatesModal(true)} aria-label="Habit templates" title="Habit Templates">
            📋
          </button>
        </div>
      </header>

      <main className="app-main">
        <div className="main-grid">
          <div className="content-column">
            <section className="section habit-grid-section">
              <div className="section-header">
                <h2 className="section-title">Habit Grid</h2>
                <div className="section-subtitle">
                  {habits.length} habits • {daysInMonth.length} days • {currentMonthLabel}
                </div>
              </div>
              <div className="habit-grid-container">
                <HabitGrid
                  habits={habits} days={daysInMonth} completions={habitCompletions}
                  onToggle={toggleCompletion} onDelete={handleDeleteHabit}
                  currentMonth={currentMonth} selectedDate={selectedDate}
                  onSelectDate={setSelectedDate} streaks={streaks} monthKey={monthKey}
                  habitMeta={habitMeta} onReorder={handleReorder}
                />
              </div>
            </section>

            <section className="section charts-section">
              <div className="chart-header">
                <h3 className="chart-title">Completion Trend</h3>
                <div className="chart-tabs">
                  <button className={`chart-tab ${viewMode === 'day' ? 'active' : ''}`} onClick={() => setViewMode('day')}>Daily</button>
                  <button className={`chart-tab ${viewMode === 'week' ? 'active' : ''}`} onClick={() => setViewMode('week')}>Weekly</button>
                </div>
              </div>
              <CompletionTrendChart data={viewMode === 'day' ? dailyTrendData : weeklyTrendData} mode={viewMode} />
            </section>

            <section className="section heatmap-section">
              <YearlyHeatmap completions={habitCompletions} habits={habits} />
            </section>

            <section className="section overview-section">
              <YearlyOverview completions={habitCompletions} habits={habits} />
            </section>

            <div className="analytics-grid">
              <WeeklyBreakdown data={weeklyTrendData} />
              <DailyCompletion data={dailyTrendData} />
            </div>
          </div>

          <aside className="sidebar">
            <div className="sidebar-tabs">
              <button className={`sidebar-tab ${sidebarTab === 'stats' ? 'active' : ''}`} onClick={() => setSidebarTab('stats')}>📊 Stats</button>
              <button className={`sidebar-tab ${sidebarTab === 'tools' ? 'active' : ''}`} onClick={() => setSidebarTab('tools')}>🛠️ Tools</button>
            </div>

            {sidebarTab === 'stats' ? (
              <>
                <ProfileCard
                  level={level} levelTitle={levelTitle} totalXP={totalXP}
                  unlockedBadges={unlockedCount} totalBadges={totalBadges}
                  habits={habits} completions={habitCompletions} streaks={streaks}
                  onShowBadges={() => setShowBadgesModal(true)}
                />
                <WeeklyGoal target={80} currentPercentage={currentWeekPct} />
                <ProgressGraph data={dailyTrendData} />
                <StreakCounter habits={habits} streaks={streaks} />
                <TopHabits habits={habitStats} />
                <QuoteCard />
              </>
            ) : (
              <>
                <PomodoroTimer />
                <DataManager
                  habits={habits} completions={habitCompletions} habitMeta={habitMeta}
                  onImport={handleImportData}
                />
                <div className="sidebar-shortcuts-hint" onClick={() => setShowKeyboardHelp(true)}>
                  ⌨️ Press <kbd>?</kbd> for keyboard shortcuts
                </div>
              </>
            )}
          </aside>
        </div>
      </main>

      {showHabitModal && (
        <HabitModal
          isOpen={showHabitModal}
          onClose={() => { setShowHabitModal(false); setEditingHabit(null); }}
          onSubmit={editingHabit ? handleEditHabit : handleAddHabit}
          initialValue={editingHabit || ''} isEditing={!!editingHabit}
          habitName={editingHabit}
          currentEmoji={editingHabit ? (habitMeta[editingHabit]?.emoji || '') : ''}
        />
      )}
      <KeyboardHelp isOpen={showKeyboardHelp} onClose={() => setShowKeyboardHelp(false)} />
      <BadgesModal isOpen={showBadgesModal} onClose={() => setShowBadgesModal(false)} badges={badges} />
      <HabitTemplates
        isOpen={showTemplatesModal} onClose={() => setShowTemplatesModal(false)}
        onApply={handleApplyTemplate} existingHabits={habits}
      />
    </div>
  );
}

export default App;
