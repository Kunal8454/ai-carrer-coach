import { useMemo, useRef } from 'react';
import { format, isToday, isBefore, startOfDay } from 'date-fns';

export default function HabitGrid({ 
  habits, 
  days, 
  completions, 
  onToggle, 
  onDelete,
  currentMonth,
  selectedDate,
  onSelectDate,
  streaks,
  monthKey,
  habitMeta = {},
}) {
  const gridRef = useRef(null);
  
  const dayHeaders = useMemo(() => 
    days.map(day => ({
      date: day,
      label: format(day, 'd'),
      dayName: format(day, 'EEE'),
      isToday: isToday(day),
      isPast: isBefore(startOfDay(day), startOfDay(new Date())),
      isFuture: isBefore(startOfDay(new Date()), startOfDay(day)),
    })), [days]);

  const handleCellClick = (habit, date) => {
    onSelectDate(date);
    onToggle(habit, format(date, 'yyyy-MM-dd'));
  };

  const handleKeyDown = (e, habit, date) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      handleCellClick(habit, date);
    }
  };

  if (habits.length === 0) {
    return (
      <div className="habit-grid-empty">
        <div className="empty-state">
          <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
            <path d="M9 11l3 3L22 4" />
            <path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11" />
          </svg>
          <h3>No Habits Yet</h3>
          <p>Click "Add Habit" to start tracking</p>
        </div>
      </div>
    );
  }

  return (
    <div className="habit-grid-wrapper" ref={gridRef}>
      <div className="habit-grid-header">
        <div className="habit-grid-corner">
          <span className="corner-label">Habits</span>
          <span className="corner-count">{habits.length}</span>
        </div>
        <div className="habit-grid-days" role="rowheader">
          {dayHeaders.map(({ date, label, dayName, isToday, isPast, isFuture }, index) => (
            <div 
              key={format(date, 'yyyy-MM-dd')}
              className={`day-header ${isToday ? 'today' : ''} ${isPast ? 'past' : ''} ${isFuture ? 'future' : ''}`}
              style={{ '--day-index': index }}
              onClick={() => onSelectDate(date)}
              role="columnheader"
              tabIndex={0}
              onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); onSelectDate(date); }}}
            >
              <span className="day-name">{dayName}</span>
              <span className="day-number">{label}</span>
              {isToday && <span className="today-badge">Today</span>}
            </div>
          ))}
        </div>
      </div>
      
      <div className="habit-grid-body" role="grid" key={monthKey}>
        {habits.map((habit, habitIndex) => (
          <div key={habit} className="habit-row" role="row" style={{ '--row-index': habitIndex }}>
            <div className="habit-cell habit-name-cell" role="rowheader">
              <div className="habit-info">
                <span className="habit-name">
                  {habitMeta[habit]?.emoji && <span className="habit-emoji">{habitMeta[habit].emoji}</span>}
                  {habit}
                </span>
                <span className="habit-streak">
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M12 2L15.09 8.26L22 9.27L17 14.14L18.18 21.02L12 17.77L5.82 21.02L7 14.14L2 9.27L8.91 8.26L12 2Z" />
                  </svg>
                  {streaks[habit]?.current || 0}
                </span>
              </div>
              <button
                type="button"
                className="habit-delete"
                onClick={() => onDelete(habit)}
                aria-label={`Delete ${habit}`}
                title={`Delete ${habit}`}
              >
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <polyline points="3 6 5 6 21 6" />
                  <path d="M19 6l-1 14H6L5 6" />
                  <path d="M8 6V4h8v2" />
                  <line x1="10" y1="11" x2="10" y2="17" />
                  <line x1="14" y1="11" x2="14" y2="17" />
                </svg>
              </button>
            </div>
            <div className="habit-cells" role="row">
              {dayHeaders.map(({ date, isToday, isPast, isFuture }) => {
                const dateStr = format(date, 'yyyy-MM-dd');
                const completed = completions[habit]?.[dateStr] ?? false;
                const canToggle = isPast || isToday;
                
                return (
                  <div 
                    key={dateStr}
                    className={`habit-cell ${completed ? 'completed' : ''} ${isToday ? 'today' : ''} ${isFuture ? 'future' : ''} ${!canToggle ? 'disabled' : ''}`}
                    role="gridcell"
                    tabIndex={canToggle ? 0 : -1}
                    onClick={() => canToggle && handleCellClick(habit, date)}
                    onKeyDown={(e) => canToggle && handleKeyDown(e, habit, date)}
                    aria-label={`${habit} on ${format(date, 'MMMM d, yyyy')}: ${completed ? 'Completed' : 'Not completed'}`}
                    aria-checked={completed}
                  >
                    <div className="cell-inner">
                      {completed && <span className="check-icon">✓</span>}
                      {!completed && canToggle && <span className="empty-icon"></span>}
                      {!canToggle && <span className="future-icon"></span>}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
