import { useState, useRef, useEffect } from 'react';

export default function NoteModal({ isOpen, onClose, onSave, habitName, dateKey, currentNote = '' }) {
  const [note, setNote] = useState(currentNote);
  const textareaRef = useRef(null);

  useEffect(() => {
    if (isOpen) {
      setNote(currentNote);
      setTimeout(() => textareaRef.current?.focus(), 100);
    }
  }, [isOpen, currentNote]);

  if (!isOpen) return null;

  const handleSave = () => {
    onSave(habitName, dateKey, note.trim());
    onClose();
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content note-modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h2 className="modal-title">📝 Add Note</h2>
          <button className="modal-close" onClick={onClose} aria-label="Close">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <line x1="18" y1="6" x2="6" y2="18" />
              <line x1="6" y1="6" x2="18" y2="18" />
            </svg>
          </button>
        </div>
        <div className="note-meta">
          <span className="note-habit">{habitName}</span>
          <span className="note-date">{dateKey}</span>
        </div>
        <textarea
          ref={textareaRef}
          className="form-input note-textarea"
          value={note}
          onChange={e => setNote(e.target.value)}
          placeholder="Add a note about today's progress..."
          rows={4}
          maxLength={200}
        />
        <div className="note-char-count">{note.length}/200</div>
        <div className="form-actions">
          <button type="button" className="btn btn-secondary" onClick={onClose}>Cancel</button>
          <button type="button" className="btn btn-primary" onClick={handleSave}>Save Note</button>
        </div>
      </div>
    </div>
  );
}
