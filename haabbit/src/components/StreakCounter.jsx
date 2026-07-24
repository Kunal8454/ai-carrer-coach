const StreakCounter = ({ habits, streaks, getStreak }) => {
  if (!habits || habits.length === 0) {
    return (
      <section className="section streak-section">
        <div className="section-header">
          <h2 className="section-title">Streaks</h2>
        </div>
        <div className="empty-state">Add habits to track streaks</div>
      </section>
    );
  }

  const sortedHabits = [...habits].sort((a, b) => 
    (streaks[b]?.current || 0) - (streaks[a]?.current || 0)
  );

  return (
    <section className="section streak-section">
      <div className="section-header">
        <h2 className="section-title">Streaks</h2>
      </div>
      <div className="streaks-grid">
        {sortedHabits.map((habit) => {
          const streak = streaks[habit] || { current: 0, longest: 0 };
          return (
            <div key={habit} className={`streak-card ${streak.current > 0 ? 'active' : ''}`}>
              <div className="streak-info">
                <span className="streak-habit">{habit}</span>
                <span className="streak-current" aria-label={`${streak.current} day streak`}>
                  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
                    <path d="M12 22c4.4 0 8-3.3 8-7.5 0-3-1.6-5.7-4.8-8.3.1 2.7-1.1 4.5-2.5 5.5.1-3.7-1.8-6.9-5.2-9.7.2 4.8-3.5 7.3-3.5 12.5C4 18.7 7.6 22 12 22Z" />
                    <path d="M9.5 17.5c0 1.4 1.1 2.5 2.5 2.5s2.5-1.1 2.5-2.5c0-1.3-.7-2.4-2.1-3.5.1 1.2-.5 2-1.1 2.5 0-1.6-.8-3-2.2-4.2.1 2.1-1.6 3.2-1.6 5.2Z" />
                  </svg>
                  {streak.current}
                </span>
              </div>
              <div className="streak-details">
                <span className="streak-longest">Best: {streak.longest}</span>
              </div>
              <div 
                className="streak-progress"
                style={{ width: `${Math.min((streak.current / Math.max(streak.longest, 1)) * 100, 100)}%` }}
              />
            </div>
          );
        })}
      </div>
    </section>
  );
};

export default StreakCounter;
