// The "Make audio" page.

const $ = (id) => document.getElementById(id);
const { tones: TONES, accents: ACCENTS, settingsUrl } = window.APP;

const EXAMPLES = {
  greeting: "Good morning, everyone! Welcome back to class. Today we're going to learn how to talk about our hobbies. Are you ready? Let's begin!",
  weather: "Here is the weather forecast for tomorrow. In the morning, it will be cloudy with a chance of light rain. In the afternoon, the sun will come out, and temperatures will reach twenty-two degrees. Don't forget your umbrella!",
  dialogue: "Once upon a time, there was a little cat called Milo. Milo loved the rain. Every morning, he sat by the window and watched the drops race down the glass. \"One day,\" he said, \"I will go outside and catch one.\"",
  minimal: "ship. sheep. ship. sheep.\n\nbit. beat. bit. beat.\n\nfull. fool. full. fool.",
};

const state = {
  voices: [],
  accent: document.querySelector("#accent-filters .accent-pills .on").dataset.accent,
  gender: "",
  voiceKey: "",
  tone: "neutral",
  speed: 1,
  effect: "none",
  geminiReady: false,  // true when any voice with feelings is ready
  kokoroReady: false,
};

// ---------- Small helpers ----------

function setOn(container, button) {
  container.querySelectorAll(".on").forEach((b) => b.classList.remove("on"));
  button.classList.add("on");
}

function showMessage(text, kind) {
  const box = $("message");
  box.innerHTML = text;
  box.className = "alert " + (kind || "info");
  box.hidden = !text;
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

function currentVoice() {
  return state.voices.find((v) => v.key === state.voiceKey);
}

function moodFor(tone) {
  return TONES[tone] ? tone : "cheerful";
}

function setMood(tone) {
  const cat = $("tone-cat");
  cat.dataset.cat = moodFor(tone);
  window.Cats.fillCats(cat.parentElement);
  cat.classList.remove("bump");
  void cat.offsetWidth; // restart the little animation
  cat.classList.add("bump");
  const mascot = $("mascot");
  mascot.dataset.cat = moodFor(tone);
  window.Cats.fillCats(mascot.parentElement);
}

// ---------- Voices ----------

// A voice that needs a key the teacher hasn't added yet.
const isLocked = (v) => !v.ready && v.provider !== "kokoro";

function voiceCard(v) {
  const locked = isLocked(v);
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "voice" + (v.key === state.voiceKey ? " selected" : "") + (locked ? " locked" : "");
  btn.dataset.key = v.key;
  btn.title = locked ? "Add your free key in Settings to use this voice" : v.description;
  const kind = v.tones.length > 1
    ? '<span class="badge tones">✨ Tones</span>'
    : v.provider === "kokoro"
      ? '<span class="badge free">Free · offline</span>'
      : '<span class="badge free">Free · online</span>';
  btn.innerHTML = `
    ${v.recommended ? '<span class="star">⭐</span>' : ""}
    ${locked ? '<span class="lock">🔒</span>' : ""}
    <span class="avatar">${window.Cats.makeCat({ breed: v.breed })}</span>
    <span class="name">${escapeHtml(v.name)}</span>
    <span class="breed">${window.Cats.BREEDS[v.breed]?.royal ? "👑 " : ""}${escapeHtml(window.Cats.BREEDS[v.breed]?.name || "")}</span>
    <span class="desc">${escapeHtml(v.description)}</span>
    <span class="tags"><span class="badge">${v.gender === "Female" ? "♀ Female" : "♂ Male"}</span>${kind}</span>`;
  btn.addEventListener("click", () => {
    if (locked) {
      const from = v.provider === "fish" ? "Fish Audio" : "Google";
      showMessage(`🔒 <b>${escapeHtml(v.name)}</b> is a ✨ tone voice from ${from}. Add your free ${from} key on the <a href="${settingsUrl}">Settings page</a> to unlock it (it takes about 2 minutes).`, "info");
      return;
    }
    showMessage("");
    state.voiceKey = v.key;
    renderVoices();
  });
  return btn;
}

function unlockCard(count) {
  const a = document.createElement("a");
  a.className = "voice unlock";
  a.href = settingsUrl;
  a.innerHTML = `
    <span class="avatar">${window.Cats.makeCat({ breed: "lion", mood: "excited" })}</span>
    <span class="name">+${count} voices with feelings</span>
    <span class="desc">Cheerful, sad, excited… and more accents!</span>
    <span class="tags"><span class="badge tones">✨ Unlock free</span></span>`;
  return a;
}

function renderVoices() {
  const list = state.voices
    .filter((v) => v.accents.includes(state.accent))
    .filter((v) => !state.gender || v.gender === state.gender)
    .sort((a, b) =>
      isLocked(a) - isLocked(b) ||
      b.recommended - a.recommended);

  // Keep the chosen voice if it's still in the list, otherwise pick the first usable one.
  const usable = list.filter((v) => !isLocked(v));
  if (!usable.some((v) => v.key === state.voiceKey)) {
    state.voiceKey = usable.length ? usable[0].key : "";
  }

  const grid = $("voice-grid");
  grid.innerHTML = "";
  usable.forEach((v) => grid.appendChild(voiceCard(v)));
  const locked = list.length - usable.length;
  if (locked && usable.length) grid.appendChild(unlockCard(locked));

  const empty = $("voice-empty");
  empty.hidden = list.length > 0;
  if (!list.length) {
    $("voice-empty-text").textContent = "No voice matches. Try another accent or choose “Everyone”.";
  }
  if (list.length && !usable.length) {
    empty.hidden = false;
    $("voice-empty-text").innerHTML = `<b>${ACCENTS[state.accent]} English voices come with a free key.</b><br>It takes about 2 minutes to get one. <a href="${settingsUrl}">Go to Settings →</a>`;
  }
  renderTones();
}

// ---------- Tones ----------

function renderTones() {
  const voice = currentVoice();
  const toneCat = $("tone-cat");
  if (voice && toneCat.dataset.breed !== voice.breed) {  // the feelings cat is the chosen voice's cat
    toneCat.dataset.breed = voice.breed;
    window.Cats.fillCats(toneCat.parentElement);
  }
  const catMode = state.effect !== "none";
  const canFeel = voice && (voice.tones.length > 1 || catMode);
  document.querySelectorAll("#tone-grid .tone").forEach((b) => {
    b.disabled = !canFeel && b.dataset.tone !== "neutral";
  });
  if (!canFeel && state.tone !== "neutral") {
    state.tone = "neutral";
    setOn($("tone-grid"), document.querySelector('[data-tone="neutral"]'));
    $("custom-tone").hidden = true;
    setMood("neutral");
  }
  let note = "";
  if (catMode) {
    note = state.effect === "meow"
      ? "🐾 Pure meow: every word becomes a meow, and the meows show the feeling. Great for guessing games!"
      : "😺 The voice sounds like a cat, and the meows at the start and end show the feeling.";
  } else if (voice && !canFeel) {
    note = state.geminiReady
      ? "Free voices always speak in a natural, neutral way. For feelings, choose a voice with ✨ Tones."
      : `Free voices always speak in a natural, neutral way. Want feelings? Add a free Fish Audio or Google key in <a href="${settingsUrl}">Settings</a> to unlock ✨ tone voices.`;
  }
  $("tone-note").innerHTML = note;
  renderSummary();
}

function chosenTone() {
  if (state.tone === "custom") return $("custom-tone-text").value.trim();
  return state.tone;
}

// ---------- Summary and button ----------

function renderSummary() {
  const voice = currentVoice();
  const button = $("speak-button");
  if (!voice) {
    $("summary").textContent = "Choose a voice to continue.";
    button.disabled = true;
    return;
  }
  const tone = chosenTone();
  const toneText = TONES[tone] ? `${TONES[tone].emoji} ${TONES[tone].label}` : `✏️ “${tone || "…"}”`;
  const speedText = document.querySelector("#speed-pills .on").textContent;
  const effect = document.querySelector("#effect-pills .on");
  const catText = state.effect !== "none" ? ` · ${effect.textContent.trim()}` : "";
  $("summary").textContent = `${voice.name} · ${ACCENTS[state.accent]} · ${toneText} · ${speedText}${catText}`;
  const waiting = voice.provider === "kokoro" && !state.kokoroReady;
  button.disabled = waiting;
  if (waiting) $("summary").textContent = "⏳ Free voices are still getting ready, almost there…";
}

// ---------- Getting the free voices ready ----------

async function pollStatus() {
  try {
    const status = await (await fetch("/api/status")).json();
    const k = status.kokoro;
    state.geminiReady = status.gemini || status.fish;
    const wasReady = state.kokoroReady;
    state.kokoroReady = k.state === "ready";
    $("setup-banner").hidden = state.kokoroReady;
    $("setup-progress").style.width = (k.progress || 0) + "%";
    $("retry-download").hidden = k.state !== "error";
    if (k.state === "error") {
      $("setup-title").textContent = "Oh no, the free voices couldn't download 😿";
      $("setup-note").textContent = k.error;
    } else if (!state.kokoroReady) {
      $("setup-title").textContent = `Getting the free voices ready (first time only): ${k.progress || 0}%`;
      setTimeout(pollStatus, 1500);
    }
    if (state.kokoroReady && !wasReady) {
      state.voices.forEach((v) => { if (v.provider === "kokoro") v.ready = true; });
      renderSummary();
    }
  } catch {
    setTimeout(pollStatus, 3000);
  }
}

async function loadVoices() {
  try {
    state.voices = await (await fetch("/api/voices")).json();
    state.kokoroReady = state.voices.some((v) => v.provider === "kokoro" && v.ready);
    state.geminiReady = state.voices.some((v) => v.tones.length > 1 && v.ready);
    renderVoices();
  } catch {
    showMessage("😿 Couldn't load the voices. Is the Lesson Voices window still open?", "error");
  }
}

// ---------- Speak! ----------

async function speak(event) {
  event.preventDefault();
  const voice = currentVoice();
  const tone = chosenTone();
  if (!$("text").value.trim()) {
    showMessage("🐱 Please type some text first (or try an example).", "error");
    $("text").focus();
    return;
  }
  if (state.tone === "custom" && !tone) {
    showMessage("✏️ Describe your own feeling first, or pick one of the buttons.", "error");
    $("custom-tone-text").focus();
    return;
  }
  const button = $("speak-button");
  button.disabled = true;
  button.innerHTML = 'Reading <span class="paws"><span>🐾</span><span>🐾</span><span>🐾</span></span>';
  showMessage("");
  try {
    const response = await fetch("/api/speak", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text: $("text").value,
        voice: state.voiceKey,
        accent: state.accent,
        tone,
        speed: state.speed,
        tags: $("tags").value,
        effect: state.effect,
      }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Something went wrong.");
    $("result-cat").innerHTML = window.Cats.makeCat({ breed: voice.breed, mood: moodFor(tone) });
    $("player").src = data.audio_url;
    $("download").href = data.download_url;
    $("result").hidden = false;
    $("result").scrollIntoView({ behavior: "smooth", block: "center" });
    $("player").play().catch(() => {});
  } catch (error) {
    showMessage("😿 " + escapeHtml(error.message).replace("Settings page", `<a href="${settingsUrl}">Settings page</a>`), "error");
  } finally {
    button.innerHTML = "🐾 Read it aloud!";
    renderSummary();
  }
}

// ---------- Wire up the buttons ----------

$("accent-filters").addEventListener("click", (e) => {
  const b = e.target.closest("[data-accent]");
  if (!b) return;
  document.querySelectorAll("#accent-filters .accent-pills .on").forEach((x) => x.classList.remove("on"));
  b.classList.add("on");
  state.accent = b.dataset.accent;
  renderVoices();
});

$("gender-pills").addEventListener("click", (e) => {
  const b = e.target.closest("[data-gender]");
  if (!b) return;
  setOn($("gender-pills"), b);
  state.gender = b.dataset.gender;
  renderVoices();
});

$("tone-grid").addEventListener("click", (e) => {
  const b = e.target.closest("[data-tone]");
  if (!b || b.disabled) return;
  setOn($("tone-grid"), b);
  state.tone = b.dataset.tone;
  $("custom-tone").hidden = state.tone !== "custom";
  if (state.tone === "custom") $("custom-tone-text").focus();
  setMood(state.tone);
  renderSummary();
});
$("custom-tone-text").addEventListener("input", renderSummary);

$("effect-pills").addEventListener("click", (e) => {
  const b = e.target.closest("[data-effect]");
  if (!b) return;
  setOn($("effect-pills"), b);
  state.effect = b.dataset.effect;
  renderTones();
  if (state.effect !== "none") setMood("excited");
});

$("speed-pills").addEventListener("click", (e) => {
  const b = e.target.closest("[data-speed]");
  if (!b) return;
  setOn($("speed-pills"), b);
  state.speed = parseFloat(b.dataset.speed);
  renderSummary();
});

document.querySelectorAll("[data-example]").forEach((b) =>
  b.addEventListener("click", () => {
    $("text").value = EXAMPLES[b.dataset.example];
    $("text").dispatchEvent(new Event("input"));
  }));

$("text").addEventListener("input", () => {
  const n = $("text").value.length;
  $("counter").textContent = `${n} / ${window.APP.maxLength}`;
  $("counter").classList.toggle("warn", n > window.APP.maxLength * 0.9);
});

$("retry-download").addEventListener("click", async () => {
  await fetch("/api/retry-download", { method: "POST" });
  $("retry-download").hidden = true;
  setTimeout(pollStatus, 500);
});

$("speak-form").addEventListener("submit", speak);

// Text sent here from "Use text again" in the library
const reused = sessionStorage.getItem("lv-text");
if (reused) {
  sessionStorage.removeItem("lv-text");
  $("text").value = reused;
  $("text").dispatchEvent(new Event("input"));
}

loadVoices().then(pollStatus);
