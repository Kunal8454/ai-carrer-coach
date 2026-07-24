import { useMemo } from 'react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Cell } from 'recharts';
import { format, subMonths, startOfMonth, endOfMonth, eachDayOfInterval } from 'date-fns';

function getBarColor(pct) {
  if (pct >= 80) return '#39ff14';
  if (pct >= 60) return '#00f0ff';
  if (pct >= 40) return '#ffb800';
  return '#ff2d78';
}

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  const val = payload[0].value;
  const color = getBarColor(val);
  return (
    <div style={{
      background: 'linear-gradient(145deg, rgba(16,16,22,0.96), rgba(24,24,32,0.98))',
      border: `1px solid ${color}33`,
      borderRadius: 14,
      padding: '12px 16px',
      boxShadow: `0 20px 60px rgba(0,0,0,0.7), 0 0 25px ${color}12`,
      backdropFilter: 'blur(20px)',
    }}>
      <div style={{ fontSize: 10, color: '#7a7a92', marginBottom: 6, fontWeight: 600, letterSpacing: 1, textTransform: 'uppercase' }}>
        {label}
      </div>
      <div style={{ fontSize: 22, fontWeight: 800, color, letterSpacing: -1 }}>
        {val}%
      </div>
    </div>
  );
}

export default function YearlyOverview({ completions, habits }) {
  const data = useMemo(() => {
    const months = [];
    const now = new Date();

    for (let i = 11; i >= 0; i--) {
      const monthDate = subMonths(now, i);
      const start = startOfMonth(monthDate);
      const end = endOfMonth(monthDate);
      const days = eachDayOfInterval({ start, end });

      let totalCompleted = 0;
      let totalPossible = 0;

      days.forEach(day => {
        const dayKey = format(day, 'yyyy-MM-dd');
        habits.forEach(habit => {
          totalPossible++;
          if (completions[habit]?.[dayKey]) totalCompleted++;
        });
      });

      months.push({
        month: format(monthDate, 'MMM'),
        fullMonth: format(monthDate, 'MMMM yyyy'),
        percentage: totalPossible > 0 ? Math.round((totalCompleted / totalPossible) * 100) : 0,
      });
    }

    return months;
  }, [completions, habits]);

  return (
    <div className="yearly-overview-container">
      <div className="yearly-overview-title">📊 12-Month Overview</div>
      <div style={{ height: 280 }}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 8, right: 12, left: -8, bottom: 4 }}>
            <XAxis 
              dataKey="month" 
              tickLine={false} 
              axisLine={false}
              tick={{ fill: '#5a5a70', fontSize: 10, fontWeight: 500 }}
            />
            <YAxis 
              domain={[0, 100]} 
              tickLine={false} 
              axisLine={false}
              tick={{ fill: '#5a5a70', fontSize: 10 }}
              tickFormatter={v => `${v}%`}
              width={35}
            />
            <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(139,92,246,0.04)', radius: 4 }} />
            <Bar 
              dataKey="percentage" 
              radius={[6, 6, 0, 0]}
              animationDuration={1200}
              animationEasing="ease-out"
            >
              {data.map((entry, i) => (
                <Cell 
                  key={i} 
                  fill={getBarColor(entry.percentage)}
                  style={{ filter: `drop-shadow(0 0 4px ${getBarColor(entry.percentage)}33)` }}
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
