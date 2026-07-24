import { useState, useEffect, useRef } from 'react';

const HABIT_EMOJIS = ['🏋️', '📖', '🧘', '🚶', '💧', '🍎', '😴', '✍️', '🎯', '💪', '🧠', '🌅', '🚫', '📵', '🎵', '💊', '🏃', '🚴', '🧹', '💰'];

const HabitModal = ({ 
  isOpen, 
  onClose, 
  onSubmit, 
  initialValue = '', 
  isEditing = false, 
  habitName = '',
  currentEmoji = '',
}) => {
  const [value, setValue] = useState(initialValue);
  const [selectedEmoji, setSelectedEmoji] = useState(currentEmoji || '');
  const [error, setError] = useState('');
  const inputRef = useRef(null);
  const overlayRef = useRef(null);

  useEffect(() => {
    if (isOpen) {
      setValue(initialValue);
      setSelectedEmoji(currentEmoji || '');
      setError('');
      setTimeout(() => inputRef.current?.focus(), 100);
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = '';
    }
    return () => { document.body.style.overflow = ''; };
  }, [isOpen, initialValue, currentEmoji]);

  const handleSubmit = (e) => {
    e.preventDefault();
    const trimmed = value.trim();
    if (!trimmed) {
      setError('Habit name cannot be empty');
      return;
    }
    if (trimmed.length > 30) {
      setError('Habit name must be 30 characters or less');
      return;
    }
    if (isEditing) {
      onSubmit(habitName, trimmed, selectedEmoji);
    } else {
      onSubmit(trimmed, selectedEmoji);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Escape') onClose();
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="modal-overlay" ref={overlayRef} onClick={onClose} role="dialog" aria-modal="true" aria-labelledby="modal-title">
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2 id="modal-title" className="modal-title">
            {isEditing ? `Edit "${habitName}"` : '✨ Add New Habit'}
          </h2>
          <button className="modal-close" onClick={onClose} aria-label="Close">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          </button>
        </div>
        <form onSubmit={handleSubmit} className="modal-form">
          <div className="form-group">
            <label className="form-label">Choose an Icon</label>
            <div className="emoji-picker-grid">
              <button
                type="button"
                className={`emoji-btn ${selectedEmoji === '' ? 'selected' : ''}`}
                onClick={() => setSelectedEmoji('')}
                title="No icon"
              >
                ✕
              </button>
              {HABIT_EMOJIS.map(emoji => (
                <button
                  key={emoji}
                  type="button"
                  className={`emoji-btn ${selectedEmoji === emoji ? 'selected' : ''}`}
                  onClick={() => setSelectedEmoji(emoji)}
                  title={emoji}
                >
                  {emoji}
                </button>
              ))}
            </div>
          </div>
          <div className="form-group">
            <label htmlFor="habit-input" className="form-label">Habit Name</label>
            <div className="input-with-emoji">
              {selectedEmoji && <span className="input-emoji-preview">{selectedEmoji}</span>}
              <input
                ref={inputRef}
                id="habit-input"
                type="text"
                className={`form-input ${error ? 'error' : ''} ${selectedEmoji ? 'has-emoji' : ''}`}
                value={value}
                onChange={(e) => { setValue(e.target.value); setError(''); }}
                onKeyDown={handleKeyDown}
                placeholder={isEditing ? habitName : 'e.g., Morning Run, Reading'}
                maxLength={30}
                autoComplete="off"
                autoFocus
              />
            </div>
            {error && <span className="form-error">{error}</span>}
          </div>
          <div className="form-actions">
            <button type="button" className="btn btn-secondary" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="btn btn-primary">
              {isEditing ? 'Save Changes' : 'Add Habit'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default HabitModal;