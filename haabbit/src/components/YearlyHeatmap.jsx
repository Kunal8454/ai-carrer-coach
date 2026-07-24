import { useMemo, useState } from 'react';
import { format, eachDayOfInterval, subYears, startOfWeek, addDays, getDay } from 'date-fns';

const COLORS = ['#161625', '#0a2e0a', '#0d4a0d', '#18771a', '#39ff14'];

function getColor(pct) {
  if (pct === 0) return COLORS[0];
  if (pct <= 25) return COLORS[1];
  if (pct <= 50) return COLORS[2];
  if (pct <= 75) return COLORS[3];
  return COLORS[4];
}

export default function YearlyHeatmap({ completions, habits }) {
  const [tooltip, setTooltip] = useState(null);

  const { weeks, monthLabels } = useMemo(() => {
    const today = new Date();
    const oneYearAgo = subYears(today, 1);
    const startDate = startOfWeek(oneYearAgo, { weekStartsOn: 0 });
    const allDays = eachDayOfInterval({ start: startDate, end: today });

    // Calculate daily completion percentages
    const dayData = {};
    allDays.forEach(day => {
      const dayKey = format(day, 'yyyy-MM-dd');
      let completed = 0;
      habits.forEach(habit => {
        if (completions[habit]?.[dayKey]) completed++;
      });
      dayData[dayKey] = {
        date: dayKey,
        day,
        percentage: habits.length > 0 ? Math.round((completed / habits.length) * 100) : 0,
        completed,
        total: habits.length,
      };
    });

    // Group into weeks
    const weeks = [];
    let currentWeek = [];
    allDays.forEach((day, i) => {
      const dayOfWeek = getDay(day);
      if (dayOfWeek === 0 && currentWeek.length > 0) {
        weeks.push(currentWeek);
        currentWeek = [];
      }
      const dayKey = format(day, 'yyyy-MM-dd');
      currentWeek.push(dayData[dayKey]);
    });
    if (currentWeek.length > 0) weeks.push(currentWeek);

    // Month labels
    const monthLabels = [];
    let lastMonth = -1;
    weeks.forEach((week, weekIndex) => {
      const firstDay = week[0]?.day;
      if (firstDay) {
        const month = firstDay.getMonth();
        if (month !== lastMonth) {
          monthLabels.push({ month: format(firstDay, 'MMM'), weekIndex });
          lastMonth = month;
        }
      }
    });

    return { weeks, monthLabels };
  }, [completions, habits]);

  return (
    <div className="heatmap-container">
      <div className="heatmap-title">
        <span>📅 Yearly Activity</span>
      </div>
      <div className="heatmap-scroll">
        <div className="heatmap-months">
          {monthLabels.map((m, i) => (
            <span 
              key={i} 
              className="heatmap-month-label"
              style={{ gridColumnStart: m.weekIndex + 1 }}
            >
              {m.month}
            </span>
          ))}
        </div>
        <div className="heatmap-grid">
          {weeks.map((week, wi) => (
            <div key={wi} className="heatmap-week">
              {week.map((day, di) => (
                <div
                  key={day.date}
                  className={`heatmap-cell ${day.percentage === 100 ? 'perfect' : ''}`}
                  style={{ backgroundColor: getColor(day.percentage) }}
                  onMouseEnter={(e) => {
                    const rect = e.target.getBoundingClientRect();
                    setTooltip({
                      x: rect.left + rect.width / 2,
                      y: rect.top - 8,
                      date: format(day.day, 'MMM d, yyyy'),
                      percentage: day.percentage,
                      completed: day.completed,
                      total: day.total,
                    });
                  }}
                  onMouseLeave={() => setTooltip(null)}
                />
              ))}
            </div>
          ))}
        </div>
        <div className="heatmap-legend">
          <span className="heatmap-legend-label">Less</span>
          {COLORS.map((color, i) => (
            <div key={i} className="heatmap-legend-cell" style={{ backgroundColor: color }} />
          ))}
          <span className="heatmap-legend-label">More</span>
        </div>
      </div>
      {tooltip && (
        <div 
          className="heatmap-tooltip" 
          style={{ 
            left: tooltip.x, 
            top: tooltip.y,
            transform: 'translate(-50%, -100%)',
          }}
        >
          <div className="heatmap-tooltip-date">{tooltip.date}</div>
          <div className="heatmap-tooltip-value">
            {tooltip.percentage}% ({tooltip.completed}/{tooltip.total})
          </div>
        </div>
      )}
    </div>
  );
}
