export default function BadgesModal({ isOpen, onClose, badges }) {
  if (!isOpen) return null;

  const unlocked = badges.filter(b => b.unlocked);
  const locked = badges.filter(b => !b.unlocked);

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content badges-modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h2 className="modal-title">🏅 Achievements</h2>
          <span className="badges-count">{unlocked.length}/{badges.length}</span>
          <button className="modal-close" onClick={onClose} aria-label="Close">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <line x1="18" y1="6" x2="6" y2="18" />
              <line x1="6" y1="6" x2="18" y2="18" />
            </svg>
          </button>
        </div>
        
        {unlocked.length > 0 && (
          <div className="badges-section">
            <h3 className="badges-section-title">✨ Unlocked</h3>
            <div className="badges-grid">
              {unlocked.map(badge => (
                <div key={badge.id} className="badge-item unlocked">
                  <span className="badge-icon">{badge.icon}</span>
                  <span className="badge-name">{badge.name}</span>
                  <span className="badge-desc">{badge.desc}</span>
                </div>
              ))}
            </div>
          </div>
        )}
        
        {locked.length > 0 && (
          <div className="badges-section">
            <h3 className="badges-section-title">🔒 Locked</h3>
            <div className="badges-grid">
              {locked.map(badge => (
                <div key={badge.id} className="badge-item locked">
                  <span className="badge-icon locked-icon">🔒</span>
                  <span className="badge-name">{badge.name}</span>
                  <span className="badge-desc">{badge.desc}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
