import React, { useState, useEffect } from 'react';

export default function TarangHomepage() {
  const [mousePosition, setMousePosition] = useState({ x: 100, y: 100 });
  const [butterflyPosition, setButterflyPosition] = useState({ x: 100, y: 100 });
  const [isResting, setIsResting] = useState(false);
  const [lastMoveTime, setLastMoveTime] = useState(Date.now());
  const [trail, setTrail] = useState([]);
  const contactRef = React.useRef(null);
  const animationFrameRef = React.useRef(null);

  useEffect(() => {
    const handleMouseMove = (e) => {
      setMousePosition({ x: e.clientX, y: e.clientY });
      setLastMoveTime(Date.now());
      if (isResting) setIsResting(false);
    };
    window.addEventListener('mousemove', handleMouseMove);
    return () => window.removeEventListener('mousemove', handleMouseMove);
  }, [isResting]);

  useEffect(() => {
    const animate = () => {
      setButterflyPosition(prev => {
        const timeSinceLastMove = Date.now() - lastMoveTime;
        let targetX, targetY;
        let speed = 0.25; // Fast teleport speed when following cursor
        
        if (timeSinceLastMove > 2500 && contactRef.current) {
          // Slowly move to Contact link
          const rect = contactRef.current.getBoundingClientRect();
          targetX = rect.left + rect.width / 2;
          targetY = rect.top - 8;
          speed = 0.02; // Much slower when going to rest position
          
          const distanceToTarget = Math.sqrt(
            Math.pow(targetX - prev.x, 2) + Math.pow(targetY - prev.y, 2)
          );
          
          if (distanceToTarget < 2) {
            setIsResting(true);
          }
        } else {
          targetX = mousePosition.x;
          targetY = mousePosition.y;
        }
        
        const newX = prev.x + (targetX - prev.x) * speed;
        const newY = prev.y + (targetY - prev.y) * speed;
        
        // Add sparkle to trail
        setTrail(prevTrail => {
          const newTrail = [...prevTrail, { 
            x: newX, 
            y: newY, 
            id: Date.now() + Math.random(),
            opacity: 1 
          }];
          return newTrail.slice(-15); // Keep last 15 sparkles
        });
        
        return { x: newX, y: newY };
      });
      
      animationFrameRef.current = requestAnimationFrame(animate);
    };
    
    animationFrameRef.current = requestAnimationFrame(animate);
    
    return () => {
      if (animationFrameRef.current) {
        cancelAnimationFrame(animationFrameRef.current);
      }
    };
  }, [mousePosition, lastMoveTime, isResting]);

  // Clean up old trail sparkles
  useEffect(() => {
    const interval = setInterval(() => {
      setTrail(prev => prev.filter(sparkle => Date.now() - sparkle.id < 800));
    }, 100);
    return () => clearInterval(interval);
  }, []);

  return (
    <>
      <style>{`
        * {
          margin: 0;
          padding: 0;
          box-sizing: border-box;
        }
        
        body {
          font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
          overflow-x: hidden;
        }

        @keyframes float {
          0%, 100% { transform: translateY(0px); }
          50% { transform: translateY(-20px); }
        }

        @keyframes glow {
          0%, 100% { 
            box-shadow: 0 0 20px rgba(0, 191, 255, 0.5),
                        0 0 40px rgba(0, 191, 255, 0.3),
                        0 0 60px rgba(0, 191, 255, 0.2);
          }
          50% { 
            box-shadow: 0 0 30px rgba(0, 191, 255, 0.8),
                        0 0 60px rgba(0, 191, 255, 0.5),
                        0 0 90px rgba(0, 191, 255, 0.3);
          }
        }

        @keyframes pulse {
          0%, 100% { opacity: 1; transform: scale(1); }
          50% { opacity: 0.8; transform: scale(1.05); }
        }

        @keyframes slideInLeft {
          from {
            opacity: 0;
            transform: translateX(-100px);
          }
          to {
            opacity: 1;
            transform: translateX(0);
          }
        }

        @keyframes slideInRight {
          from {
            opacity: 0;
            transform: translateX(100px);
          }
          to {
            opacity: 1;
            transform: translateX(0);
          }
        }

        @keyframes fadeIn {
          from { opacity: 0; }
          to { opacity: 1; }
        }

        @keyframes drawLine {
          from { stroke-dashoffset: 1000; }
          to { stroke-dashoffset: 0; }
        }

        @keyframes ripple {
          0% {
            width: 0;
            height: 0;
            opacity: 0.5;
          }
          100% {
            width: 300px;
            height: 300px;
            opacity: 0;
          }
        }

        @keyframes sparkleFloat {
          0% { 
            transform: scale(1) translateY(0);
            opacity: 1;
          }
          100% { 
            transform: scale(0) translateY(-10px);
            opacity: 0;
          }
        }

        .sparkle {
          position: fixed;
          pointer-events: none;
          z-index: 9998;
          animation: sparkleFloat 1.2s ease-out forwards;
        }

        @keyframes butterflyWingLeftFly {
          0%, 100% { 
            transform: scaleX(1);
          }
          50% { 
            transform: scaleX(0.3);
          }
        }

        @keyframes butterflyWingRightFly {
          0%, 100% { 
            transform: scaleX(1);
          }
          50% { 
            transform: scaleX(0.3);
          }
        }

        @keyframes butterflyFloat {
          0%, 100% { 
            transform: translateY(0px) rotate(0deg);
          }
          25% { 
            transform: translateY(-3px) rotate(-2deg);
          }
          50% { 
            transform: translateY(-5px) rotate(0deg);
          }
          75% { 
            transform: translateY(-3px) rotate(2deg);
          }
        }

        @keyframes butterflyWingRest {
          0% { 
            transform: scaleX(0.08) translateX(0px);
          }
          50% { 
            transform: scaleX(0.12) translateX(-1px);
          }
          100% { 
            transform: scaleX(0.08) translateX(0px);
          }
        }

        @keyframes butterflyBodyPulse {
          0%, 100% { 
            transform: scale(1);
          }
          50% { 
            transform: scale(1.08);
          }
        }

        .butterfly {
          position: fixed;
          pointer-events: none;
          z-index: 9999;
          filter: drop-shadow(0 2px 8px rgba(0, 191, 255, 0.6));
        }

        .butterfly-flying {
          animation: butterflyFloat 1s ease-in-out infinite;
        }

        .butterfly-wing-left {
          transform-origin: right center;
          animation: butterflyWingLeftFly 0.4s ease-in-out infinite;
        }

        .butterfly-wing-right {
          transform-origin: left center;
          animation: butterflyWingRightFly 0.4s ease-in-out infinite;
        }

        .butterfly-resting {
          animation: none;
        }

        .butterfly-resting .butterfly-wing-left,
        .butterfly-resting .butterfly-wing-right {
          animation: butterflyWingRest 3s ease-in-out infinite;
        }

        .butterfly-resting ellipse[cx="10"][cy="10"],
        .butterfly-resting circle[cx="10"] {
          animation: butterflyBodyPulse 3s ease-in-out infinite;
          transform-origin: center;
        }

        .container {
          min-height: 100vh;
          background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 50%, #0a0e27 100%);
          position: relative;
          overflow: hidden;
        }

        .background-grid {
          position: absolute;
          top: 0;
          left: 0;
          width: 100%;
          height: 100%;
          background-image: 
            linear-gradient(rgba(0, 191, 255, 0.05) 1px, transparent 1px),
            linear-gradient(90deg, rgba(0, 191, 255, 0.05) 1px, transparent 1px);
          background-size: 50px 50px;
          animation: fadeIn 2s ease-in;
        }

        .glow-orb {
          position: absolute;
          border-radius: 50%;
          background: radial-gradient(circle, rgba(0, 191, 255, 0.3) 0%, transparent 70%);
          filter: blur(60px);
          pointer-events: none;
        }

        .glow-orb-1 {
          width: 500px;
          height: 500px;
          top: 5%;
          left: 70%;
          animation: float 8s ease-in-out infinite;
        }

        .glow-orb-2 {
          width: 400px;
          height: 400px;
          top: 60%;
          left: 5%;
          animation: float 10s ease-in-out infinite;
        }

        .glow-orb-3 {
          width: 300px;
          height: 300px;
          top: 40%;
          left: 50%;
          animation: float 7s ease-in-out infinite;
        }

        .navbar {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 2rem 5%;
          position: relative;
          z-index: 10;
          animation: slideInLeft 1s ease-out;
        }

        .logo {
          font-size: 2rem;
          font-weight: 800;
          color: #00bfff;
          text-shadow: 0 0 20px rgba(0, 191, 255, 0.8);
          letter-spacing: 3px;
        }

        .nav-links {
          display: flex;
          gap: 2rem;
        }

        .nav-link {
          color: #94a3b8;
          text-decoration: none;
          font-weight: 500;
          transition: all 0.3s ease;
          cursor: pointer;
        }

        .nav-link:hover {
          color: #00bfff;
          text-shadow: 0 0 10px rgba(0, 191, 255, 0.5);
        }

        .hero {
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding: 5rem 5%;
          position: relative;
          z-index: 5;
          gap: 4rem;
        }

        .hero-content {
          flex: 1;
          animation: slideInLeft 1s ease-out 0.3s both;
        }

        .title {
          font-size: 4rem;
          font-weight: 900;
          color: #ffffff;
          margin-bottom: 1rem;
          line-height: 1.2;
        }

        .gradient-text {
          background: linear-gradient(135deg, #00bfff 0%, #0080ff 100%);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
          background-clip: text;
          animation: pulse 3s ease-in-out infinite;
        }

        .subtitle {
          font-size: 1.25rem;
          color: #94a3b8;
          margin-bottom: 2rem;
          line-height: 1.8;
          max-width: 600px;
        }

        .cta-button {
          background: linear-gradient(135deg, #00bfff 0%, #0080ff 100%);
          color: white;
          border: none;
          padding: 1.25rem 3rem;
          font-size: 1.1rem;
          font-weight: 700;
          border-radius: 50px;
          cursor: pointer;
          transition: all 0.3s ease;
          animation: glow 2s ease-in-out infinite;
          position: relative;
          overflow: hidden;
        }

        .cta-button:hover {
          transform: translateY(-3px);
          box-shadow: 0 10px 40px rgba(0, 191, 255, 0.4);
        }

        .cta-button:active {
          transform: translateY(-1px);
        }

        .hero-visual {
          flex: 1;
          position: relative;
          animation: slideInRight 1s ease-out 0.5s both;
        }

        .graph-container {
          position: relative;
          width: 100%;
          max-width: 500px;
          height: 400px;
          margin: 0 auto;
        }

        .stats-card {
          position: absolute;
          background: rgba(10, 14, 39, 0.9);
          border: 2px solid rgba(0, 191, 255, 0.3);
          border-radius: 15px;
          padding: 1.5rem;
          backdrop-filter: blur(10px);
          animation: float 4s ease-in-out infinite;
        }

        .stats-card-top {
          top: -20px;
          left: 50%;
          transform: translateX(-50%);
          animation-delay: 0.5s;
        }

        .stats-card-right {
          top: 50%;
          right: -40px;
          transform: translateY(-50%);
          animation-delay: 1s;
        }

        .stats-card-bottom {
          bottom: -20px;
          left: 50%;
          transform: translateX(-50%);
          animation-delay: 1.5s;
        }

        .stat-value {
          font-size: 2rem;
          font-weight: 800;
          color: #00bfff;
          text-shadow: 0 0 10px rgba(0, 191, 255, 0.5);
        }

        .stat-label {
          font-size: 0.9rem;
          color: #94a3b8;
          margin-top: 0.5rem;
        }

        .features {
          padding: 5rem 5%;
          position: relative;
          z-index: 5;
        }

        .section-title {
          font-size: 3rem;
          font-weight: 800;
          color: #ffffff;
          text-align: center;
          margin-bottom: 4rem;
          animation: fadeIn 1s ease-out;
        }

        .feature-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
          gap: 2rem;
          max-width: 1200px;
          margin: 0 auto;
        }

        .feature-card {
          background: rgba(10, 14, 39, 0.6);
          border: 2px solid rgba(0, 191, 255, 0.2);
          border-radius: 20px;
          padding: 2.5rem;
          transition: all 0.4s ease;
          animation: fadeIn 1s ease-out;
          backdrop-filter: blur(10px);
        }

        .feature-card:nth-child(1) { animation-delay: 0.2s; }
        .feature-card:nth-child(2) { animation-delay: 0.4s; }
        .feature-card:nth-child(3) { animation-delay: 0.6s; }
        .feature-card:nth-child(4) { animation-delay: 0.8s; }
        .feature-card:nth-child(5) { animation-delay: 1s; }
        .feature-card:nth-child(6) { animation-delay: 1.2s; }

        .feature-card:hover {
          border-color: rgba(0, 191, 255, 0.6);
          transform: translateY(-10px);
          box-shadow: 0 20px 60px rgba(0, 191, 255, 0.2);
        }

        .feature-icon {
          width: 60px;
          height: 60px;
          background: linear-gradient(135deg, #00bfff 0%, #0080ff 100%);
          border-radius: 15px;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 2rem;
          margin-bottom: 1.5rem;
          box-shadow: 0 10px 30px rgba(0, 191, 255, 0.3);
        }

        .feature-title {
          font-size: 1.5rem;
          color: #ffffff;
          margin-bottom: 1rem;
          font-weight: 700;
        }

        .feature-description {
          color: #94a3b8;
          line-height: 1.6;
          font-size: 1rem;
        }

        .bar-animation {
          animation: fadeIn 1s ease-out both;
        }

        .bar-1 { animation-delay: 0s; }
        .bar-2 { animation-delay: 0.2s; }
        .bar-3 { animation-delay: 0.4s; }
        .bar-4 { animation-delay: 0.6s; }
        .bar-5 { animation-delay: 0.8s; }

        .line-animation {
          stroke-dasharray: 1000;
          stroke-dashoffset: 1000;
          animation: drawLine 2s ease-out 1s forwards;
        }

        .point-pulse {
          animation: pulse 2s ease-in-out infinite;
        }

        .point-1 { animation-delay: 0s; }
        .point-2 { animation-delay: 0.2s; }
        .point-3 { animation-delay: 0.4s; }
        .point-4 { animation-delay: 0.6s; }
        .point-5 { animation-delay: 0.8s; }
        .point-6 { animation-delay: 1s; }

        @media (max-width: 968px) {
          .hero {
            flex-direction: column;
            text-align: center;
          }
          
          .title {
            font-size: 2.5rem;
          }
          
          .subtitle {
            font-size: 1rem;
          }
          
          .stats-card {
            position: static;
            margin: 1rem;
            transform: none !important;
          }
        }

        @media (max-width: 768px) {
          .nav-links {
            display: none;
          }
          
          .section-title {
            font-size: 2rem;
          }
        }
      `}</style>

      <div className="container">
        <div className="background-grid" />
        <div className="glow-orb glow-orb-1" />
        <div className="glow-orb glow-orb-2" />
        <div className="glow-orb glow-orb-3" />
        
        {/* Sparkle Trail */}
        {trail.map((sparkle, index) => (
          <div
            key={sparkle.id}
            className="sparkle"
            style={{
              left: sparkle.x - 3,
              top: sparkle.y - 3,
            }}
          >
            <svg width="6" height="6" viewBox="0 0 6 6">
              <circle cx="3" cy="3" r="2" fill="#00d4ff" opacity={1 - (index / trail.length)}>
                <animate attributeName="r" from="2" to="0.5" dur="1.2s" />
              </circle>
              <circle cx="3" cy="3" r="1.5" fill="#ffffff" opacity={0.8 - (index / trail.length)}>
                <animate attributeName="r" from="1.5" to="0" dur="1.2s" />
              </circle>
            </svg>
          </div>
        ))}
        
        {/* Butterfly Cursor Follower */}
        <div 
          className={`butterfly ${isResting ? 'butterfly-resting' : 'butterfly-flying'}`}
          style={{
            left: butterflyPosition.x - 10,
            top: butterflyPosition.y - 10
          }}
        >
          <svg width="20" height="20" viewBox="0 0 20 20">
            <defs>
              <radialGradient id="wingGrad">
                <stop offset="0%" style={{ stopColor: '#66e0ff', stopOpacity: 1 }} />
                <stop offset="60%" style={{ stopColor: '#00bfff', stopOpacity: 1 }} />
                <stop offset="100%" style={{ stopColor: '#0099ff', stopOpacity: 1 }} />
              </radialGradient>
            </defs>
            
            {/* Left Wings - simple rounded shapes */}
            <g className="butterfly-wing-left">
              {/* Top left wing */}
              <ellipse
                cx="6"
                cy="7"
                rx="5.5"
                ry="6.5"
                fill="url(#wingGrad)"
                opacity="0.95"
              />
              {/* Bottom left wing */}
              <ellipse
                cx="7"
                cy="14"
                rx="4.5"
                ry="5"
                fill="url(#wingGrad)"
                opacity="0.9"
              />
              {/* Cute sparkle spots */}
              <circle cx="5" cy="6" r="1.2" fill="#ffffff" opacity="0.4"/>
              <circle cx="7" cy="13" r="0.9" fill="#ffffff" opacity="0.3"/>
            </g>
            
            {/* Right Wings - simple rounded shapes */}
            <g className="butterfly-wing-right">
              {/* Top right wing */}
              <ellipse
                cx="14"
                cy="7"
                rx="5.5"
                ry="6.5"
                fill="url(#wingGrad)"
                opacity="0.95"
              />
              {/* Bottom right wing */}
              <ellipse
                cx="13"
                cy="14"
                rx="4.5"
                ry="5"
                fill="url(#wingGrad)"
                opacity="0.9"
              />
              {/* Cute sparkle spots */}
              <circle cx="15" cy="6" r="1.2" fill="#ffffff" opacity="0.4"/>
              <circle cx="13" cy="13" r="0.9" fill="#ffffff" opacity="0.3"/>
            </g>
            
            {/* Simple cute body */}
            <ellipse cx="10" cy="10" rx="1.3" ry="5" fill="#0099cc"/>
            <circle cx="10" cy="8" r="1.4" fill="#00b8e6"/>
          </svg>
        </div>
        
        <nav className="navbar">
          <div className="logo">T.A.R.A.N.G.</div>
          <div className="nav-links">
            <a className="nav-link">Features</a>
            <a className="nav-link">How It Works</a>
            <a className="nav-link">About</a>
            <a ref={contactRef} className="nav-link">Contact</a>
          </div>
        </nav>

        <section className="hero">
          <div className="hero-content">
            <h1 className="title">
              Transform Loan<br />
              Processing with <span className="gradient-text">AI</span>
            </h1>
            <p className="subtitle">
              Experience the future of personal lending with T.A.R.A.N.G. - 
              from application to approval in minutes, powered by 11 intelligent agents 
              working in perfect harmony.
            </p>
                      <button 
              className="cta-button"
              onClick={() => window.location.href = '/src/main.html'}
            >
              Start Your Application →
            </button>

          </div>

          <div className="hero-visual">
            <div className="graph-container">
              <svg width="100%" height="100%" viewBox="0 0 400 300" style={{ filter: 'drop-shadow(0 0 20px rgba(0, 191, 255, 0.5))' }}>
                <defs>
                  <linearGradient id="barGradient" x1="0%" y1="0%" x2="0%" y2="100%">
                    <stop offset="0%" style={{ stopColor: '#00bfff', stopOpacity: 1 }} />
                    <stop offset="100%" style={{ stopColor: '#0080ff', stopOpacity: 0.8 }} />
                  </linearGradient>
                </defs>
                
                <rect className="bar-animation bar-1" x="30" y="250" width="35" height="50" fill="url(#barGradient)" rx="5" style={{ filter: 'drop-shadow(0 0 10px rgba(0, 191, 255, 0.6))' }} />
                <rect className="bar-animation bar-2" x="80" y="200" width="35" height="100" fill="url(#barGradient)" rx="5" style={{ filter: 'drop-shadow(0 0 10px rgba(0, 191, 255, 0.6))' }} />
                <rect className="bar-animation bar-3" x="130" y="150" width="35" height="150" fill="url(#barGradient)" rx="5" style={{ filter: 'drop-shadow(0 0 10px rgba(0, 191, 255, 0.6))' }} />
                <rect className="bar-animation bar-4" x="180" y="100" width="35" height="200" fill="url(#barGradient)" rx="5" style={{ filter: 'drop-shadow(0 0 10px rgba(0, 191, 255, 0.6))' }} />
                <rect className="bar-animation bar-5" x="230" y="50" width="35" height="250" fill="url(#barGradient)" rx="5" style={{ filter: 'drop-shadow(0 0 10px rgba(0, 191, 255, 0.6))' }} />
                
                <polyline
                  className="line-animation"
                  points="30,250 80,200 130,180 180,130 230,100 280,50"
                  fill="none"
                  stroke="#00bfff"
                  strokeWidth="3"
                  style={{ filter: 'drop-shadow(0 0 5px rgba(0, 191, 255, 0.8))' }}
                />
                
                <circle className="point-pulse point-1" cx="30" cy="250" r="5" fill="#00bfff" style={{ filter: 'drop-shadow(0 0 8px rgba(0, 191, 255, 1))' }} />
                <circle className="point-pulse point-2" cx="80" cy="200" r="5" fill="#00bfff" style={{ filter: 'drop-shadow(0 0 8px rgba(0, 191, 255, 1))' }} />
                <circle className="point-pulse point-3" cx="130" cy="180" r="5" fill="#00bfff" style={{ filter: 'drop-shadow(0 0 8px rgba(0, 191, 255, 1))' }} />
                <circle className="point-pulse point-4" cx="180" cy="130" r="5" fill="#00bfff" style={{ filter: 'drop-shadow(0 0 8px rgba(0, 191, 255, 1))' }} />
                <circle className="point-pulse point-5" cx="230" cy="100" r="5" fill="#00bfff" style={{ filter: 'drop-shadow(0 0 8px rgba(0, 191, 255, 1))' }} />
                <circle className="point-pulse point-6" cx="280" cy="50" r="5" fill="#00bfff" style={{ filter: 'drop-shadow(0 0 8px rgba(0, 191, 255, 1))' }} />
              </svg>
              
              <div className="stats-card stats-card-top">
                <div className="stat-value">2.5x</div>
                <div className="stat-label">Conversion Rate</div>
              </div>
              
              <div className="stats-card stats-card-right">
                <div className="stat-value">15min</div>
                <div className="stat-label">Approval Time</div>
              </div>
              
              <div className="stats-card stats-card-bottom">
                <div className="stat-value">99%</div>
                <div className="stat-label">Faster Process</div>
              </div>
            </div>
          </div>
        </section>

        <section className="features">
          <h2 className="section-title">
            Powered by <span className="gradient-text">11 AI Agents</span>
          </h2>
          <div className="feature-grid">
            <div className="feature-card">
              <div className="feature-icon">🤖</div>
              <h3 className="feature-title">Intelligent Orchestration</h3>
              <p className="feature-description">
                Master agent coordinates 11 specialized workers to guide you seamlessly 
                from inquiry to approval.
              </p>
            </div>
            
            <div className="feature-card">
              <div className="feature-icon">⚡</div>
              <h3 className="feature-title">Instant Verification</h3>
              <p className="feature-description">
                Upload documents and get real-time validation with OCR-powered 
                verification in seconds.
              </p>
            </div>
            
            <div className="feature-card">
              <div className="feature-icon">💡</div>
              <h3 className="feature-title">Smart Underwriting</h3>
              <p className="feature-description">
                AI-driven credit assessment and risk evaluation delivers approval 
                decisions instantly.
              </p>
            </div>
            
            <div className="feature-card">
              <div className="feature-icon">💬</div>
              <h3 className="feature-title">Sentiment Analysis</h3>
              <p className="feature-description">
                Continuous emotional state monitoring ensures empathetic responses 
                throughout your journey.
              </p>
            </div>
            
            <div className="feature-card">
              <div className="feature-icon">🎯</div>
              <h3 className="feature-title">Personalized Offers</h3>
              <p className="feature-description">
                CRM integration delivers tailored loan products based on your 
                profile and history.
              </p>
            </div>
            
            <div className="feature-card">
              <div className="feature-icon">📊</div>
              <h3 className="feature-title">Real-time Analytics</h3>
              <p className="feature-description">
                Track conversion rates, processing times, and customer satisfaction 
                with live dashboards.
              </p>
            </div>
          </div>
        </section>
      </div>
    </>
  );
}