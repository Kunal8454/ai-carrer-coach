import { useEffect, useRef, useCallback } from 'react';

export default function ConfettiCelebration({ show, onComplete }) {
  const canvasRef = useRef(null);
  const animRef = useRef(null);
  const particlesRef = useRef([]);
  const startTimeRef = useRef(null);

  const DURATION = 3000;
  const COLORS = ['#39ff14', '#39ff14', '#bf5af2', '#ffb800', '#00f0ff', '#ff2d78', '#f97316', '#14b8a6'];

  const createParticles = useCallback((width, height) => {
    const particles = [];
    for (let i = 0; i < 80; i++) {
      particles.push({
        x: width / 2 + (Math.random() - 0.5) * width * 0.5,
        y: height * 0.3,
        vx: (Math.random() - 0.5) * 12,
        vy: -(Math.random() * 12 + 4),
        size: Math.random() * 6 + 3,
        color: COLORS[Math.floor(Math.random() * COLORS.length)],
        rotation: Math.random() * 360,
        rotationSpeed: (Math.random() - 0.5) * 12,
        gravity: 0.15 + Math.random() * 0.1,
        friction: 0.98,
        shape: Math.random() > 0.5 ? 'rect' : 'circle',
      });
    }
    return particles;
  }, []);

  useEffect(() => {
    if (!show) return;

    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    const resize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };
    resize();
    window.addEventListener('resize', resize);

    particlesRef.current = createParticles(canvas.width, canvas.height);
    startTimeRef.current = performance.now();

    const animate = (timestamp) => {
      const elapsed = timestamp - startTimeRef.current;
      const progress = Math.min(elapsed / DURATION, 1);

      ctx.clearRect(0, 0, canvas.width, canvas.height);

      // Global fade out in last 30%
      const globalAlpha = progress > 0.7 ? 1 - ((progress - 0.7) / 0.3) : 1;

      particlesRef.current.forEach(p => {
        p.vy += p.gravity;
        p.vx *= p.friction;
        p.x += p.vx;
        p.y += p.vy;
        p.rotation += p.rotationSpeed;

        ctx.save();
        ctx.globalAlpha = globalAlpha * (1 - progress * 0.3);
        ctx.translate(p.x, p.y);
        ctx.rotate((p.rotation * Math.PI) / 180);
        ctx.fillStyle = p.color;

        if (p.shape === 'rect') {
          ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.6);
        } else {
          ctx.beginPath();
          ctx.arc(0, 0, p.size / 2, 0, Math.PI * 2);
          ctx.fill();
        }

        ctx.restore();
      });

      if (progress < 1) {
        animRef.current = requestAnimationFrame(animate);
      } else {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        onComplete?.();
      }
    };

    animRef.current = requestAnimationFrame(animate);

    return () => {
      if (animRef.current) cancelAnimationFrame(animRef.current);
      window.removeEventListener('resize', resize);
    };
  }, [show, onComplete, createParticles]);

  if (!show) return null;

  return (
    <canvas
      ref={canvasRef}
      style={{
        position: 'fixed',
        inset: 0,
        zIndex: 200,
        pointerEvents: 'none',
      }}
    />
  );
}
