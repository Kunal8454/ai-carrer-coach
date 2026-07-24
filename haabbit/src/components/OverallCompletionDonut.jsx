import { useState, useEffect, useRef } from 'react';
import { ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

export function OverallCompletionDonut({ percentage, size = 100 }) {
  const [displayPct, setDisplayPct] = useState(0);
  const rafRef = useRef(null);
  const startTimeRef = useRef(null);
  const prevPctRef = useRef(0);

  useEffect(() => {
    const from = prevPctRef.current;
    const to = percentage;
    const duration = 800;

    const animate = (timestamp) => {
      if (!startTimeRef.current) startTimeRef.current = timestamp;
      const elapsed = timestamp - startTimeRef.current;
      const progress = Math.min(elapsed / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      const current = Math.round(from + (to - from) * eased);
      setDisplayPct(current);

      if (progress < 1) {
        rafRef.current = requestAnimationFrame(animate);
      } else {
        prevPctRef.current = to;
      }
    };

    startTimeRef.current = null;
    rafRef.current = requestAnimationFrame(animate);
    return () => {
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
    };
  }, [percentage]);

  const data = [
    { name: 'Completed', value: percentage, color: '#39ff14' },
    { name: 'Remaining', value: 100 - percentage, color: '#2a2a34' },
  ];

  return (
    <div className="donut-wrapper" style={{ width: size, height: size }}>
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            innerRadius={size * 0.35}
            outerRadius={size * 0.48}
            paddingAngle={2}
            dataKey="value"
            label={false}
            animationDuration={800}
            animationEasing="ease-out"
          >
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.color} />
            ))}
          </Pie>
        </PieChart>
      </ResponsiveContainer>
      <div className="donut-center">
        <span className="donut-percentage">{displayPct}%</span>
        <span className="donut-label">Complete</span>
      </div>
    </div>
  );
}

export default OverallCompletionDonut;
