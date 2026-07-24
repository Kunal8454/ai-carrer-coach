export function MonthSwitcher({ 
  currentMonth, 
  onPrev, 
  onNext, 
  onToday, 
  isCurrentMonth 
}) {
  return (
    <div className="month-switcher">
      <button 
        className="month-btn month-btn-prev" 
        onClick={onPrev} 
        aria-label="Previous month"
      >
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
          <polyline points="15 18 9 12 15 6"></polyline>
        </svg>
      </button>
      
      <div className="month-display">
        <span className="month-label">{currentMonth}</span>
      </div>
      
      <button 
        className="month-btn month-btn-next" 
        onClick={onNext} 
        aria-label="Next month"
      >
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
          <polyline points="9 18 15 12 9 6"></polyline>
        </svg>
      </button>
      
      {!isCurrentMonth && (
        <button 
          className="month-btn month-btn-today" 
          onClick={onToday}
          aria-label="Go to current month"
        >
          Today
        </button>
      )}
    </div>
  );
}

export default MonthSwitcher;
