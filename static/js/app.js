// Runs the "Make audio" page.

const $ = (id) => document.getElementById(id);
let allVoices = [];

// Tones teachers use most are listed first.
const FAVOURITE_TONES = ["neutral", "cheerful", "serious", "excited", "calm", "sad",
                         "friendly", "angry", "hopeful", "whispering"];

function prettyTone(tone) {
  const words = tone.replace(/[-_]/g, " ");
  return words.charAt(0).toUpperCase() + words.slice(1);
}

function showMessage(text, kind) {
  const box = $("message");
  box.textContent = text;
  box.className = "alert " + (kind || "");
  box.hidden = !text;
}

function fillSpeakers() {
  const gender = $("gender").value;
  const accent = $("accent").value;
  const matches = allVoices.filter((v) => v.gender === gender && v.accent === accent);
  const select = $("voice");
  select.innerHTML = "";
  for (const v of matches) {
    const option = document.createElement("option");
    option.value = v.id;
    const extra = v.tones.length > 1 ? ` (${v.tones.length} tones)` : " (neutral only)";
    option.textContent = v.name + extra;
    select.appendChild(option);
  }
  $("speak-button").disabled = matches.length === 0;
  $("voice-hint").textContent = matches.length === 0
    ? "No voice matches this choice. Try another accent or voice."
    : "";
  fillTones();
}

function fillTones() {
  const voice = allVoices.find((v) => v.id === $("voice").value);
  const select = $("tone");
  const previous = select.value;
  select.innerHTML = "";
  if (!voice) return;
  const tones = [...voice.tones].sort((a, b) => {
    const ia = FAVOURITE_TONES.indexOf(a), ib = FAVOURITE_TONES.indexOf(b);
    return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib) || a.localeCompare(b);
  });
  for (const tone of tones) {
    const option = document.createElement("option");
    option.value = tone;
    option.textContent = prettyTone(tone);
    select.appendChild(option);
  }
  if (tones.includes(previous)) select.value = previous;
}

async function loadVoices() {
  try {
    const response = await fetch("/api/voices");
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Could not load voices.");
    allVoices = data;
    fillSpeakers();
  } catch (error) {
    showMessage(error.message, "error");
    $("speak-button").disabled = true;
  }
}

async function speak(event) {
  event.preventDefault();
  const button = $("speak-button");
  button.disabled = true;
  button.textContent = "⏳ Making audio...";
  showMessage("");
  try {
    const response = await fetch("/api/speak", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text: $("text").value,
        voice_id: $("voice").value,
        tone: $("tone").value,
        speed: parseFloat($("speed").value),
        tags: $("tags").value,
      }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Something went wrong.");
    $("player").src = data.audio_url;
    $("download").href = data.download_url;
    $("result").hidden = false;
    $("player").play().catch(() => {});
    showMessage("Saved! You can find it again under “My speeches”.", "success");
  } catch (error) {
    showMessage(error.message, "error");
  } finally {
    button.disabled = false;
    button.textContent = "▶ Make audio";
  }
}

$("gender").addEventListener("change", fillSpeakers);
$("accent").addEventListener("change", fillSpeakers);
$("voice").addEventListener("change", fillTones);
$("speed").addEventListener("input", () => {
  $("speed-value").textContent = parseFloat($("speed").value).toFixed(2) + "×";
});
$("text").addEventListener("input", () => {
  $("char-count").textContent = $("text").value.length;
});
$("speak-form").addEventListener("submit", speak);

loadVoices();
