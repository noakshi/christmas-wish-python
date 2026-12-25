from flask import Flask, request, redirect, jsonify
import json
import os
import html
import uuid
import hashlib
import secrets

app = Flask(__name__)
BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "wishes.json")

# Spots on the tree where gift wishes will hang: (left %, top %)
SPOTS = [
    (50, 20), (42, 28), (58, 30), (38, 40), (50, 38), (62, 43),
    (35, 53), (47, 51), (60, 56), (42, 63), (55, 66), (50, 30),
    (40, 48), (58, 50), (46, 58), (52, 45),
]

# The 9 boxes in the Minecraft hotbar at the bottom of the tree image.
# The wish writer chooses a favourite box, and that box hangs on the tree.
BOXES = [
    ("axe", "Diamond Axe", "🪓"),
    ("leaves", "Leaves", "🌿"),
    ("mushroom1", "Red Mushroom", "🍄"),
    ("mushroom2", "Red Mushroom", "🍄"),
    ("glowstone", "Glowstone", "🌟"),
    ("red", "Red Block", "🟥"),
    ("gold", "Gold Block", "🟨"),
    ("snow", "Snow Block", "⬜"),
    ("classic", "Classic Gift", "🎁"),
]
BOX_ICONS = {key: icon for key, label, icon in BOXES}


def load_wishes():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        wishes = json.load(f)
    changed = False
    for wish in wishes:
        if "id" not in wish:
            wish["id"] = uuid.uuid4().hex[:10]
            changed = True
    if changed:
        save_wishes(wishes)
    return wishes


def save_wishes(wishes):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(wishes, f, ensure_ascii=False, indent=2)


def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def is_owner(wish):
    # Only the browser that created the wish has its secret cookie.
    token = request.cookies.get(f"wish_owner_{wish.get('id')}")
    return bool(
        token
        and wish.get("owner_hash")
        and secrets.compare_digest(token_hash(token), wish["owner_hash"])
    )


def load_admin_key():
    # The admin key can come from the environment when the site is
    # deployed online. Locally it is saved in admin_key.txt, which
    # is listed in .gitignore so it never goes to GitHub.
    env_key = os.environ.get("CHRISTMAS_ADMIN_KEY", "").strip()
    if env_key:
        return env_key
    key_file = os.path.join(BASE, "admin_key.txt")
    try:
        if os.path.exists(key_file):
            with open(key_file, "r", encoding="utf-8") as f:
                saved_key = f.read().strip()
            if saved_key:
                return saved_key
        new_key = secrets.token_urlsafe(18)
        with open(key_file, "w", encoding="utf-8") as f:
            f.write(new_key)
        return new_key
    except OSError:
        return secrets.token_urlsafe(18)


ADMIN_KEY = load_admin_key()


def is_admin():
    # Only the admin browser, which opened the secret admin link
    # once, has this cookie. Nobody else ever sees Delete.
    token = request.cookies.get("christmas_admin")
    return bool(
        token
        and secrets.compare_digest(token_hash(token), token_hash(ADMIN_KEY))
    )


PAGE = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Merry Christmas - Wish Tree</title>
<link href="https://fonts.googleapis.com/css2?family=Mountains+of+Christmas:wght@700&family=Nunito:wght@400;700;800&display=swap" rel="stylesheet">
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: Nunito, Arial, sans-serif;
    background: #0d2238;
    color: white;
    min-height: 100vh;
    overflow-x: hidden;
  }
  #snow { position: fixed; inset: 0; pointer-events: none; z-index: 20; }
  .wrap { max-width: 980px; margin: 0 auto; padding: 24px 16px 48px; position: relative; z-index: 2; }
  h1, h2 {
    font-family: "Mountains of Christmas", cursive;
    text-align: center;
    margin: 8px 0;
    letter-spacing: 1px;
  }
  h1 {
    font-size: clamp(44px, 9vw, 84px);
    animation: glow 2.4s ease-in-out infinite alternate;
  }
  h2 { font-size: clamp(34px, 6vw, 52px); }
  @keyframes glow {
    from { text-shadow: 0 0 8px rgba(255,255,255,.35); }
    to { text-shadow: 0 0 24px rgba(255,215,120,.95), 0 0 42px rgba(255,120,120,.55); }
  }
  button {
    font-family: Nunito, Arial, sans-serif;
    font-weight: 800;
    border: 0;
    border-radius: 999px;
    padding: 12px 22px;
    cursor: pointer;
    background: #c62828;
    color: white;
    font-size: 16px;
  }
  button:hover { filter: brightness(1.12); }
  .stage {
    position: relative;
    border-radius: 24px;
    overflow: hidden;
    box-shadow: 0 18px 50px rgba(0,0,0,.45);
    background: #07182b;
    margin-top: 18px;
  }
  .stage img.tree { width: 100%; display: block; animation: breathe 5s ease-in-out infinite alternate; }
  @keyframes breathe { from { filter: brightness(1); } to { filter: brightness(1.08); } }
  .twinkle {
    position: absolute;
    width: 7px; height: 7px;
    border-radius: 50%;
    background: #ffe082;
    box-shadow: 0 0 12px 4px rgba(255,224,130,.8);
    animation: twinkle 1.6s ease-in-out infinite alternate;
    pointer-events: none;
    z-index: 2;
  }
  @keyframes twinkle { from { opacity: .25; transform: scale(.7); } to { opacity: 1; transform: scale(1.25); } }
  .gift {
    position: absolute;
    transform: translate(-50%, 0);
    transform-origin: top center;
    background: transparent;
    border: 0;
    padding: 0;
    line-height: 1;
    font-size: clamp(36px, 6.5vw, 58px);
    cursor: pointer;
    z-index: 4;
    animation: sway 3s ease-in-out infinite alternate;
    filter: drop-shadow(0 9px 10px rgba(0,0,0,.38));
  }
  .gift::before {
    content: "";
    position: absolute;
    top: -21px; left: 50%;
    width: 2px; height: 21px;
    background: #ffd54f;
  }
  .gift:hover { scale: 1.16; }
  .gift.opened { scale: 1.22; }
  .hotbar-slot {
    position: absolute;
    top: 95.6%;
    height: 4.4%;
    background: transparent;
    border: 3px solid transparent;
    border-radius: 2px;
    padding: 0;
    cursor: pointer;
    z-index: 6;
  }
  .hotbar-slot:hover {
    border-color: rgba(255,255,255,.8);
    background: rgba(255,255,255,.13);
  }
  .hotbar-slot.selected {
    border-color: white;
    background: rgba(255,255,255,.16);
    box-shadow: 0 0 0 2px rgba(0,0,0,.65), 0 0 14px rgba(255,255,255,.75);
  }
  #selectedBox { color: #ffd54f; margin-top: 4px; }
  .choose-note { text-align: center; opacity: .92; margin: 4px 0 10px; }
  .creeper-wrap {
    position: absolute;
    bottom: 6.5%;
    width: min(175px, 24%);
    z-index: 7;
    pointer-events: none;
    transition: transform .7s cubic-bezier(.34,1.56,.64,1);
  }
  .creeper-wrap.from-left { left: 1.5%; transform: translateX(-118%) rotate(-4deg); }
  .creeper-wrap.from-right { right: 1.5%; transform: translateX(118%) rotate(4deg); }
  .creeper-wrap.peek { transform: translateX(0) rotate(0); }
  .creeper-wrap.from-right .creeper img { transform: scaleX(-1); }
  .creeper-bubble {
    position: absolute;
    bottom: 100%;
    left: 50%;
    transform: translateX(-50%);
    margin-bottom: 10px;
    background: white;
    color: #17301f;
    font-weight: 800;
    font-size: clamp(13px, 2.6vw, 18px);
    padding: 8px 13px;
    border-radius: 999px;
    white-space: nowrap;
    box-shadow: 0 10px 24px rgba(0,0,0,.35);
    pointer-events: none;
  }
  .creeper-wrap.from-left .creeper-bubble { left: 58%; }
  .creeper-wrap.from-right .creeper-bubble { left: 42%; }
  .creeper-bubble::after {
    content: "";
    position: absolute;
    top: 100%;
    left: 50%;
    transform: translateX(-50%);
    border: 8px solid transparent;
    border-top-color: white;
    border-bottom: 0;
  }
  .creeper {
    display: block;
    width: 100%;
    background: transparent;
    padding: 0;
    border-radius: 0;
    pointer-events: auto;
    animation: creeperBob 1.15s ease-in-out infinite alternate;
  }
  .creeper img {
    width: 100%;
    display: block;
    pointer-events: none;
    filter: drop-shadow(0 14px 14px rgba(0,0,0,.45));
  }
  @keyframes creeperBob {
    from { transform: translateY(0) rotate(-1deg); }
    to { transform: translateY(-7px) rotate(1deg); }
  }
  .creeper-wrap.boom .creeper { animation: creeperBoom .55s ease-out forwards; }
  @keyframes creeperBoom {
    30% { transform: scale(1.18) rotate(-3deg); opacity: 1; }
    100% { transform: scale(.15) rotate(14deg); opacity: 0; }
  }
  .golden-apple {
    position: absolute;
    left: 50%;
    bottom: 22%;
    font-size: clamp(34px, 6vw, 52px);
    line-height: 1;
    opacity: 0;
    pointer-events: none;
    filter: sepia(1) saturate(5) hue-rotate(2deg) brightness(1.15) drop-shadow(0 0 12px rgba(255,215,0,.9));
  }
  .golden-apple.show { animation: appleDrop 1.45s ease-out forwards; }
  @keyframes appleDrop {
    0% { opacity: 0; transform: translate(-50%, -90px) scale(.5) rotate(-18deg); }
    35% { opacity: 1; transform: translate(-50%, 26px) scale(1.1) rotate(8deg); }
    55% { transform: translate(-50%, 8px) scale(1) rotate(0); }
    80% { opacity: 1; }
    100% { opacity: 0; transform: translate(-50%, 18px) scale(.9); }
  }
  .achievement {
    position: absolute;
    top: 14px;
    right: 14px;
    z-index: 11;
    max-width: 78%;
    background: rgba(28,28,28,.95);
    border: 3px solid #6b6b6b;
    border-radius: 6px;
    padding: 11px 16px;
    font-weight: 800;
    box-shadow: 0 14px 34px rgba(0,0,0,.5);
    opacity: 0;
    transform: translateX(125%);
    transition: transform .45s cubic-bezier(.34,1.4,.64,1), opacity .3s;
    pointer-events: none;
  }
  .achievement span { display: block; color: #ffff55; font-size: 14px; }
  .achievement.show { opacity: 1; transform: translateX(0); }
  .confetti {
    position: absolute;
    width: 9px;
    height: 14px;
    border-radius: 2px;
    z-index: 9;
    pointer-events: none;
  }
  .stage.shake { animation: stageShake .45s ease-in-out; }
  @keyframes stageShake {
    0%, 100% { transform: translate(0, 0) rotate(0); }
    25% { transform: translate(-5px, 2px) rotate(-.4deg); }
    55% { transform: translate(5px, -2px) rotate(.4deg); }
    80% { transform: translate(-3px, 1px) rotate(-.2deg); }
  }
  @keyframes sway { from { rotate: -4deg; } to { rotate: 4deg; } }
  .panel {
    margin-top: 24px;
    background: rgba(255,255,255,.09);
    border: 1px solid rgba(255,255,255,.18);
    border-radius: 22px;
    padding: 22px;
    backdrop-filter: blur(6px);
  }
  .gift-popup {
    position: absolute;
    z-index: 10;
    width: min(270px, 80vw);
    background: rgba(255,248,220,.98);
    color: #17301f;
    border-radius: 16px;
    padding: 16px 16px 14px;
    box-shadow: 0 16px 38px rgba(0,0,0,.45);
    text-align: center;
    display: none;
  }
  #closePopup {
    position: absolute;
    top: 6px; right: 6px;
    width: 30px; height: 30px;
    padding: 0;
    border-radius: 50%;
    line-height: 1;
  }
  #revealName { color: #b71c1c; font-size: 21px; margin: 2px 18px 4px; word-break: break-word; }
  #revealWish { font-size: 17px; line-height: 1.4; margin: 6px 0 14px; word-break: break-word; }
  .gift-popup input, .gift-popup textarea { border: 1px solid #d8c9a3; }
  .gift-popup form button { width: 100%; background: #1b8a43; margin-top: 8px; }
  #editBtn, #deleteBtn { padding: 10px 14px; font-size: 15px; margin: 2px; }
  #deleteBtn { background: #8e1414; }
  input, textarea {
    width: 100%;
    padding: 13px;
    margin: 8px 0;
    border-radius: 12px;
    border: 0;
    font-size: 16px;
    font-family: Nunito, Arial, sans-serif;
  }
  .panel form button { width: 100%; background: #1b8a43; margin-top: 8px; }
  #cancelEdit { background: #546e7a; }
  .count { text-align: center; opacity: .92; font-weight: 700; }
</style>
</head>
<body>
<canvas id="snow"></canvas>
<div class="wrap">
  <h1>Merry Christmas</h1>

  <div class="stage" id="stage">
    <img class="tree" src="/static/tree.webp" alt="Minecraft Christmas tree">
    __GIFTS__
    __SLOTS__
    <div class="creeper-wrap from-left" id="creeperWrap">
      <div class="creeper-bubble" id="creeperBubble">Sss... Merry Christmas!</div>
      <button class="creeper" id="creeperBtn" type="button" tabindex="-1" aria-label="Catch the Santa Creeper">
        <img src="/static/creeper.png" alt="Santa Creeper">
      </button>
      <div class="golden-apple" id="goldenApple">🍎</div>
    </div>
    <div class="achievement" id="achievement"><span>Achievement Unlocked!</span>🏆 Creeper Friend!</div>
    <div class="gift-popup" id="giftPopup">
      <button id="closePopup" type="button" aria-label="Close">&times;</button>
      <h3 id="revealName"></h3>
      <p id="revealWish"></p>
      <button id="editBtn" type="button" style="display:none">Edit Message</button>
      <button id="deleteBtn" type="button" style="display:none">Delete Wish</button>
      <form id="editForm" method="post" style="display:none">
        <input id="editName" name="name" placeholder="Your name" maxlength="30">
        <textarea id="editWish" name="wish" placeholder="Write your wish here..." maxlength="200" required></textarea>
        <button type="submit">Save Changes</button>
        <button id="cancelEdit" type="button">Cancel</button>
      </form>
    </div>
  </div>

  <p class="count"><span id="countNumber">__COUNT__</span> gift wishes hanging on the tree. Tap a gift box to open it.</p>
  <p class="count" id="selectedBox">Selected box: Classic Gift</p>

  <div class="panel">
    <h2>Write a Wish</h2>
    <p class="choose-note">Choose your favourite box from the hotbar on the tree, then write your wish.</p>
    <form method="post">
      <input type="hidden" name="box" id="boxInput" value="classic">
      <input name="name" placeholder="Your name" maxlength="30">
      <textarea name="wish" placeholder="Write your wish here..." maxlength="200" required></textarea>
      <button type="submit">Hang My Gift on the Tree</button>
    </form>
  </div>
</div>

<script>
// Twinkling lights on the tree
const stage = document.getElementById("stage");
for (let i = 0; i < 42; i++) {
  const dot = document.createElement("span");
  dot.className = "twinkle";
  dot.style.left = (30 + Math.random() * 42) + "%";
  dot.style.top = (14 + Math.random() * 58) + "%";
  dot.style.animationDelay = (Math.random() * 1.6) + "s";
  stage.appendChild(dot);
}

// Falling snow, so the page feels alive
const canvas = document.getElementById("snow");
const ctx = canvas.getContext("2d");
let flakes = [];
function resizeSnow() {
  canvas.width = innerWidth;
  canvas.height = innerHeight;
  flakes = Array.from({length: 130}, () => ({
    x: Math.random() * canvas.width,
    y: Math.random() * canvas.height,
    r: 1 + Math.random() * 3,
    s: .5 + Math.random() * 1.6,
    drift: Math.random() * 1 - .5
  }));
}
addEventListener("resize", resizeSnow);
resizeSnow();
(function drawSnow() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "rgba(255,255,255,.9)";
  for (const f of flakes) {
    ctx.beginPath();
    ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
    ctx.fill();
    f.y += f.s;
    f.x += f.drift;
    if (f.y > canvas.height) { f.y = -5; f.x = Math.random() * canvas.width; }
  }
  requestAnimationFrame(drawSnow);
})();

// Choose a favourite box from the live Minecraft hotbar
const boxInput = document.getElementById("boxInput");
const selectedBox = document.getElementById("selectedBox");
function chooseBox(el) {
  document.querySelectorAll(".hotbar-slot.selected").forEach(s => s.classList.remove("selected"));
  el.classList.add("selected");
  boxInput.value = el.dataset.box;
  selectedBox.textContent = "Selected box: " + el.dataset.label;
}

// Click a gift box to reveal the name and wish inside
let currentGift = null;
const giftPopup = document.getElementById("giftPopup");
const revealName = document.getElementById("revealName");
const revealWish = document.getElementById("revealWish");
const editBtn = document.getElementById("editBtn");
const deleteBtn = document.getElementById("deleteBtn");
const countNumber = document.getElementById("countNumber");
const editForm = document.getElementById("editForm");
const editName = document.getElementById("editName");
const editWish = document.getElementById("editWish");

function positionPopup() {
  if (!currentGift || giftPopup.style.display === "none") return;
  const stageRect = stage.getBoundingClientRect();
  const giftRect = currentGift.getBoundingClientRect();
  const popupWidth = giftPopup.offsetWidth;
  const popupHeight = giftPopup.offsetHeight;
  let left = giftRect.left - stageRect.left + giftRect.width / 2 - popupWidth / 2;
  left = Math.max(8, Math.min(left, stageRect.width - popupWidth - 8));
  let top = giftRect.top - stageRect.top - popupHeight - 14;
  if (top < 8) top = giftRect.bottom - stageRect.top + 14;
  top = Math.max(8, Math.min(top, stageRect.height - popupHeight - 8));
  giftPopup.style.left = left + "px";
  giftPopup.style.top = top + "px";
}

function openGift(el) {
  document.querySelectorAll(".gift.opened").forEach(g => g.classList.remove("opened"));
  currentGift = el;
  el.classList.add("opened");
  revealName.textContent = el.dataset.name;
  revealWish.textContent = el.dataset.wish;
  const mine = el.dataset.canEdit === "1";
  editBtn.style.display = mine ? "inline-block" : "none";
  deleteBtn.style.display = el.dataset.canDelete === "1" ? "inline-block" : "none";
  editForm.style.display = "none";
  giftPopup.style.display = "block";
  positionPopup();
}

document.getElementById("closePopup").addEventListener("click", function () {
  giftPopup.style.display = "none";
  document.querySelectorAll(".gift.opened").forEach(g => g.classList.remove("opened"));
  currentGift = null;
});

window.addEventListener("resize", positionPopup);

editBtn.addEventListener("click", function () {
  if (!currentGift) return;
  editName.value = currentGift.dataset.name === "Anonymous" ? "" : currentGift.dataset.name;
  editWish.value = currentGift.dataset.wish;
  editForm.style.display = "block";
  editBtn.style.display = "none";
  deleteBtn.style.display = "none";
  positionPopup();
});

document.getElementById("cancelEdit").addEventListener("click", function () {
  editForm.style.display = "none";
  editBtn.style.display = "inline-block";
  deleteBtn.style.display = currentGift && currentGift.dataset.canDelete === "1" ? "inline-block" : "none";
  positionPopup();
});

deleteBtn.addEventListener("click", async function () {
  if (!currentGift) return;
  if (!confirm("Delete this wish forever?")) return;
  const gift = currentGift;
  const response = await fetch(gift.dataset.delete, { method: "POST" });
  if (!response.ok) return;
  gift.remove();
  giftPopup.style.display = "none";
  currentGift = null;
  countNumber.textContent = Math.max(0, parseInt(countNumber.textContent, 10) - 1);
});

editForm.addEventListener("submit", async function (event) {
  event.preventDefault();
  if (!currentGift) return;
  const response = await fetch(currentGift.dataset.edit, {
    method: "POST",
    body: new FormData(editForm)
  });
  if (!response.ok) return;
  const data = await response.json();
  currentGift.dataset.name = data.name;
  currentGift.dataset.wish = data.wish;
  revealName.textContent = data.name;
  revealWish.textContent = data.wish;
  editForm.style.display = "none";
  editBtn.style.display = "inline-block";
  deleteBtn.style.display = currentGift.dataset.canDelete === "1" ? "inline-block" : "none";
  positionPopup();
});

// Christmas song made in the browser: Jingle Bells melody.
// There is no play or pause button. Browsers block sound before the
// first tap or click, so the song starts by itself on the first
// interaction anywhere on the page, then loops forever.
let audio = null;
let musicScheduled = false;
const NOTES = { C:261.63, D:293.66, E:329.63, F:349.23, G:392.00, A:440.00, B:493.88, C5:523.25 };
const SONG = [
  ["E",1],["E",1],["E",2],["E",1],["E",1],["E",2],
  ["E",1],["G",1],["C",1.5],["D",.5],["E",4],
  ["F",1],["F",1],["F",1.5],["F",.5],["F",1],["E",1],["E",.5],["E",.5],
  ["E",1],["D",1],["D",1],["E",1],["D",2],["G",2]
];
function playNote(freq, start, beats) {
  const osc = audio.createOscillator();
  const gain = audio.createGain();
  osc.type = "triangle";
  osc.frequency.value = freq;
  gain.gain.setValueAtTime(.0001, start);
  gain.gain.exponentialRampToValueAtTime(.22, start + .03);
  gain.gain.exponentialRampToValueAtTime(.0001, start + beats * .34);
  osc.connect(gain).connect(audio.destination);
  osc.start(start);
  osc.stop(start + beats * .36);
}
function scheduleSong() {
  let time = audio.currentTime + .08;
  let total = 0;
  for (const [note, beats] of SONG) {
    playNote(NOTES[note], time, beats);
    time += beats * .36;
    total += beats * .36;
  }
  setTimeout(scheduleSong, total * 1000 + 500);
}
function startMusic() {
  if (!audio) audio = new (window.AudioContext || window.webkitAudioContext)();
  audio.resume().then(function () {
    if (!musicScheduled && audio.state === "running") {
      musicScheduled = true;
      scheduleSong();
    }
  });
}
window.addEventListener("pointerdown", startMusic);
window.addEventListener("keydown", startMusic);
window.addEventListener("load", function () {
  try { startMusic(); } catch (e) {}
});
// Santa Creeper: peeks out from beside the tree every little while.
// Click him for a confetti BOOM, a golden apple and an achievement.
// The wish boxes are never harmed.
const creeperWrap = document.getElementById("creeperWrap");
const creeperBtn = document.getElementById("creeperBtn");
const creeperBubble = document.getElementById("creeperBubble");
const goldenApple = document.getElementById("goldenApple");
const achievement = document.getElementById("achievement");
let creeperTimer = null;
let creeperHideTimer = null;
let achievementTimer = null;
let creeperBusy = false;

function scheduleCreeper(delay) {
  clearTimeout(creeperTimer);
  creeperTimer = setTimeout(peekCreeper, delay);
}

function peekCreeper() {
  if (creeperBusy) return;
  creeperBusy = true;
  const side = Math.random() < .5 ? "from-left" : "from-right";
  creeperWrap.className = "creeper-wrap " + side;
  creeperBubble.textContent = "Sss... Merry Christmas!";
  goldenApple.classList.remove("show");
  creeperBtn.tabIndex = 0;
  void creeperWrap.offsetWidth;
  requestAnimationFrame(function () { creeperWrap.classList.add("peek"); });
  creeperHideTimer = setTimeout(hideCreeper, 6500);
}

function hideCreeper() {
  creeperWrap.classList.remove("peek");
  creeperBtn.tabIndex = -1;
  creeperBusy = false;
  scheduleCreeper(18000 + Math.random() * 12000);
}

function playCreeperBoom() {
  if (!audio) return;
  try {
    audio.resume();
    const start = audio.currentTime + .03;
    const length = Math.floor(audio.sampleRate * .45);
    const buffer = audio.createBuffer(1, length, audio.sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < length; i++) data[i] = Math.random() * 2 - 1;
    const noise = audio.createBufferSource();
    noise.buffer = buffer;
    const hissFilter = audio.createBiquadFilter();
    hissFilter.type = "highpass";
    hissFilter.frequency.value = 1400;
    const hissGain = audio.createGain();
    hissGain.gain.setValueAtTime(.0001, start);
    hissGain.gain.exponentialRampToValueAtTime(.16, start + .12);
    hissGain.gain.exponentialRampToValueAtTime(.0001, start + .45);
    noise.connect(hissFilter).connect(hissGain).connect(audio.destination);
    noise.start(start);
    const pop = audio.createOscillator();
    const popGain = audio.createGain();
    pop.type = "square";
    pop.frequency.setValueAtTime(190, start + .42);
    pop.frequency.exponentialRampToValueAtTime(42, start + .72);
    popGain.gain.setValueAtTime(.0001, start + .42);
    popGain.gain.exponentialRampToValueAtTime(.2, start + .47);
    popGain.gain.exponentialRampToValueAtTime(.0001, start + .75);
    pop.connect(popGain).connect(audio.destination);
    pop.start(start + .42);
    pop.stop(start + .78);
  } catch (e) {}
}

function confettiBoom() {
  const stageRect = stage.getBoundingClientRect();
  const rect = creeperBtn.getBoundingClientRect();
  const originX = rect.left - stageRect.left + rect.width / 2;
  const originY = rect.top - stageRect.top + rect.height / 2;
  const colors = ["#e53935", "#43a047", "#ffd54f", "#ffffff", "#f48fb1", "#64b5f6"];
  for (let i = 0; i < 46; i++) {
    const piece = document.createElement("span");
    piece.className = "confetti";
    piece.style.left = originX + "px";
    piece.style.top = originY + "px";
    piece.style.background = colors[i % colors.length];
    stage.appendChild(piece);
    const angle = Math.random() * Math.PI * 2;
    const distance = 70 + Math.random() * 190;
    const x = Math.cos(angle) * distance;
    const y = Math.sin(angle) * distance - 70;
    const spin = (Math.random() * 720 - 360) + "deg";
    const animation = piece.animate([
      { transform: "translate(-50%, -50%) rotate(0deg)", opacity: 1 },
      { transform: "translate(calc(-50% + " + x + "px), calc(-50% + " + (y + 150) + "px)) rotate(" + spin + ")", opacity: 0 }
    ], { duration: 950 + Math.random() * 550, easing: "cubic-bezier(.17,.67,.35,1)" });
    animation.onfinish = function () { piece.remove(); };
  }
}

creeperBtn.addEventListener("click", function () {
  if (!creeperWrap.classList.contains("peek") || creeperWrap.classList.contains("boom")) return;
  clearTimeout(creeperHideTimer);
  creeperWrap.classList.add("boom");
  creeperBubble.textContent = "BOOM! Merry Christmas!";
  creeperBtn.tabIndex = -1;
  playCreeperBoom();
  confettiBoom();
  goldenApple.classList.remove("show");
  void goldenApple.offsetWidth;
  goldenApple.classList.add("show");
  stage.classList.remove("shake");
  void stage.offsetWidth;
  stage.classList.add("shake");
  achievement.classList.add("show");
  clearTimeout(achievementTimer);
  achievementTimer = setTimeout(function () { achievement.classList.remove("show"); }, 3600);
  setTimeout(hideCreeper, 1550);
});

scheduleCreeper(4000);
</script>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        name = request.form.get("name", "").strip()[:30] or "Anonymous"
        wish = request.form.get("wish", "").strip()[:200]
        box = request.form.get("box", "classic")
        if box not in BOX_ICONS:
            box = "classic"
        if wish:
            wishes = load_wishes()
            wish_id = uuid.uuid4().hex[:10]
            token = secrets.token_urlsafe(32)
            wishes.append({
                "id": wish_id,
                "name": name,
                "wish": wish,
                "box": box,
                "owner_hash": token_hash(token),
            })
            save_wishes(wishes)
            response = redirect("/")
            response.set_cookie(
                f"wish_owner_{wish_id}",
                token,
                max_age=60 * 60 * 24 * 365,
                httponly=True,
                samesite="Lax",
            )
            return response
        return redirect("/")

    wishes = load_wishes()
    admin = is_admin()
    gifts = []
    for i, w in enumerate(reversed(wishes)):
        left, top = SPOTS[i % len(SPOTS)]
        shift = (i // len(SPOTS)) * 2
        icon = BOX_ICONS.get(w.get("box", "classic"), "🎁")
        gifts.append(
            f"<button type='button' class='gift' "
            f"style='left:{left + shift}%;top:{top}%;"
            f"animation-delay:{(i % 5) * 0.35}s' "
            f"aria-label='Open a gift wish' "
            f"data-name=\"{html.escape(w['name'], quote=True)}\" "
            f"data-wish=\"{html.escape(w['wish'], quote=True)}\" "
            f"data-edit='/edit/{w['id']}' "
            f"data-delete='/delete/{w['id']}' "
            f"data-can-edit='{'1' if is_owner(w) else '0'}' "
            f"data-can-delete='{'1' if admin else '0'}' "
            f"onclick='openGift(this)'>{icon}</button>"
        )

    slots = []
    for i, (key, label, icon) in enumerate(BOXES):
        left = 23.3 + i * 5.955
        selected = " selected" if key == "classic" else ""
        slots.append(
            f"<button type='button' class='hotbar-slot{selected}' "
            f"style='left:{left:.3f}%;width:5.955%' "
            f"aria-label='Choose {label}' "
            f"data-box='{key}' data-label='{label}' "
            f"onclick='chooseBox(this)'></button>"
        )

    return (
        PAGE.replace("__GIFTS__", "".join(gifts))
        .replace("__SLOTS__", "".join(slots))
        .replace("__COUNT__", str(len(wishes)))
    )


@app.route("/edit/<wish_id>", methods=["POST"])
def edit_wish(wish_id):
    wishes = load_wishes()
    for wish in wishes:
        if wish.get("id") == wish_id:
            if not is_owner(wish):
                return jsonify({"ok": False}), 403
            name = request.form.get("name", "").strip()[:30] or "Anonymous"
            text = request.form.get("wish", "").strip()[:200]
            if text:
                wish["name"] = name
                wish["wish"] = text
                save_wishes(wishes)
            return jsonify({"ok": True, "name": wish["name"], "wish": wish["wish"]})
    return jsonify({"ok": False}), 404


@app.route("/admin/<key>")
def admin_login(key):
    # The person handling the website opens this secret link once.
    # After that, only her browser sees the Delete Wish button.
    if not secrets.compare_digest(key, ADMIN_KEY):
        return "Not found", 404
    response = redirect("/")
    response.set_cookie(
        "christmas_admin",
        ADMIN_KEY,
        max_age=60 * 60 * 24 * 365,
        httponly=True,
        samesite="Lax",
    )
    return response


@app.route("/delete/<wish_id>", methods=["POST"])
def delete_wish(wish_id):
    if not is_admin():
        return jsonify({"ok": False}), 403
    wishes = load_wishes()
    for wish in wishes:
        if wish.get("id") == wish_id:
            wishes.remove(wish)
            save_wishes(wishes)
            return jsonify({"ok": True, "count": len(wishes)})
    return jsonify({"ok": False}), 404


if __name__ == "__main__":
    print("Admin delete link (only for you, do not share it):")
    print(f"http://127.0.0.1:5000/admin/{ADMIN_KEY}")
    app.run(debug=True)
