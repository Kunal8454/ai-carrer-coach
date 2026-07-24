import { useMemo } from 'react';

const PARTICLE_COLORS = ['#39ff14', '#39ff14', '#bf5af2', '#00f0ff', '#facc15'];

export default function FloatingParticles() {
  const particles = useMemo(
    () =>
      Array.from({ length: 18 }, (_, i) => ({
        id: i,
        size: 2 + (i % 5) * 1.4,
        x: (i * 37 + 13) % 100,
        y: (i * 53 + 7) % 100,
        duration: 18 + (i % 7) * 5,
        delay: -(i * 2.3),
        opacity: 0.07 + (i % 4) * 0.05,
        color: PARTICLE_COLORS[i % PARTICLE_COLORS.length],
      })),
    [],
  );

  return (
    <>
      <style>{`
        .floating-particles {
          position: fixed;
          inset: 0;
          z-index: -1;
          pointer-events: none;
          overflow: hidden;
        }
        .particle {
          position: absolute;
          border-radius: 50%;
          will-change: transform, opacity;
          animation: particle-drift var(--dur) ease-in-out var(--del) infinite;
        }
        @keyframes particle-drift {
          0%, 100% {
            transform: translate(0, 0) scale(1);
            opacity: var(--op);
          }
          20% {
            transform: translate(25px, -45px) scale(1.3);
            opacity: calc(var(--op) * 1.6);
          }
          40% {
            transform: translate(-18px, -85px) scale(0.7);
            opacity: var(--op);
          }
          60% {
            transform: translate(35px, -55px) scale(1.15);
            opacity: calc(var(--op) * 0.8);
          }
          80% {
            transform: translate(-28px, -25px) scale(1.4);
            opacity: calc(var(--op) * 1.2);
          }
        }
        @media (prefers-reduced-motion: reduce) {
          .particle { animation: none; opacity: var(--op); }
        }
      `}</style>
      <div className="floating-particles" aria-hidden="true">
        {particles.map((p) => (
          <span
            key={p.id}
            className="particle"
            style={{
              width: p.size,
              height: p.size,
              left: `${p.x}%`,
              top: `${p.y}%`,
              background: p.color,
              boxShadow: `0 0 ${p.size * 3}px ${p.color}`,
              '--dur': `${p.duration}s`,
              '--del': `${p.delay}s`,
              '--op': p.opacity,
            }}
          />
        ))}
      </div>
    </>
  );
}
