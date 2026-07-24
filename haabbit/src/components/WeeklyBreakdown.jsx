export function WeeklyBreakdown({ data }) {
  if (!data || data.length === 0) {
    return (
      <section className="section weekly-breakdown-section">
        <div className="section-header">
          <h2 className="section-title">Weekly Breakdown</h2>
        </div>
        <p className="empty-state">No data for this month</p>
      </section>
    );
  }

  return (
    <section className="section weekly-breakdown-section">
      <div className="section-header">
        <h2 className="section-title">Weekly Breakdown</h2>
      </div>
      <div className="weekly-grid">
        {data.map((week, index) => (
          <div key={week.weekStart || index} className="week-card">
            <div className="week-header">
              <span className="week-label">{week.week}</span>
              <span className="week-percentage">{week.percentage}%</span>
            </div>
            <div className="week-progress">
              <div className="week-progress-bar" style={{ '--progress': `${week.percentage}%` }}>
                <div className="week-progress-fill"></div>
              </div>
            </div>
            <div className="week-stats">
              <span>{week.completed}/{week.total}</span>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}

export default WeeklyBreakdown;