"""
utils/ai_data_flow.py
=====================

01 — AI DATA FLOW Animation Component for Personal Finance Optimiser.
Renders an abstract neural network canvas with tiny financial data particles flowing
through interconnected nodes, converging to produce a clean financial insight.
"""

import streamlit as st
import streamlit.components.v1 as components


def render_ai_data_flow(insight_text: str = "Optimal 5-Branch Wealth Strategy Generated"):
    """
    Renders the seamlessly looping AI Data Flow animation near 'Turn Data Into Intelligence'.
    """
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
          background: #0d1017;
          color: #f1f5f9;
          font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
          overflow: hidden;
        }}
        .flow-container {{
          position: relative;
          width: 100%;
          height: 220px;
          background: radial-gradient(circle at 50% 30%, #171d2c 0%, #0d1017 100%);
          border: 1px solid rgba(0, 243, 255, 0.25);
          border-radius: 16px;
          padding: 16px 20px;
          box-shadow: 0 0 30px rgba(0, 243, 255, 0.1), inset 0 0 20px rgba(0, 243, 255, 0.04);
        }}
        .flow-header {{
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 8px;
          z-index: 10;
          position: relative;
        }}
        .flow-title {{
          font-size: 0.85rem;
          font-weight: 800;
          letter-spacing: 1.2px;
          color: #00f3ff;
          text-transform: uppercase;
          text-shadow: 0 0 10px rgba(0, 243, 255, 0.5);
        }}
        .flow-heading {{
          font-size: 1.25rem;
          font-weight: 800;
          color: #ffffff;
          background: linear-gradient(90deg, #ffffff, #00f3ff, #bd00ff);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
        }}
        .flow-insight-badge {{
          position: absolute;
          bottom: 14px;
          right: 20px;
          background: rgba(15, 23, 42, 0.85);
          border: 1px solid #00f3ff;
          box-shadow: 0 0 15px rgba(0, 243, 255, 0.3);
          border-radius: 20px;
          padding: 6px 16px;
          font-size: 0.8rem;
          font-weight: 700;
          color: #00ff9d;
          z-index: 10;
          animation: pulseGlow 2s infinite ease-in-out;
        }}
        @keyframes pulseGlow {{
          0%, 100% {{ box-shadow: 0 0 10px rgba(0, 253, 255, 0.3); }}
          50% {{ box-shadow: 0 0 22px rgba(0, 253, 255, 0.6), 0 0 35px rgba(189, 0, 255, 0.4); }}
        }}
        canvas {{
          position: absolute;
          top: 0;
          left: 0;
          width: 100%;
          height: 100%;
          z-index: 1;
        }}
      </style>
    </head>
    <body>
      <div class="flow-container">
        <div class="flow-header">
          <div>
            <div class="flow-title">01 — AI DATA FLOW</div>
            <div class="flow-heading">Turn Data Into Intelligence</div>
          </div>
        </div>

        <div class="flow-insight-badge">
          ✨ {insight_text}
        </div>

        <canvas id="neuralCanvas"></canvas>
      </div>

      <script>
        const canvas = document.getElementById('neuralCanvas');
        const ctx = canvas.getContext('2d');

        function resizeCanvas() {{
          canvas.width = canvas.offsetWidth;
          canvas.height = canvas.offsetHeight;
        }}
        resizeCanvas();
        window.addEventListener('resize', resizeCanvas);

        // Define Abstract Neural Network Layers (Input -> Hidden1 -> Hidden2 -> Output)
        const layers = [
          [ {{x: 0.12, y: 0.25}}, {{x: 0.12, y: 0.50}}, {{x: 0.12, y: 0.75}} ], // Input Layer
          [ {{x: 0.38, y: 0.20}}, {{x: 0.38, y: 0.50}}, {{x: 0.38, y: 0.80}} ], // Hidden 1
          [ {{x: 0.65, y: 0.30}}, {{x: 0.65, y: 0.70}} ],                      // Hidden 2
          [ {{x: 0.88, y: 0.50}} ]                                            // Convergence Output
        ];

        // Tiny Financial Data Particles
        const particleLabels = ["$ Income", "Expenses", "Assets", "Debts", "APR %", "Goals", "Yield"];
        const particles = [];
        const numParticles = 18;

        for (let i = 0; i < numParticles; i++) {{
          particles.push({{
            layerIdx: 0,
            nodeIdx: Math.floor(Math.random() * layers[0].length),
            targetLayerIdx: 1,
            targetNodeIdx: Math.floor(Math.random() * layers[1].length),
            progress: Math.random(),
            speed: 0.006 + Math.random() * 0.008,
            label: particleLabels[i % particleLabels.length],
            color: (i % 2 === 0) ? '#00f3ff' : ((i % 3 === 0) ? '#00ff9d' : '#bd00ff')
          }});
        }}

        function getCoord(node) {{
          return {{
            x: node.x * canvas.width,
            y: node.y * canvas.height
          }};
        }}

        function drawConnections() {{
          ctx.lineWidth = 1;
          for (let l = 0; l < layers.length - 1; l++) {{
            for (let i = 0; i < layers[l].length; i++) {{
              const p1 = getCoord(layers[l][i]);
              for (let j = 0; j < layers[l+1].length; j++) {{
                const p2 = getCoord(layers[l+1][j]);
                const grad = ctx.createLinearGradient(p1.x, p1.y, p2.x, p2.y);
                grad.addColorStop(0, 'rgba(0, 243, 255, 0.12)');
                grad.addColorStop(1, 'rgba(189, 0, 255, 0.12)');
                ctx.strokeStyle = grad;
                ctx.beginPath();
                ctx.moveTo(p1.x, p1.y);
                ctx.lineTo(p2.x, p2.y);
                ctx.stroke();
              }}
            }}
          }}
        }}

        function drawNodes() {{
          for (let l = 0; l < layers.length; l++) {{
            for (let i = 0; i < layers[l].length; i++) {{
              const pt = getCoord(layers[l][i]);
              const isOutput = (l === layers.length - 1);
              const radius = isOutput ? 10 : 5;

              // Node Glow
              ctx.shadowColor = isOutput ? '#00ff9d' : '#00f3ff';
              ctx.shadowBlur = isOutput ? 15 : 8;

              ctx.fillStyle = isOutput ? '#00ff9d' : ((l === 0) ? '#00f3ff' : '#bd00ff');
              ctx.beginPath();
              ctx.arc(pt.x, pt.y, radius, 0, Math.PI * 2);
              ctx.fill();
            }}
          }}
          ctx.shadowBlur = 0;
        }}

        function updateAndDrawParticles() {{
          particles.forEach(p => {{
            const sourceNode = layers[p.layerIdx][p.nodeIdx];
            const targetNode = layers[p.targetLayerIdx][p.targetNodeIdx];

            const start = getCoord(sourceNode);
            const end = getCoord(targetNode);

            p.progress += p.speed;
            if (p.progress >= 1) {{
              p.progress = 0;
              p.layerIdx = p.targetLayerIdx;
              p.nodeIdx = p.targetNodeIdx;

              if (p.layerIdx >= layers.length - 1) {{
                // Reached Output Node -> Loop back to Input Layer
                p.layerIdx = 0;
                p.nodeIdx = Math.floor(Math.random() * layers[0].length);
                p.targetLayerIdx = 1;
                p.targetNodeIdx = Math.floor(Math.random() * layers[1].length);
              }} else {{
                p.targetLayerIdx = p.layerIdx + 1;
                p.targetNodeIdx = Math.floor(Math.random() * layers[p.targetLayerIdx].length);
              }}
            }}

            const currX = start.x + (end.x - start.x) * p.progress;
            const currY = start.y + (end.y - start.y) * p.progress;

            // Particle Trail / Glow
            ctx.shadowColor = p.color;
            ctx.shadowBlur = 10;
            ctx.fillStyle = p.color;
            ctx.beginPath();
            ctx.arc(currX, currY, 3.5, 0, Math.PI * 2);
            ctx.fill();

            // Label
            ctx.font = '9px Plus Jakarta Sans, sans-serif';
            ctx.fillStyle = 'rgba(255, 255, 255, 0.75)';
            ctx.fillText(p.label, currX + 6, currY - 4);
          }});
          ctx.shadowBlur = 0;
        }}

        function animate() {{
          ctx.clearRect(0, 0, canvas.width, canvas.height);
          drawConnections();
          drawNodes();
          updateAndDrawParticles();
          requestAnimationFrame(animate);
        }}

        animate();
      </script>
    </body>
    </html>
    """
    components.html(html_code, height=230, scrolling=False)
