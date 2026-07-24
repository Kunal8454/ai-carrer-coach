export default function KeyboardHelp({ isOpen, onClose }) {
  if (!isOpen) return null;

  const shortcuts = [
    { key: 'N', desc: 'Add new habit' },
    { key: 'T', desc: 'Go to today' },
    { key: '←', desc: 'Previous month' },
    { key: '→', desc: 'Next month' },
    { key: '?', desc: 'Show this help' },
    { key: 'Esc', desc: 'Close modal / help' },
  ];

  return (
    <div className="modal-overlay keyboard-help-overlay" onClick={onClose}>
      <div className="modal-content keyboard-help-modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h2 className="modal-title">⌨️ Keyboard Shortcuts</h2>
          <button className="modal-close" onClick={onClose} aria-label="Close">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <line x1="18" y1="6" x2="6" y2="18" />
              <line x1="6" y1="6" x2="18" y2="18" />
            </svg>
          </button>
        </div>
        <div className="shortcuts-grid">
          {shortcuts.map(s => (
            <div key={s.key} className="shortcut-item">
              <kbd className="shortcut-key">{s.key}</kbd>
              <span className="shortcut-desc">{s.desc}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
