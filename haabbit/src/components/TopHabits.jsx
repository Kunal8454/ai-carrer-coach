const TopHabits = ({ habits }) => {
  if (!habits || habits.length === 0) {
    return (
      <section className="section top-habits-section">
        <div className="section-header">
          <h2 className="section-title">Top Habits</h2>
        </div>
        <div className="empty-state">No habits yet. Add one to get started!</div>
      </section>
    );
  }

  return (
    <section className="section top-habits-section">
      <div className="section-header">
        <h2 className="section-title">Top Habits</h2>
      </div>
      <div className="top-habits-list">
        {habits.map((habit, index) => (
          <div key={habit.name} className="top-habit-item">
            <div className="habit-rank">
              <span className={`rank-badge ${index < 3 ? 'top-3' : ''}`}>
                #{index + 1}
              </span>
            </div>
            <div className="habit-info">
              <span className="habit-name">{habit.name}</span>
              <div className="habit-progress-mini">
                <div 
                  className="habit-progress-bar-mini"
                  style={{ width: `${habit.percentage}%` }}
                />
              </div>
            </div>
            <div className="habit-stats">
              <span className="habit-percentage">{habit.percentage}%</span>
              <span className="habit-fraction">{habit.completed}/{habit.total}</span>
              {habit.streak > 0 && (
                <span className="habit-streak" aria-label={`${habit.streak} day streak`}>
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
                    <path d="M12 22c4.4 0 8-3.3 8-7.5 0-3-1.6-5.7-4.8-8.3.1 2.7-1.1 4.5-2.5 5.5.1-3.7-1.8-6.9-5.2-9.7.2 4.8-3.5 7.3-3.5 12.5C4 18.7 7.6 22 12 22Z" />
                  </svg>
                  {habit.streak}
                </span>
              )}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
};

export default TopHabits;
