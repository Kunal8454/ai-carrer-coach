const TEMPLATES = [
  {
    name: '🌅 Morning Routine',
    habits: [
      { name: 'Wake up early', emoji: '🌅' },
      { name: 'Meditation', emoji: '🧘' },
      { name: 'Exercise', emoji: '🏋️' },
      { name: 'Healthy breakfast', emoji: '🍎' },
    ],
  },
  {
    name: '💪 Fitness Pack',
    habits: [
      { name: 'Gym', emoji: '🏋️' },
      { name: 'Walking', emoji: '🚶' },
      { name: 'Stretching', emoji: '🤸' },
      { name: 'Water intake', emoji: '💧' },
    ],
  },
  {
    name: '📚 Study Mode',
    habits: [
      { name: 'Reading', emoji: '📖' },
      { name: 'Practice problems', emoji: '✍️' },
      { name: 'Notes revision', emoji: '📝' },
      { name: 'No phone', emoji: '📵' },
    ],
  },
  {
    name: '🧘 Wellness',
    habits: [
      { name: 'Meditation', emoji: '🧘' },
      { name: 'Journaling', emoji: '✍️' },
      { name: 'Sleep early', emoji: '😴' },
      { name: 'No Alcohol', emoji: '🚫' },
    ],
  },
  {
    name: '💼 Productivity',
    habits: [
      { name: 'Plan the day', emoji: '🎯' },
      { name: 'Deep work 2hrs', emoji: '🧠' },
      { name: 'Inbox zero', emoji: '📧' },
      { name: 'Review progress', emoji: '📊' },
    ],
  },
];

export default function HabitTemplates({ isOpen, onClose, onApply, existingHabits = [] }) {
  if (!isOpen) return null;

  const handleApply = (template) => {
    const newHabits = template.habits.filter(h => !existingHabits.includes(h.name));
    if (newHabits.length === 0) {
      alert('All habits from this template already exist!');
      return;
    }
    onApply(newHabits);
    onClose();
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content templates-modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h2 className="modal-title">📋 Habit Templates</h2>
          <button className="modal-close" onClick={onClose} aria-label="Close">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <line x1="18" y1="6" x2="6" y2="18" />
              <line x1="6" y1="6" x2="18" y2="18" />
            </svg>
          </button>
        </div>
        <div className="templates-list">
          {TEMPLATES.map((template, i) => (
            <div key={i} className="template-card">
              <div className="template-header">
                <span className="template-name">{template.name}</span>
                <button className="btn btn-primary template-apply" onClick={() => handleApply(template)}>
                  Add All
                </button>
              </div>
              <div className="template-habits">
                {template.habits.map((h, j) => (
                  <span key={j} className={`template-habit ${existingHabits.includes(h.name) ? 'exists' : ''}`}>
                    {h.emoji} {h.name}
                  </span>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
