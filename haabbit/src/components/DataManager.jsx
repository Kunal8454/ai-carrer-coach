import { useCallback } from 'react';

export default function DataManager({ habits, completions, habitMeta, onImport }) {
  const handleExportJSON = useCallback(() => {
    const data = {
      version: 1,
      exportDate: new Date().toISOString(),
      habits,
      completions,
      habitMeta,
      gamification: JSON.parse(localStorage.getItem('routinekraft-gamification') || '{}'),
      joinDate: localStorage.getItem('routinekraft-join-date'),
    };
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `routinekraft-backup-${new Date().toISOString().split('T')[0]}.json`;
    a.click();
    URL.revokeObjectURL(url);
  }, [habits, completions, habitMeta]);

  const handleExportCSV = useCallback(() => {
    const allDates = new Set();
    Object.values(completions).forEach(days => {
      Object.keys(days || {}).forEach(d => allDates.add(d));
    });
    const dates = [...allDates].sort();

    let csv = 'Habit,' + dates.join(',') + '\n';
    habits.forEach(habit => {
      const row = [habit, ...dates.map(d => completions[habit]?.[d] ? '1' : '0')];
      csv += row.join(',') + '\n';
    });

    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `routinekraft-data-${new Date().toISOString().split('T')[0]}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  }, [habits, completions]);

  const handleImport = useCallback((e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (event) => {
      try {
        const data = JSON.parse(event.target.result);
        if (data.version && data.habits && data.completions) {
          if (window.confirm(`Import ${data.habits.length} habits with ${Object.keys(data.completions).length} completion records? This will replace your current data.`)) {
            onImport(data);
          }
        } else {
          alert('Invalid backup file format.');
        }
      } catch {
        alert('Could not parse the file. Please use a valid JSON backup.');
      }
    };
    reader.readAsText(file);
    e.target.value = '';
  }, [onImport]);

  return (
    <div className="data-manager">
      <div className="data-manager-title">📤 Data Management</div>
      <div className="data-manager-actions">
        <button className="btn btn-secondary data-btn" onClick={handleExportJSON}>
          <span>💾</span> Export JSON
        </button>
        <button className="btn btn-secondary data-btn" onClick={handleExportCSV}>
          <span>📊</span> Export CSV
        </button>
        <label className="btn btn-secondary data-btn import-btn">
          <span>📥</span> Import
          <input type="file" accept=".json" onChange={handleImport} hidden />
        </label>
      </div>
    </div>
  );
}
