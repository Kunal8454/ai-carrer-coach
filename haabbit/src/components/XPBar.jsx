export default function XPBar({ level, levelTitle, xpInLevel, xpToNextLevel, xpProgress, totalXP }) {
  return (
    <div className="xp-bar-container">
      <div className="xp-level-badge">
        <span className="xp-level-number">{level}</span>
      </div>
      <div className="xp-bar-info">
        <div className="xp-bar-top">
          <span className="xp-level-title">{levelTitle}</span>
          <span className="xp-amount">{xpInLevel}/{xpToNextLevel} XP</span>
        </div>
        <div className="xp-bar-track">
          <div 
            className="xp-bar-fill" 
            style={{ width: `${Math.min(xpProgress, 100)}%` }}
          />
        </div>
      </div>
    </div>
  );
}
