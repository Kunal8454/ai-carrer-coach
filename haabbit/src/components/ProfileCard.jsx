export default function ProfileCard({ 
  level, levelTitle, totalXP, unlockedBadges, totalBadges, 
  habits, completions, streaks, onShowBadges 
}) {
  // Calculate stats
  let totalCheckIns = 0;
  let longestStreak = 0;
  let daysTracked = new Set();

  Object.keys(completions).forEach(habit => {
    const days = completions[habit];
    if (days) {
      Object.keys(days).forEach(dayKey => {
        if (days[dayKey]) {
          totalCheckIns++;
          daysTracked.add(dayKey);
        }
      });
    }
  });

  Object.keys(streaks || {}).forEach(habit => {
    const s = streaks[habit];
    if (s?.longest > longestStreak) longestStreak = s.longest;
    if (s?.current > longestStreak) longestStreak = s.current;
  });

  const joinDate = (() => {
    try {
      const stored = localStorage.getItem('routinekraft-join-date');
      if (stored) return stored;
      const today = new Date().toISOString().split('T')[0];
      localStorage.setItem('routinekraft-join-date', today);
      return today;
    } catch {
      return new Date().toISOString().split('T')[0];
    }
  })();

  return (
    <div className="profile-card">
      <div className="profile-header">
        <div className="profile-avatar">
          <span className="profile-avatar-emoji">🧑‍💻</span>
          <span className="profile-level-ring" style={{ '--progress': `${(level / 50) * 100}%` }} />
        </div>
        <div className="profile-info">
          <div className="profile-level">Level {level}</div>
          <div className="profile-title">{levelTitle}</div>
        </div>
      </div>

      <div className="profile-stats-grid">
        <div className="profile-stat">
          <span className="profile-stat-value">{daysTracked.size}</span>
          <span className="profile-stat-label">Days</span>
        </div>
        <div className="profile-stat">
          <span className="profile-stat-value">{totalCheckIns}</span>
          <span className="profile-stat-label">Check-ins</span>
        </div>
        <div className="profile-stat">
          <span className="profile-stat-value">{longestStreak}</span>
          <span className="profile-stat-label">Best Streak</span>
        </div>
        <div className="profile-stat">
          <span className="profile-stat-value">{totalXP}</span>
          <span className="profile-stat-label">Total XP</span>
        </div>
      </div>

      <button className="profile-badges-btn" onClick={onShowBadges}>
        <span>🏅 Achievements</span>
        <span className="profile-badges-count">{unlockedBadges}/{totalBadges}</span>
      </button>

      <div className="profile-joined">
        Member since {joinDate}
      </div>
    </div>
  );
}
