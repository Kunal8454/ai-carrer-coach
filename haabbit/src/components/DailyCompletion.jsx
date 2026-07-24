import { format } from 'date-fns';

export function DailyCompletion({ data }) {
  if (!data || data.length === 0) {
    return (
      <section className="section daily-completion-section">
        <div className="section-header">
          <h2 className="section-title">Daily Completion</h2>
        </div>
        <p className="empty-state">No data for this month</p>
      </section>
    );
  }

  const avgPercentage = Math.round(
    data.reduce((sum, d) => sum + d.percentage, 0) / data.length
  );

  return (
    <section className="section daily-completion-section">
      <div className="section-header">
        <h2 className="section-title">Daily Completion</h2>
        <div className="daily-avg">Avg: {avgPercentage}%</div>
      </div>
      <div className="daily-completion-grid">
        {data.map((day, index) => (
          <div 
            key={index} 
            className={`daily-cell ${day.isToday ? 'today' : ''} ${day.percentage === 100 ? 'perfect' : ''} ${day.percentage === 0 ? 'zero' : ''}`}
            title={`${format(new Date(day.date), 'MMMM d, yyyy')}: ${day.percentage}% (${day.completed}/${day.total})`}
          >
            <div className="daily-percentage">{day.percentage}%</div>
            <div className="daily-day">{format(new Date(day.date), 'd')}</div>
          </div>
        ))}
      </div>
    </section>
  );
}

export default DailyCompletion;