import { 
  ResponsiveContainer, 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip,
  Cell 
} from 'recharts';

function CustomBarTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  const val = payload[0].value;
  const color = val === 100 ? '#39ff14' : val >= 70 ? '#00f0ff' : val >= 40 ? '#ffb800' : '#ff2d78';
  return (
    <div style={{
      background: 'linear-gradient(145deg, rgba(16,16,22,0.96), rgba(24,24,32,0.98))',
      border: `1px solid ${color}33`,
      borderRadius: '14px',
      padding: '12px 16px',
      boxShadow: `0 20px 60px rgba(0,0,0,0.7), 0 0 25px ${color}12, inset 0 1px 0 rgba(255,255,255,0.06)`,
      backdropFilter: 'blur(20px)',
      minWidth: 100,
    }}>
      <div style={{ fontSize: 10, color: '#7a7a92', marginBottom: 6, fontWeight: 600, letterSpacing: 1, textTransform: 'uppercase' }}>
        {label}
      </div>
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 4 }}>
        <span style={{ 
          fontSize: 24, fontWeight: 800, color,
          textShadow: `0 0 20px ${color}44`,
          letterSpacing: -1, lineHeight: 1,
        }}>
          {val}
        </span>
        <span style={{ fontSize: 12, color: '#7a7a92', fontWeight: 600 }}>%</span>
      </div>
      <div style={{
        marginTop: 6, height: 2, borderRadius: 1,
        background: `linear-gradient(90deg, ${color}, transparent)`,
        opacity: 0.5,
      }} />
    </div>
  );
}

export function CompletionTrendChart({ data, mode }) {
  if (!data || data.length === 0) {
    return (
      <div className="chart-empty">
        <p>No data for this period</p>
      </div>
    );
  }

  const colors = data.map(d => {
    const pct = d.percentage || 0;
    if (pct === 100) return '#39ff14';
    if (pct >= 70) return '#00f0ff';
    if (pct >= 40) return '#ffb800';
    return '#ff2d78';
  });

  return (
    <div className="chart-container" style={{ height: 300 }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart 
          data={data} 
          layout="vertical"
          margin={{ top: 10, right: 14, left: 0, bottom: 20 }}
          barCategoryGap="20%"
        >
          <defs>
            {colors.map((color, i) => (
              <linearGradient key={`barGrad-${i}`} id={`barGrad-${i}`} x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stopColor={color} stopOpacity={0.9} />
                <stop offset="100%" stopColor={color} stopOpacity={0.6} />
              </linearGradient>
            ))}
            <filter id="barGlow" x="-10%" y="-10%" width="120%" height="120%">
              <feGaussianBlur stdDeviation="2" result="blur" />
              <feMerge>
                <feMergeNode in="blur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
          </defs>
          <CartesianGrid 
            strokeDasharray="3 8" 
            stroke="rgba(255,255,255,0.03)" 
            vertical={false}
            horizontal={true}
            strokeWidth={0.5}
          />
          <XAxis 
            type="number" 
            domain={[0, 100]}
            tickLine={false}
            tick={{ fill: '#5a5a70', fontSize: 10, fontWeight: 500 }}
            tickFormatter={tick => `${tick}%`}
            dy={10}
            axisLine={false}
          />
          <YAxis 
            type="category" 
            dataKey={mode === 'day' ? 'day' : 'week'}
            width={55}
            tickLine={false}
            tick={{ fill: '#8a8aa0', fontSize: 11, fontWeight: 600 }}
            axisLine={false}
          />
          <Tooltip
            content={<CustomBarTooltip />}
            cursor={{ fill: 'rgba(139,92,246,0.04)', radius: 6 }}
          />
          <Bar 
            dataKey="percentage" 
            radius={[0, 6, 6, 0]}
            minPointSize={6}
            filter="url(#barGlow)"
            animationDuration={1200}
            animationEasing="ease-out"
            isAnimationActive={true}
          >
            {data.map((entry, i) => (
              <Cell 
                key={`cell-${i}`} 
                fill={`url(#barGrad-${i})`}
                style={{
                  filter: `drop-shadow(0 0 6px ${colors[i]}44)`,
                  transition: 'filter 0.2s ease',
                }}
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export default CompletionTrendChart;
