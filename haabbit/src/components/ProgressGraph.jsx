import { useState, useMemo } from 'react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
} from 'recharts';

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  const val = payload[0].value;
  const color = val === 100 ? '#39ff14' : val >= 70 ? '#00f0ff' : val >= 40 ? '#ffb800' : '#ff2d78';
  return (
    <div style={{
      background: 'linear-gradient(145deg, rgba(16,16,22,0.96) 0%, rgba(24,24,32,0.98) 100%)',
      border: `1px solid ${color}33`,
      borderRadius: '14px',
      padding: '14px 18px',
      boxShadow: `0 20px 60px rgba(0,0,0,0.7), 0 0 30px ${color}15, inset 0 1px 0 rgba(255,255,255,0.06)`,
      backdropFilter: 'blur(20px)',
      minWidth: 110,
    }}>
      <div style={{ fontSize: 10, color: '#7a7a92', marginBottom: 8, fontWeight: 600, letterSpacing: 1, textTransform: 'uppercase' }}>
        Day {label}
      </div>
      <div style={{ 
        fontSize: 26, 
        fontWeight: 800, 
        color,
        textShadow: `0 0 24px ${color}55, 0 2px 8px rgba(0,0,0,0.5)`,
        letterSpacing: -1,
        lineHeight: 1,
      }}>
        {val}%
      </div>
      <div style={{
        marginTop: 6,
        height: 3,
        borderRadius: 2,
        background: `linear-gradient(90deg, ${color}, transparent)`,
        opacity: 0.6,
      }} />
    </div>
  );
}

export function ProgressGraph({ data }) {
  const [hoveredIndex, setHoveredIndex] = useState(null);

  if (!data || data.length === 0) {
    return (
      <div className="chart-empty" style={{ 
        padding: 40, 
        textAlign: 'center', 
        color: '#6b6b7a',
        background: 'rgba(20,20,28,0.6)',
        borderRadius: 18,
        border: '1px solid rgba(255,255,255,0.04)',
        backdropFilter: 'blur(12px)',
      }}>
        <div style={{ fontSize: 14, fontWeight: 500 }}>No data yet</div>
        <div style={{ fontSize: 12, marginTop: 4, opacity: 0.7 }}>Complete habits to see your trend</div>
      </div>
    );
  }

  const avg = useMemo(() => 
    Math.round(data.reduce((s, d) => s + (d.percentage || 0), 0) / data.length), 
    [data]
  );

  const maxVal = useMemo(() => Math.max(...data.map(d => d.percentage || 0), 100), [data]);

  const getColor = (val) => {
    if (val === 100) return '#39ff14';
    if (val >= 70) return '#00f0ff';
    if (val >= 40) return '#ffb800';
    return '#ff2d78';
  };

  return (
    <div
      className="progress-graph"
      onMouseMove={(e) => {
        const rect = e.currentTarget.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const idx = Math.round((x / rect.width) * (data.length - 1));
        setHoveredIndex(Math.max(0, Math.min(data.length - 1, idx)));
      }}
      onMouseLeave={() => setHoveredIndex(null)}
      style={{ 
        background: 'linear-gradient(165deg, rgba(18,18,26,0.7) 0%, rgba(12,12,18,0.85) 100%)', 
        borderRadius: 20, 
        border: '1px solid rgba(255,255,255,0.05)', 
        padding: '20px 18px 12px',
        boxShadow: '0 20px 60px rgba(0,0,0,0.3), inset 0 1px 0 rgba(255,255,255,0.04)',
        transition: 'box-shadow 0.3s ease, border-color 0.3s ease',
      }}
    >
      <div className="progress-graph-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 18 }}>
        <span className="progress-graph-label" style={{ fontSize: 14, fontWeight: 700, color: '#e8e8f5', letterSpacing: 0.3 }}>
          📈 Completion Trend
        </span>
        <span className="progress-graph-avg" style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <span style={{ fontSize: 11, color: '#7a7a92', fontWeight: 600, letterSpacing: 0.5, textTransform: 'uppercase' }}>Avg</span>
          <strong style={{ 
            fontSize: 20, 
            fontWeight: 800, 
            background: 'linear-gradient(135deg, #39ff14, #e040fb)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            letterSpacing: -0.5,
            filter: 'drop-shadow(0 0 8px rgba(255,77,77,0.2))',
          }}>
            {avg}%
          </strong>
        </span>
      </div>
      <div className="progress-graph-chart">
        <ResponsiveContainer width="100%" height={220}>
          <AreaChart 
            data={data} 
            margin={{ top: 8, right: 16, left: -4, bottom: 4 }}
          >
            <defs>
              <filter id="lineGlow3d" x="-20%" y="-20%" width="140%" height="140%">
                <feGaussianBlur stdDeviation="3" result="blur" />
                <feMerge>
                  <feMergeNode in="blur" />
                  <feMergeNode in="SourceGraphic" />
                </feMerge>
              </filter>
              <linearGradient id="areaFill3d" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#00f0ff" stopOpacity={0.2} />
                <stop offset="40%" stopColor="#39ff14" stopOpacity={0.08} />
                <stop offset="100%" stopColor="#39ff14" stopOpacity={0} />
              </linearGradient>
              <linearGradient id="lineStroke3d" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stopColor="#ff2d78" />
                <stop offset="30%" stopColor="#ffb800" />
                <stop offset="60%" stopColor="#00f0ff" />
                <stop offset="100%" stopColor="#39ff14" />
              </linearGradient>
              <linearGradient id="glowStroke3d" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stopColor="rgba(248,113,113,0.4)" />
                <stop offset="30%" stopColor="rgba(251,191,36,0.35)" />
                <stop offset="60%" stopColor="rgba(34,211,238,0.4)" />
                <stop offset="100%" stopColor="rgba(52,211,153,0.45)" />
              </linearGradient>
              <linearGradient id="avgLine3d" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stopColor="rgba(139,92,246,0.5)" />
                <stop offset="100%" stopColor="rgba(139,92,246,0.1)" />
              </linearGradient>
            </defs>
            
            <CartesianGrid 
              strokeDasharray="3 8" 
              stroke="rgba(255,255,255,0.03)" 
              vertical={false} 
              horizontal={true}
              strokeWidth={0.5}
            />
            
            <XAxis
              dataKey="day"
              tickLine={false}
              axisLine={false}
              tick={{ fill: '#5a5a70', fontSize: 9, fontWeight: 500 }}
              tickMargin={10}
              interval="preserveStartEnd"
            />
            
            <YAxis
              domain={[0, Math.max(100, maxVal * 1.1)]}
              tickLine={false}
              axisLine={false}
              tick={{ fill: '#5a5a70', fontSize: 9, fontWeight: 500 }}
              tickFormatter={(v) => `${v}%`}
              width={32}
              tickCount={5}
              tickMargin={6}
            />
            
            <Tooltip 
              content={<CustomTooltip />} 
              cursor={{ 
                stroke: 'rgba(139,92,246,0.2)', 
                strokeWidth: 1, 
                strokeDasharray: '3 3',
                fill: 'rgba(139,92,246,0.02)',
              }} 
              offset={12}
            />
            
            <ReferenceLine 
              y={avg} 
              stroke="url(#avgLine3d)" 
              strokeDasharray="4 8" 
              strokeWidth={1}
              label={{
                value: `${avg}%`,
                position: 'right',
                fill: '#bf5af2',
                fontSize: 9,
                fontWeight: 700,
                offset: 8,
              }}
            />
            
            {/* Glow layer — thin & soft */}
            <Area
              type="monotone"
              dataKey="percentage"
              stroke="url(#glowStroke3d)"
              strokeWidth={6}
              fill="none"
              filter="url(#lineGlow3d)"
              animationDuration={1500}
              animationEasing="ease-out"
              isAnimationActive={true}
              connectNulls={true}
            />
            
            {/* Main line — thin & crisp */}
            <Area
              type="monotone"
              dataKey="percentage"
              stroke="url(#lineStroke3d)"
              strokeWidth={2}
              fill="url(#areaFill3d)"
              animationDuration={1500}
              animationEasing="ease-out"
              isAnimationActive={true}
              connectNulls={true}
              dot={(props) => {
                const { cx, cy, index, payload } = props;
                if (cx === undefined || cy === undefined) return null;
                const val = payload?.percentage ?? 0;
                const color = getColor(val);
                const isHov = index === hoveredIndex;
                const isToday = payload?.isToday;
                return (
                  <g key={index}>
                    {/* Outer glow ring */}
                    {isHov && (
                      <circle cx={cx} cy={cy} r={12} fill="none" stroke={color} strokeWidth={1}
                        style={{ opacity: 0.3, animation: 'pulse 1.5s ease-out infinite' }}
                      />
                    )}
                    {/* Glow shadow */}
                    <circle cx={cx} cy={cy} r={isHov ? 6 : isToday ? 4 : 2.5}
                      fill={color} opacity={0.3}
                      style={{ filter: `blur(${isHov ? 6 : 3}px)`, transition: 'all 0.2s ease' }}
                    />
                    {/* Main dot */}
                    <circle cx={cx} cy={cy} r={isHov ? 5 : isToday ? 3.5 : 2}
                      fill={color}
                      stroke={isHov || isToday ? '#fff' : 'none'}
                      strokeWidth={isHov ? 2 : 1.5}
                      style={{
                        filter: `drop-shadow(0 0 ${isHov ? 8 : 3}px ${color})`,
                        transition: 'all 0.2s cubic-bezier(0.34,1.56,0.64,1)',
                        cursor: 'pointer',
                      }}
                    />
                  </g>
                );
              }}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
      
      <style>{`
        @keyframes pulse {
          0% { transform: scale(1); opacity: 0.4; }
          50% { transform: scale(1.5); opacity: 0.1; }
          100% { transform: scale(1); opacity: 0.4; }
        }
      `}</style>
      
      {/* Bottom dot strip */}
      <div className="progress-graph-dots" style={{
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        gap: 4,
        marginTop: 14,
        padding: '8px 12px',
        minHeight: 20,
        background: 'rgba(255,255,255,0.015)',
        borderRadius: 10,
      }}>
        {data.map((d, i) => {
          const val = d.percentage || 0;
          const isToday = d.isToday;
          const color = getColor(val);
          const isHov = i === hoveredIndex;
          
          return (
            <span
              key={i}
              className={`progress-dot ${isToday ? 'today' : ''} ${isHov ? 'hovered' : ''}`}
              style={{
                width: isHov ? 10 : 7,
                height: isHov ? 10 : 7,
                borderRadius: '50%',
                background: val === 0 ? 'transparent' : color,
                boxShadow: isHov ? `0 0 12px ${color}, 0 0 24px ${color}33` : (val > 0 ? `0 0 6px ${color}55` : 'none'),
                transition: 'all 0.18s cubic-bezier(0.34, 1.56, 0.64, 1)',
                border: isToday ? '2px solid #fff' : (val === 0 ? '1px dashed #3a3a48' : 'none'),
                opacity: val === 0 ? 0.3 : 1,
                transform: isHov ? 'scale(1.3) translateY(-2px)' : 'scale(1)',
                cursor: 'pointer',
              }}
              title={`Day ${d.day}: ${val}%${isToday ? ' (Today)' : ''}`}
            />
          );
        })}
      </div>
    </div>
  );
}

export default ProgressGraph;