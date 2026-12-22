

// collapse the nav into a menu button 
const navToggle = document.querySelector(".nav-toggle");
const nav = document.getElementById("site-nav");
if (navToggle && nav) {
  navToggle.addEventListener("click", () => {
    const open = nav.classList.toggle("open");
    navToggle.setAttribute("aria-expanded", open);
  });
}

// show and hide buttons
document.querySelectorAll(".show-password").forEach((btn) => {
  const field = document.getElementById(btn.dataset.target);
  if (!field) return;
  btn.addEventListener("click", () => {
    const showing = field.type === "text";
    field.type = showing ? "password" : "text";
    btn.textContent = showing ? "Show" : "Hide";
    btn.setAttribute("aria-pressed", !showing);
    field.focus();
  });
});

// stop double submits
document.querySelectorAll(".auth-form").forEach((form) => {
  form.addEventListener("submit", () => {
    const submit = form.querySelector('input[type="submit"]');
    if (submit) submit.disabled = true;
  });
});


window.addEventListener("pageshow", () => {
  document.querySelectorAll('.auth-form input[type="submit"]').forEach((b) => { b.disabled = false; });
});


// draw the track on the race page
function drawTrack(canvas, points) {
  if (points.length < 2) return;
  const ctx = canvas.getContext("2d");

  // find the edges of the track
  let minX = points[0][0], maxX = points[0][0];
  let minY = points[0][1], maxY = points[0][1];
  for (const [x, y] of points) {
    minX = Math.min(minX, x);
    maxX = Math.max(maxX, x);
    minY = Math.min(minY, y);
    maxY = Math.max(maxY, y);
  }

  // shrink or grow the track so it fits the canvas 
  const padding = 30;
  const width = Math.max(maxX - minX, 1);
  const height = Math.max(maxY - minY, 1);
  const scale = Math.min((canvas.width - 2 * padding) / width, (canvas.height - 2 * padding) / height);

  // leftover space, split in half, centers the track
  const offsetX = (canvas.width - width * scale) / 2;
  const offsetY = (canvas.height - height * scale) / 2;


  // y is flipped because OpenF1's y goes up but the canvas's y goes down
  function toCanvas(x, y) {
    return [offsetX + (x - minX) * scale, canvas.height - (offsetY + (y - minY) * scale)];
  }

  // connect every point with a line
  ctx.strokeStyle = "white";
  ctx.lineWidth = 4;
  ctx.lineJoin = "round";
  ctx.beginPath();
  for (let i = 0; i < points.length; i++) {
    const [px, py] = toCanvas(points[i][0], points[i][1]);
    if (i === 0) {
      ctx.moveTo(px, py);
    } else {
      ctx.lineTo(px, py);
    }
  }
  ctx.closePath(); // join the last point back to the first so the lap is closed
  ctx.stroke();

  // red dot where the lap starts
  const [startX, startY] = toCanvas(points[0][0], points[0][1]);
  ctx.fillStyle = "#e10600";
  ctx.beginPath();
  ctx.arc(startX, startY, 7, 0, Math.PI * 2);
  ctx.fill();
}

const trackCanvas = document.getElementById("track");
if (trackCanvas && trackCanvas.dataset.track) {
  drawTrack(trackCanvas, JSON.parse(trackCanvas.dataset.track));
}
