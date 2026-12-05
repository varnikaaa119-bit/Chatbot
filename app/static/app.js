
// NOVA - 3D orb + chat client
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

/* ============================== 3D SCENE ============================== */
const stage = document.getElementById("stage");
const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x05070f, 0.028);

const camera = new THREE.PerspectiveCamera(55, 1, 0.1, 200);
camera.position.set(0, 0.7, 6.2);

const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById("bg"), antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));

function fitRenderer() {
  const w = stage.clientWidth || innerWidth;
  const h = stage.clientHeight || innerHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
addEventListener("resize", fitRenderer);
fitRenderer();

const controls = new OrbitControls(camera, stage);
controls.enableDamping = true;
controls.enableZoom = false;
controls.enablePan = false;
controls.maxPolarAngle = Math.PI * 0.75;

// lights
const coreLight = new THREE.PointLight(0x22d3ee, 40, 25);
scene.add(coreLight);
const rimLight = new THREE.PointLight(0x8b5cf6, 30, 30);
rimLight.position.set(4, 3, -4);
scene.add(rimLight);
scene.add(new THREE.AmbientLight(0x334155, 0.6));

/* ---- the orb ---- */
const orb = new THREE.Group();
scene.add(orb);
orb.position.y = 0.15;

const shellMat = new THREE.MeshStandardMaterial({
  color: 0x0ea5e9, emissive: 0x0e7490, wireframe: true,
  transparent: true, opacity: 0.55, metalness: 0.3, roughness: 0.4,
});
const shell = new THREE.Mesh(new THREE.IcosahedronGeometry(1.15, 1), shellMat);
orb.add(shell);

const glowMat = new THREE.MeshBasicMaterial({ color: 0x67e8f9, transparent: true, opacity: 0.16 });
orb.add(new THREE.Mesh(new THREE.SphereGeometry(0.85, 32, 32), glowMat));

// orbiting particles
const P_COUNT = 420;
const pGeo = new THREE.BufferGeometry();
const pPos = new Float32Array(P_COUNT * 3);
for (let i = 0; i < P_COUNT; i++) {
  const r = 1.55 + Math.random() * 2.6;
  const t = Math.random() * Math.PI * 2;
  const p = Math.acos(2 * Math.random() - 1);
  pPos[i * 3]     = r * Math.sin(p) * Math.cos(t);
  pPos[i * 3 + 1] = r * Math.cos(p);
  pPos[i * 3 + 2] = r * Math.sin(p) * Math.sin(t);
}
pGeo.setAttribute("position", new THREE.BufferAttribute(pPos, 3));
const pMat = new THREE.PointsMaterial({ color: 0x7dd3fc, size: 0.022, transparent: true, opacity: 0.85 });
const particles = new THREE.Points(pGeo, pMat);
orb.add(particles);

// starfield
const S_COUNT = 900;
const sGeo = new THREE.BufferGeometry();
const sPos = new Float32Array(S_COUNT * 3);
for (let i = 0; i < S_COUNT; i++) {
  const r = 25 + Math.random() * 60;
  const t = Math.random() * Math.PI * 2;
  const p = Math.acos(2 * Math.random() - 1);
  sPos[i * 3]     = r * Math.sin(p) * Math.cos(t);
  sPos[i * 3 + 1] = r * Math.cos(p);
  sPos[i * 3 + 2] = r * Math.sin(p) * Math.sin(t);
}
sGeo.setAttribute("position", new THREE.BufferAttribute(sPos, 3));
const stars = new THREE.Points(sGeo, new THREE.PointsMaterial({ color: 0x93c5fd, size: 0.06, transparent: true, opacity: 0.7 }));
scene.add(stars);

// ground glow ring
const ring = new THREE.Mesh(
  new THREE.RingGeometry(1.7, 1.78, 64),
  new THREE.MeshBasicMaterial({ color: 0x22d3ee, transparent: true, opacity: 0.25, side: THREE.DoubleSide })
);
ring.rotation.x = -Math.PI / 2;
ring.position.y = -1.55;
scene.add(ring);

/* ---- state ---- */
let speaking = false;
let thinking = false;
let poke = 0;
const targetColor = new THREE.Color(0x22d3ee);
const tmpColor = new THREE.Color();

function moodFor(text) {
  const t = text.toLowerCase();
  if (/congrat|won|excit|awesome|amazing|fantastic|great job|love|happy/.test(t)) return 0xf59e0b; // warm
  if (/sorry|sad|unfortunately|failed|error|wrong|hate/.test(t)) return 0x818cf8;               // calm indigo
  if (/how|why|what|explain|search|found/.test(t)) return 0xa78bfa;                                 // curious violet
  return 0x22d3ee;                                                                                   // cyan
}

// click the orb to poke it
const ray = new THREE.Raycaster();
const mouse = new THREE.Vector2();
stage.addEventListener("pointerdown", (e) => {
  const r = stage.getBoundingClientRect();
  mouse.x = ((e.clientX - r.left) / r.width) * 2 - 1;
  mouse.y = -((e.clientY - r.top) / r.height) * 2 + 1;
  ray.setFromCamera(mouse, camera);
  if (ray.intersectObject(shell).length) poke = 1;
});

/* ---- animation loop ---- */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  orb.rotation.y += thinking ? 0.02 : 0.004;
  particles.rotation.y -= 0.0015;

  let s = 1 + Math.sin(t * 2) * 0.03;                       // idle breathing
  if (speaking) s = 1 + Math.sin(t * 11) * 0.09;            // talk pulse
  if (thinking) s = 1 + Math.sin(t * 5) * 0.05;
  if (poke > 0) { s *= 1 + poke * 0.35; poke *= 0.9; if (poke < 0.02) poke = 0; }
  orb.scale.setScalar(s);

  shellMat.color.lerp(targetColor, 0.05);
  shellMat.emissive.copy(tmpColor.copy(targetColor).multiplyScalar(0.55));
  glowMat.color.copy(targetColor);
  pMat.color.copy(tmpColor.copy(targetColor).lerp(new THREE.Color(0xffffff), 0.4));
  coreLight.color.copy(targetColor);
  ring.material.color.copy(targetColor);
  ring.material.opacity = 0.18 + (speaking ? Math.abs(Math.sin(t * 8)) * 0.3 : Math.sin(t * 2) * 0.06 + 0.06);

  orb.position.y = 0.15 + Math.sin(t * 1.4) * 0.08;
  stars.rotation.y += 0.0004;

  controls.update();
  renderer.render(scene, camera);
}
animate();

/* ============================== CHAT CLIENT ============================== */
const $ = (id) => document.getElementById(id);
const messagesEl = $("messages"), inputEl = $("input"), statusDot = $("statusDot"), statusText = $("statusText");

let sessionId = null;
let voiceOn = true;
let typingTimer = null;

function setStatus(mode, text) {
  statusDot.className = mode;
  statusText.textContent = text;
}

function addMessage(role, html) {
  const div = document.createElement("div");
  div.className = "msg " + role;
  if (role === "ai" || role === "user") div.innerHTML = '<span class="who">' + (role === "ai" ? "nova" : "you") + "</span>" + html;
  else div.textContent = html;
  messagesEl.appendChild(div);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return div;
}

function typeOut(el, text) {
  clearInterval(typingTimer);
  const words = text.split(" ");
  let i = 0;
  typingTimer = setInterval(() => {
    i++;
    el.innerHTML = '<span class="who">nova</span>' + words.slice(0, i).join(" ");
    messagesEl.scrollTop = messagesEl.scrollHeight;
    if (i >= words.length) clearInterval(typingTimer);
  }, 28);
}

function speak(text) {
  if (!voiceOn || !("speechSynthesis" in window)) return;
  speechSynthesis.cancel();
  const clean = text.replace(/[*_`#>\[\]]/g, "").slice(0, 400);
  const u = new SpeechSynthesisUtterance(clean);
  u.rate = 1.02;
  speechSynthesis.speak(u);
}

async function send(text) {
  text = (text || inputEl.value).trim();
  if (!text) return;
  inputEl.value = "";
  addMessage("user", text);
  thinking = true; speaking = false;
  setStatus("thinking", "thinking…");

  const tp = document.createElement("div");
  tp.className = "msg ai";
  tp.innerHTML = '<span class="who">nova</span><span class="typing"><i></i><i></i><i></i></span>';
  messagesEl.appendChild(tp);
  messagesEl.scrollTop = messagesEl.scrollHeight;

  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, session_id: sessionId }),
    });
    const reader = res.body.getReader();
    const dec = new TextDecoder();
    let buf = "";
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buf += dec.decode(value, { stream: true });
      const parts = buf.split("\n\n");
      buf = parts.pop();
      for (const line of parts) {
        if (!line.startsWith("data: ")) continue;
        const evt = JSON.parse(line.slice(6));
        if (evt.type === "session") sessionId = evt.session_id;
        else if (evt.type === "tool") {
          tp.remove();
          addMessage("tool", "⚙ " + evt.text);
          setStatus("thinking", "using a tool…");
        } else if (evt.type === "tool_result") {
          addMessage("tool", "↳ " + evt.text.slice(0, 220));
          setStatus("thinking", "reading the result…");
        } else if (evt.type === "done") {
          tp.remove();
          const el = addMessage("ai", "");
          typeOut(el, evt.text);
          thinking = false; speaking = true;
          setStatus("speaking", "speaking…");
          targetColor.setHex(moodFor(evt.text));
          speak(evt.text);
          setTimeout(() => { speaking = false; setStatus("idle", "online — ask me anything"); }, Math.min(evt.text.length * 60, 9000));
        }
      }
    }
  } catch (e) {
    tp.remove();
    addMessage("ai", "⚠ Connection trouble — is the server running? (" + e.message + ")");
  }
  thinking = false;
  if (!speaking) setStatus("idle", "online — ask me anything");
}

/* ---- events ---- */
$("composer").addEventListener("submit", (e) => { e.preventDefault(); send(); });
$("newChat").addEventListener("click", async () => {
  const r = await fetch("/new_session", { method: "POST" });
  sessionId = (await r.json()).session_id;
  messagesEl.innerHTML = "";
  addMessage("ai", "Fresh start. What are we doing today?");
});
$("voiceToggle").addEventListener("click", () => {
  voiceOn = !voiceOn;
  $("voiceToggle").textContent = voiceOn ? "🔊 voice" : "🔇 voice";
  if (!voiceOn) speechSynthesis.cancel();
});

/* ---- voice input ---- */
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
if (SR) {
  const rec = new SR();
  rec.lang = "en-US";
  rec.onresult = (e) => { inputEl.value = e.results[0][0].transcript; send(); };
  rec.onend = () => $("micBtn").classList.remove("listening");
  $("micBtn").addEventListener("click", () => {
    $("micBtn").classList.add("listening");
    try { rec.start(); } catch (_) { /* already listening */ }
  });
} else {
  $("micBtn").style.display = "none";
}

/* ---- quick prompt chips ---- */
const PROMPTS = [
  "What's on my to-do list?",
  "Add 'finish the GenAI project' to my todos",
  "What's the weather in Mumbai?",
  "Search the web for the latest AI news",
  "Calculate 18% tip on $84.50",
  "Remember that my wifi password is on the fridge",
];
const chipsEl = $("chips");
PROMPTS.forEach((p) => {
  const b = document.createElement("button");
  b.className = "chip";
  b.textContent = p.length > 34 ? p.slice(0, 34) + "…" : p;
  b.title = p;
  b.onclick = () => send(p);
  chipsEl.appendChild(b);
});

/* ---- greeting ---- */
addMessage("ai", "Hey, I'm NOVA ✨ your personal assistant. I can manage your to-dos, remember notes, search the web, check the weather and do math. Try a quick prompt below — or just talk to me.");