let currentRound = null;
let eventSrc = null;
let previousResults = [];

// Canvas Animation Variables
let canvas, ctx;
let airplane = {
  x: 50,
  y: 0,
  angle: 0,
  trail: [],
  multiplier: 1.0
};
let animationFrame;
let isGameRunning = false;
let hasExploded = false;

// Initialize Canvas
function initCanvas() {
  canvas = document.getElementById('gameCanvas');
  ctx = canvas.getContext('2d');
  
  function resizeCanvas() {
    canvas.width = canvas.offsetWidth;
    canvas.height = canvas.offsetHeight;
  }
  resizeCanvas();
  window.addEventListener('resize', resizeCanvas);
  
  drawBackground();
}

function drawBackground() {
  if (!ctx) return;
  
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  
  // Draw subtle grid
  ctx.strokeStyle = 'rgba(255, 255, 255, 0.03)';
  ctx.lineWidth = 1;
  
  for (let i = 0; i < canvas.width; i += 40) {
    ctx.beginPath();
    ctx.moveTo(i, 0);
    ctx.lineTo(i, canvas.height);
    ctx.stroke();
  }
  
  for (let i = 0; i < canvas.height; i += 40) {
    ctx.beginPath();
    ctx.moveTo(0, i);
    ctx.lineTo(canvas.width, i);
    ctx.stroke();
  }
}

function drawAirplane() {
  if (!ctx || !isGameRunning) return;
  
  drawBackground();
  
  const mult = airplane.multiplier;
  const progress = Math.min((mult - 1.0) / 15.0, 1.0);
  
  airplane.x = 50 + (canvas.width - 150) * progress;
  airplane.y = canvas.height - 80 - Math.pow(progress, 0.65) * (canvas.height - 160);
  
  if (airplane.trail.length > 1) {
    const last = airplane.trail[airplane.trail.length - 1];
    const prev = airplane.trail[airplane.trail.length - 2];
    airplane.angle = Math.atan2(last.y - prev.y, last.x - prev.x);
  }
  
  airplane.trail.push({ x: airplane.x, y: airplane.y });
  if (airplane.trail.length > 80) {
    airplane.trail.shift();
  }
  
  // Draw trail with gradient
  if (airplane.trail.length > 1) {
    const gradient = ctx.createLinearGradient(
      airplane.trail[0].x, airplane.trail[0].y,
      airplane.x, airplane.y
    );
    gradient.addColorStop(0, 'rgba(239, 68, 68, 0)');
    gradient.addColorStop(0.5, 'rgba(239, 68, 68, 0.4)');
    gradient.addColorStop(1, 'rgba(239, 68, 68, 0.8)');
    
    ctx.strokeStyle = gradient;
    ctx.lineWidth = 4;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    
    ctx.beginPath();
    ctx.moveTo(airplane.trail[0].x, airplane.trail[0].y);
    for (let i = 1; i < airplane.trail.length; i++) {
      ctx.lineTo(airplane.trail[i].x, airplane.trail[i].y);
    }
    ctx.stroke();
  }
  
  if (hasExploded) {
    drawExplosion(airplane.x, airplane.y);
    return;
  }
  
  // Draw airplane
  ctx.save();
  ctx.translate(airplane.x, airplane.y);
  ctx.rotate(airplane.angle);
  
  // Main body
  ctx.fillStyle = '#ef4444';
  ctx.shadowColor = '#ef4444';
  ctx.shadowBlur = 20;
  
  ctx.beginPath();
  ctx.moveTo(30, 0);
  ctx.lineTo(-12, 10);
  ctx.lineTo(-12, -10);
  ctx.closePath();
  ctx.fill();
  
  // Wings
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(-8, 15);
  ctx.lineTo(8, 15);
  ctx.closePath();
  ctx.fill();
  
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(-8, -15);
  ctx.lineTo(8, -15);
  ctx.closePath();
  ctx.fill();
  
  // Tail
  ctx.beginPath();
  ctx.moveTo(-12, 0);
  ctx.lineTo(-20, 8);
  ctx.lineTo(-16, 0);
  ctx.lineTo(-20, -8);
  ctx.closePath();
  ctx.fill();
  
  ctx.restore();
  
  if (isGameRunning) {
    animationFrame = requestAnimationFrame(drawAirplane);
  }
}

function drawExplosion(x, y) {
  const particles = 40;
  const time = Date.now() % 1000;
  const progress = time / 1000;
  
  for (let i = 0; i < particles; i++) {
    const angle = (Math.PI * 2 * i) / particles;
    const distance = progress * 60;
    const px = x + Math.cos(angle) * distance;
    const py = y + Math.sin(angle) * distance;
    
    ctx.fillStyle = `rgba(239, 68, 68, ${1 - progress})`;
    ctx.beginPath();
    ctx.arc(px, py, 4 * (1 - progress), 0, Math.PI * 2);
    ctx.fill();
  }
  
  ctx.fillStyle = `rgba(251, 191, 36, ${1 - progress})`;
  ctx.beginPath();
  ctx.arc(x, y, 25 * progress, 0, Math.PI * 2);
  ctx.fill();
}

function resetAirplane() {
  airplane = {
    x: 50,
    y: 0,
    angle: 0,
    trail: [],
    multiplier: 1.0
  };
  hasExploded = false;
  if (animationFrame) {
    cancelAnimationFrame(animationFrame);
  }
}

// DOM Helpers
function $(sel) { return document.querySelector(sel); }

function log(msg) {
  const el = document.createElement('div');
  el.textContent = `[${new Date().toLocaleTimeString()}] ${msg}`;
  $("#log").prepend(el);
}

function setBalance(v) {
  $("#balance").textContent = Number(v).toFixed(2);
}

function setMultiplier(m) {
  const el = $("#multiplier");
  el.textContent = `${Number(m).toFixed(2)}x`;
  $("#cashout-amount").textContent = `${Number(m).toFixed(2)}x`;
  airplane.multiplier = Number(m);
}

function updateTicker(crashValue) {
  previousResults.unshift(crashValue);
  if (previousResults.length > 20) previousResults.pop();
  
  const ticker = $("#ticker");
  ticker.innerHTML = previousResults.map(val => {
    let className = 'low';
    if (val >= 2.0) className = 'medium';
    if (val >= 5.0) className = 'high';
    return `<span class="ticker-item ${className}">${val.toFixed(2)}x</span>`;
  }).join('');
}

function updateBetButton() {
  const bet = $("#bet1").value;
  $(".bet-button-amount").textContent = `${Number(bet).toFixed(2)} KES`;
}

// Quick amount buttons
document.querySelectorAll('.quick-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    $("#bet1").value = btn.dataset.value;
    updateBetButton();
  });
});

// Amount increase/decrease
document.querySelectorAll('.amount-btn.plus').forEach(btn => {
  btn.addEventListener('click', () => {
    const input = btn.previousElementSibling;
    input.value = Number(input.value) + 10;
    updateBetButton();
  });
});

document.querySelectorAll('.amount-btn.minus').forEach(btn => {
  btn.addEventListener('click', () => {
    const input = btn.nextElementSibling;
    input.value = Math.max(1, Number(input.value) - 10);
    updateBetButton();
  });
});

// Update bet amount display when input changes
$("#bet1").addEventListener('input', updateBetButton);

// Main Game Functions
async function startRound() {
  if (eventSrc) { eventSrc.close(); eventSrc = null; }
  
  const bet = Number($("#bet1").value || 0);
  const client_seed = ($("#client-seed").value || "demo-seed").trim();

  const res = await fetch("/api/start_round", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ bet, client_seed })
  });
  
  const data = await res.json();
  if (!res.ok) {
    log(`❌ ${data.error || "Failed to start round"}`);
    return;
  }

  setBalance(data.balance);
  $("#commitment").value = data.commitment;
  $("#status").textContent = "Flying...";
  $("#cashout").disabled = false;
  $("#start").disabled = true;
  setMultiplier(1);

  // Start animation
  resetAirplane();
  isGameRunning = true;
  hasExploded = false;
  drawAirplane();

  currentRound = data.round_id;
  subscribe(currentRound);
  log(`🚀 Round ${currentRound} started. Bet ${bet} KES.`);
}

function subscribe(roundId) {
  eventSrc = new EventSource(`/api/stream/${roundId}`);
  
  eventSrc.onmessage = (ev) => {
    try {
      const data = JSON.parse(ev.data);
      if (data.type === "tick") {
        setMultiplier(data.mult);
      }
    } catch (e) { /* ignore */ }
  };
  
  eventSrc.addEventListener("end", (ev) => {
    try {
      const data = JSON.parse(ev.data);
      
      if (data.state === "crashed") {
        $("#status").textContent = `💥 Crashed at ${data.bust.toFixed(2)}x`;
        $("#status").className = "status-text danger";
        log(`💥 Crashed at ${data.bust.toFixed(2)}x`);
        
        // Update ticker
        updateTicker(data.bust);
        
        // Stop animation and show explosion
        isGameRunning = false;
        hasExploded = true;
        
        let explosionTime = 0;
        const explosionInterval = setInterval(() => {
          drawAirplane();
          explosionTime += 50;
          if (explosionTime >= 1000) {
            clearInterval(explosionInterval);
            drawBackground();
          }
        }, 50);
        
      } else if (data.state === "cashed") {
        $("#status").textContent = `✅ Cashed out at ${data.cashout_mult.toFixed(2)}x`;
        $("#status").className = "status-text success";
        log(`✅ Cashed out at ${data.cashout_mult.toFixed(2)}x`);
        isGameRunning = false;
      }
    } catch (e) { }
    
    $("#cashout").disabled = true;
    $("#start").disabled = false;
    eventSrc && eventSrc.close();
    eventSrc = null;
    
    reveal();
  });
  
  eventSrc.onerror = () => {
    log("⚠️ Connection error");
    isGameRunning = false;
  };
}

async function cashout() {
  if (!currentRound) return;
  
  const res = await fetch("/api/cashout", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ round_id: currentRound })
  });
  
  const data = await res.json();
  if (!res.ok) {
    log(`❌ ${data.error || "Cashout failed"}`);
    return;
  }
  
  setBalance(data.balance);
  $("#cashout").disabled = true;
  log(`💰 Won ${data.win} KES!`);
}

async function reveal() {
  if (!currentRound) return;
  
  const res = await fetch("/api/reveal", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ round_id: currentRound })
  });
  
  const data = await res.json();
  if (res.ok) {
    log(`🔐 Server: ${data.server_seed.substring(0, 8)}... | Client: ${data.client_seed} | Bust: ${data.recomputed_bust}x`);
  }
  
  currentRound = null;
}

// Event Listeners
$("#start").addEventListener("click", startRound);
$("#cashout").addEventListener("click", cashout);

// Initialize
window.addEventListener('DOMContentLoaded', () => {
  initCanvas();
  updateBetButton();
});