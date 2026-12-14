// Cute cat drawings, made with code (no image files needed).
//
//   Cats.makeCat({ breed: "persian", mood: "cheerful", accessory: "crown" })
//
// Any element with data-cat="mood" is filled with a cat when the page loads.
// Optional: data-breed="sphynx", data-accessory="bow", data-cat-name="Emma"
// (picks a breed from the name), data-mascot (uses the mascot chosen in Settings).

(function () {
  const INK = "#4a3530";
  const PINK = "#ffa3b5";
  const BLUSH = "#ff8fa8";

  // ---------- The breeds ----------
  // ears:   pointy | big | tufted | round | folded | small
  // head:   [width, height] (wider = chubbier)
  // fluff:  ruff (fluffy cheeks) | mane (lion)
  const BREEDS = {
    ginger:    { name: "Ginger Tabby",      royal: false, fur: "#f8ad62", dark: "#e07f2e", ears: "pointy", head: [46, 39], pattern: "tabby", eye: "#7cb342" },
    persian:   { name: "Persian",           royal: true,  fur: "#fff7ee", dark: "#f0dccb", ears: "small",  head: [50, 40], fluff: "ruff", pattern: "none", eye: "#f5a623", nose: "#ff9fb2", accessory: "crown" },
    siamese:   { name: "Siamese",           royal: true,  fur: "#f6e9d4", dark: "#6b4a3a", ears: "big",    head: [43, 39], pattern: "mask", eye: "#4fc3f7", accessory: "tiara" },
    mainecoon: { name: "Maine Coon",        royal: true,  fur: "#a9785a", dark: "#6e4a35", ears: "tufted", head: [48, 40], fluff: "ruff", pattern: "tabby", eye: "#c0ca33", muzzle: "#f3e3d3", accessory: "cape" },
    sphynx:    { name: "Sphynx",            royal: false, fur: "#f4c7b8", dark: "#d99583", ears: "big",    head: [41, 39], pattern: "wrinkles", eye: "#26c6da", nose: "#e88a9a", accessory: "sweater" },
    tiger:     { name: "Baby Tiger",        royal: false, fur: "#ff9b3d", dark: "#2f2420", ears: "round",  head: [48, 40], pattern: "tiger", eye: "#ffb300", muzzle: "#fff6ea", nose: "#d9707e" },
    bengal:    { name: "Bengal",            royal: false, fur: "#f2b766", dark: "#6a4126", ears: "pointy", head: [45, 39], pattern: "spots", eye: "#8bc34a", muzzle: "#fbe6c4" },
    scottish:  { name: "Scottish Fold",     royal: false, fur: "#b8c0cc", dark: "#8e98a6", ears: "folded", head: [48, 40], pattern: "tabby", eye: "#ffb74d", accessory: "scarf" },
    russian:   { name: "Russian Blue",      royal: true,  fur: "#8fa0b8", dark: "#6f7f96", ears: "pointy", head: [44, 39], pattern: "none", eye: "#66bb6a", nose: "#9b8aa0", accessory: "bowtie" },
    tuxedo:    { name: "Tuxedo",            royal: false, fur: "#3d3747", dark: "#2a2532", ears: "pointy", head: [46, 39], pattern: "tuxedo", eye: "#aed581", accessory: "bowtie" },
    calico:    { name: "Calico",            royal: false, fur: "#fffaf3", dark: "#f6a45a", ears: "pointy", head: [46, 39], pattern: "calico", eye: "#8d6e63", accessory: "flower" },
    british:   { name: "British Shorthair", royal: true,  fur: "#9aa5b5", dark: "#7c8798", ears: "small",  head: [51, 41], pattern: "none", eye: "#ff9800", muzzle: "#aab4c3", accessory: "monocle" },
    ragdoll:   { name: "Ragdoll",           royal: true,  fur: "#fbf5ec", dark: "#8b6d5c", ears: "pointy", head: [47, 40], fluff: "ruff", pattern: "ragdoll", eye: "#42a5f5", accessory: "bow" },
    black:     { name: "Black Cat",         royal: false, fur: "#2f2b38", dark: "#1f1c26", ears: "pointy", head: [45, 39], pattern: "none", eye: "#ffd54f", nose: "#a58b96", accessory: "witch" },
    lion:      { name: "Little Lion",       royal: true,  fur: "#f5c46b", dark: "#c98a3a", ears: "round",  head: [44, 38], fluff: "mane", pattern: "none", eye: "#a1887f", muzzle: "#fdebc4", nose: "#b5735c", accessory: "crown" },
    mau:       { name: "Egyptian Mau",      royal: true,  fur: "#d8d0bf", dark: "#5c544a", ears: "big",    head: [43, 39], pattern: "spots", eye: "#9ccc65", accessory: "collar" },
  };
  const BREED_IDS = Object.keys(BREEDS);

  let counter = 0;
  function hash(text) {
    let h = 7;
    for (const ch of String(text)) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
    return h;
  }

  // ---------- Ears ----------
  function ears(b) {
    const s = `stroke="${INK}" stroke-width="3.2" stroke-linejoin="round"`;
    const inner = (d) => `<path d="${d}" fill="${PINK}" opacity=".9"/>`;
    const earColour = b.pattern === "mask" || b.pattern === "ragdoll" ? b.dark : b.fur;
    switch (b.ears) {
      case "big":
        return `<path d="M18 60 L16 8 L58 34 Z" fill="${earColour}" ${s}/><path d="M102 60 L104 8 L62 34 Z" fill="${earColour}" ${s}/>` +
          inner("M26 48 L25 20 L48 35 Z") + inner("M94 48 L95 20 L72 35 Z");
      case "tufted":
        return `<path d="M20 56 L28 6 L56 32 Z" fill="${b.fur}" ${s}/><path d="M100 56 L92 6 L64 32 Z" fill="${b.fur}" ${s}/>` +
          inner("M30 42 L32 20 L45 32 Z") + inner("M90 42 L88 20 L75 32 Z") +
          `<path d="M28 8 q-1 -5 -4 -6 q3 0 4 2 q1 -3 3 -3 q-2 2 -3 7 z M92 8 q1 -5 4 -6 q-3 0 -4 2 q-1 -3 -3 -3 q2 2 3 7 z" fill="${b.dark}" stroke="${INK}" stroke-width="1.6" stroke-linejoin="round"/>`;
      case "round": {
        const innerColour = b.pattern === "tiger" ? "#2f2420" : PINK;
        return `<circle cx="26" cy="36" r="15" fill="${b.fur}" ${s}/><circle cx="94" cy="36" r="15" fill="${b.fur}" ${s}/>` +
          `<circle cx="27" cy="38" r="8" fill="${innerColour}" opacity=".85"/><circle cx="93" cy="38" r="8" fill="${innerColour}" opacity=".85"/>`;
      }
      case "folded":
        return `<path d="M24 44 Q26 26 44 28 Q40 40 30 46 Z" fill="${b.fur}" ${s}/><path d="M96 44 Q94 26 76 28 Q80 40 90 46 Z" fill="${b.fur}" ${s}/>`;
      case "small":
        return `<path d="M24 50 L32 22 L52 36 Z" fill="${b.fur}" ${s}/><path d="M96 50 L88 22 L68 36 Z" fill="${b.fur}" ${s}/>` +
          inner("M31 44 L34 30 L45 37 Z") + inner("M89 44 L86 30 L75 37 Z");
      default:
        return `<path d="M20 56 L28 12 L56 32 Z" fill="${earColour}" ${s}/><path d="M100 56 L92 12 L64 32 Z" fill="${earColour}" ${s}/>` +
          inner("M30 42 L32 24 L45 33 Z") + inner("M90 42 L88 24 L75 33 Z");
    }
  }

  // ---------- Fluff behind the head ----------
  function fluff(b) {
    if (b.fluff === "mane") {
      const puffs = [];
      for (let i = 0; i < 14; i++) {
        const a = (i / 14) * Math.PI * 2;
        puffs.push(`<circle cx="${(60 + Math.cos(a) * 45).toFixed(1)}" cy="${(68 + Math.sin(a) * 41).toFixed(1)}" r="15"/>`);
      }
      return `<g fill="#d9893a" stroke="${INK}" stroke-width="3">${puffs.join("")}</g>` +
        `<ellipse cx="60" cy="68" rx="51" ry="47" fill="#d9893a"/>`;
    }
    if (b.fluff === "ruff") {
      const puffs = [];
      for (let i = 0; i < 9; i++) {
        const a = Math.PI * (0.05 + (i / 8) * 0.9);
        puffs.push(`<circle cx="${(60 + Math.cos(a) * 44).toFixed(1)}" cy="${(74 + Math.sin(a) * 34).toFixed(1)}" r="12"/>`);
      }
      return `<g fill="${b.fur}" stroke="${INK}" stroke-width="3">${puffs.join("")}</g>`;
    }
    return "";
  }

  // ---------- Face patterns (drawn inside the head) ----------
  function pattern(b) {
    const d = b.dark;
    const stroke = (path, w = 3.5) => `<path d="${path}" stroke="${d}" stroke-width="${w}" stroke-linecap="round" fill="none"/>`;
    switch (b.pattern) {
      case "tabby":
        return stroke("M53 34 l2 10 M60 33 v11 M67 34 l-2 10") + stroke("M16 66 h10 M16 74 h8 M104 66 h-10 M104 74 h-8", 3);
      case "tiger":
        return `<g fill="${d}">
          <path d="M60 31 l-4 13 h8 z"/><path d="M48 33 l2 10 l4 -1 z"/><path d="M72 33 l-2 10 l-4 -1 z"/>
          <path d="M14 58 q12 2 18 8 q-12 0 -18 -3 z"/><path d="M14 72 q11 0 16 5 q-11 1 -16 -1 z"/>
          <path d="M106 58 q-12 2 -18 8 q12 0 18 -3 z"/><path d="M106 72 q-11 0 -16 5 q11 1 16 -1 z"/></g>`;
      case "spots":
        return `<g fill="${d}" opacity=".85">
          <circle cx="45" cy="40" r="3.2"/><circle cx="60" cy="36" r="3.5"/><circle cx="75" cy="40" r="3.2"/>
          <circle cx="24" cy="62" r="3.6"/><circle cx="20" cy="76" r="3"/><circle cx="96" cy="62" r="3.6"/><circle cx="100" cy="76" r="3"/>
          <circle cx="52" cy="47" r="2.4"/><circle cx="68" cy="47" r="2.4"/></g>
          <g fill="none" stroke="${d}" stroke-width="1.6" opacity=".7"><circle cx="31" cy="50" r="4"/><circle cx="89" cy="50" r="4"/></g>`;
      case "mask":
        return `<ellipse cx="60" cy="84" rx="20" ry="17" fill="${d}" opacity=".9"/>`;
      case "ragdoll":
        return `<path d="M60 50 C36 50 26 64 22 80 L40 80 Q48 64 60 64 Q72 64 80 80 L98 80 C94 64 84 50 60 50 Z" fill="${d}" opacity=".55"/>`;
      case "tuxedo":
        return `<path d="M60 52 C50 60 38 72 40 92 Q60 108 80 92 C82 72 70 60 60 52 Z" fill="#fffaf3"/>`;
      case "calico":
        return `<path d="M64 30 Q96 26 106 56 Q90 54 76 46 Q68 40 64 30 Z" fill="#3d3747"/>` +
               `<path d="M14 60 Q22 40 46 38 Q36 50 32 66 Z" fill="${d}"/>`;
      case "wrinkles":
        return stroke("M48 40 q12 -6 24 0 M46 46 q14 -6 28 0 M52 34 q8 -4 16 0", 2.2);
      default:
        return "";
    }
  }

  // ---------- Big cute eyes that change with the mood ----------
  function eyes(b, mood) {
    const open = (x, r = 7.5) => `<g transform="translate(${x} 64)">
        <ellipse rx="${r}" ry="${r + 1.5}" fill="${INK}"/>
        <ellipse rx="${r - 1.6}" ry="${r - 0.2}" fill="${b.eye}"/>
        <ellipse rx="${(r * 0.42).toFixed(2)}" ry="${(r * 0.75).toFixed(2)}" fill="#2a1d1a"/>
        <circle cx="-2.6" cy="-3.2" r="2.6" fill="#fff"/><circle cx="2.4" cy="2.6" r="1.2" fill="#fff"/></g>`;
    const arc = (x, up) =>
      `<path d="M${x - 7} 66 Q${x} ${up ? 57 : 72} ${x + 7} 66" fill="none" stroke="${INK}" stroke-width="3.4" stroke-linecap="round"/>`;
    const L = 43, R = 77;
    switch (mood) {
      case "cheerful": case "friendly": case "story":
        return arc(L, true) + arc(R, true);
      case "calm": case "whisper":
        return arc(L, false) + arc(R, false);
      case "excited":
        return open(L, 8.5) + open(R, 8.5) +
          '<path d="M22 44 l2 5 5 1 -5 1 -2 5 -2 -5 -5 -1 5 -1z" fill="#ffd54a" stroke="#e0a800" stroke-width=".8"/>' +
          '<path d="M98 40 l2 5 5 1 -5 1 -2 5 -2 -5 -5 -1 5 -1z" fill="#ffd54a" stroke="#e0a800" stroke-width=".8"/>';
      case "surprised":
        return `<circle cx="${L}" cy="63" r="8.5" fill="#fff" stroke="${INK}" stroke-width="3"/><circle cx="${L}" cy="63" r="3.2" fill="${INK}"/>` +
               `<circle cx="${R}" cy="63" r="8.5" fill="#fff" stroke="${INK}" stroke-width="3"/><circle cx="${R}" cy="63" r="3.2" fill="${INK}"/>`;
      case "sad":
        return open(L) + open(R) +
          `<path d="M34 52 L50 48 M86 52 L70 48" stroke="${INK}" stroke-width="3" stroke-linecap="round"/>` +
          '<path d="M37 75 q-4 7 0 11 q4 -4 0 -11z" fill="#7cc6f2" stroke="#4a9fd1" stroke-width="1"/>';
      case "angry":
        return open(L, 6.5) + open(R, 6.5) +
          `<path d="M33 50 L51 56 M87 50 L69 56" stroke="${INK}" stroke-width="3.6" stroke-linecap="round"/>`;
      case "nervous":
        return open(L, 6) + open(R, 6) +
          '<path d="M98 44 q-4 7 0 10 q4 -3 0 -10z" fill="#7cc6f2" stroke="#4a9fd1" stroke-width="1"/>';
      case "serious":
        return open(L, 6.5) + open(R, 6.5) +
          `<g fill="none" stroke="${INK}" stroke-width="2.6"><circle cx="${L}" cy="64" r="11.5"/><circle cx="${R}" cy="64" r="11.5"/><path d="M54.5 63 h11"/></g>`;
      default:
        return open(L) + open(R);
    }
  }

  function mouth(mood) {
    const line = (d) => `<path d="${d}" fill="none" stroke="${INK}" stroke-width="2.8" stroke-linecap="round"/>`;
    switch (mood) {
      case "sad": case "nervous": return line("M53 88 Q60 83 67 88");
      case "angry": return line("M53 87 L67 87");
      case "surprised": return `<ellipse cx="60" cy="87" rx="4" ry="5" fill="${INK}"/>`;
      case "excited": case "cheerful": case "story":
        return `<path d="M52 82 Q60 96 68 82 Z" fill="${INK}"/><path d="M55.5 87 Q60 93 64.5 87 Z" fill="${PINK}"/>`;
      case "whisper": return `<circle cx="60" cy="85" r="2.4" fill="${INK}"/>`;
      default: return line("M53 81 Q56.5 86 60 81 Q63.5 86 67 81");
    }
  }

  // ---------- Accessories ----------
  function accessory(kind) {
    const s = `stroke="${INK}" stroke-width="2.5" stroke-linejoin="round"`;
    switch (kind) {
      case "crown":
        return `<g transform="translate(60 17)"><path d="M-17 12 L-19 -8 L-9 2 L0 -12 L9 2 L19 -8 L17 12 Z" fill="#ffd54a" ${s}/>
          <rect x="-17" y="8" width="34" height="6" rx="2" fill="#ffc107" ${s}/>
          <circle cx="0" cy="-2" r="3" fill="#e91e63"/><circle cx="-10" cy="5" r="2" fill="#42a5f5"/><circle cx="10" cy="5" r="2" fill="#66bb6a"/></g>`;
      case "tiara":
        return `<g transform="translate(60 33)"><path d="M-20 4 Q0 -10 20 4" fill="none" stroke="#cfd8dc" stroke-width="4"/>
          <path d="M0 -10 l4 7 -4 4 -4 -4z" fill="#b3e5fc" ${s}/><circle cx="-12" cy="-2" r="2.4" fill="#f8bbd0" ${s}/><circle cx="12" cy="-2" r="2.4" fill="#f8bbd0" ${s}/></g>`;
      case "bow":
        return `<g transform="translate(88 30) rotate(15)" ${s}><path d="M0 0 L-13 -8 L-13 8 Z M0 0 L13 -8 L13 8 Z" fill="#ff7aa2"/><circle r="4" fill="#ff7aa2"/></g>`;
      case "bowtie":
        return `<g transform="translate(60 112)" ${s}><path d="M0 0 L-12 -7 L-12 7 Z M0 0 L12 -7 L12 7 Z" fill="#6f8cff"/><circle r="3.5" fill="#6f8cff"/></g>`;
      case "flower":
        return `<g transform="translate(30 32)" stroke="${INK}" stroke-width="2">
          ${[0, 72, 144, 216, 288].map((a) => `<ellipse rx="4.5" ry="7" transform="rotate(${a}) translate(0 -6)" fill="#ffd54a"/>`).join("")}
          <circle r="4" fill="#ff8a65"/></g>`;
      case "scarf":
        return `<path d="M24 102 Q60 116 96 102 L98 110 Q60 125 22 110 Z" fill="#ef5350" ${s}/><path d="M82 110 l3 12 l8 -2 l-3 -12" fill="#ef5350" ${s}/>`;
      case "sweater":
        return `<path d="M24 105 Q60 119 96 105 L98 124 L22 124 Z" fill="#7e57c2" ${s}/><path d="M32 114 h56" stroke="#fff" stroke-width="2.5" stroke-dasharray="4 4"/>`;
      case "cape":
        return `<path d="M22 104 Q60 120 98 104 L102 124 L18 124 Z" fill="#c62828" ${s}/><circle cx="60" cy="113" r="4" fill="#ffd54a" ${s}/>`;
      case "collar":
        return `<path d="M26 104 Q60 118 94 104 L95 111 Q60 126 25 111 Z" fill="#ffc107" ${s}/>
          <circle cx="60" cy="119" r="4.5" fill="#26a69a" ${s}/><circle cx="44" cy="114" r="2" fill="#26a69a"/><circle cx="76" cy="114" r="2" fill="#26a69a"/>`;
      case "monocle":
        return `<circle cx="77" cy="64" r="12" fill="none" stroke="#ffc107" stroke-width="2.6"/><path d="M89 66 q6 14 0 26" fill="none" stroke="#ffc107" stroke-width="1.6"/>`;
      case "witch":
        return `<g transform="translate(60 15) rotate(-8)"><path d="M-22 14 Q0 20 22 14 L4 -16 Q0 -20 -2 -12 Z" fill="#5e35b1" ${s}/>
          <ellipse cx="0" cy="15" rx="27" ry="5" fill="#5e35b1" ${s}/><rect x="-10" y="7" width="20" height="5" fill="#ffd54a"/></g>`;
      case "headphones":
        return `<g stroke="${INK}" stroke-width="3" stroke-linejoin="round">
          <path d="M12 70 Q12 16 60 16 Q108 16 108 70" fill="none" stroke-width="6"/>
          <rect x="4" y="58" width="16" height="28" rx="7" fill="#ff7a59"/>
          <rect x="100" y="58" width="16" height="28" rx="7" fill="#ff7a59"/></g>`;
      default:
        return "";
    }
  }

  // ---------- The whole cat ----------
  function makeCat({ breed = "ginger", mood = "neutral", accessory: acc } = {}) {
    const b = BREEDS[breed] || BREEDS.ginger;
    const [rx, ry] = b.head;
    const clip = `catclip${++counter}`;
    const wear = acc === undefined || acc === null ? b.accessory : acc;
    const muzzle = b.muzzle
      ? `<ellipse cx="49" cy="84" rx="12" ry="9" fill="${b.muzzle}"/><ellipse cx="71" cy="84" rx="12" ry="9" fill="${b.muzzle}"/>`
      : "";
    const darkFace = breed === "black" || breed === "tuxedo";
    return `<svg viewBox="0 0 120 126" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="${b.name} cat">
      ${fluff(b)}
      ${ears(b)}
      <ellipse cx="60" cy="70" rx="${rx}" ry="${ry}" fill="${b.fur}" stroke="${INK}" stroke-width="3.2"/>
      <clipPath id="${clip}"><ellipse cx="60" cy="70" rx="${rx - 1.6}" ry="${ry - 1.6}"/></clipPath>
      <g clip-path="url(#${clip})">${pattern(b)}${muzzle}</g>
      ${eyes(b, mood)}
      <ellipse cx="31" cy="80" rx="7.5" ry="4.8" fill="${BLUSH}" opacity=".5"/>
      <ellipse cx="89" cy="80" rx="7.5" ry="4.8" fill="${BLUSH}" opacity=".5"/>
      <path d="M55.5 75 h9 l-4.5 5 z" fill="${b.nose || PINK}" stroke="${INK}" stroke-width="2" stroke-linejoin="round"/>
      ${mouth(mood)}
      <g stroke="${darkFace ? "#d8d0e0" : INK}" stroke-width="1.8" stroke-linecap="round" opacity=".75">
        <path d="M12 74 L28 77 M12 84 L28 82 M108 74 L92 77 M108 84 L92 82"/>
      </g>
      ${accessory(wear)}
    </svg>`;
  }

  // ---------- Mascot chosen in Settings ----------
  function mascot() {
    try { return localStorage.getItem("lv-mascot") || "ginger"; } catch { return "ginger"; }
  }
  function setMascot(breed) {
    try { localStorage.setItem("lv-mascot", breed); } catch { /* private window */ }
    fillCats();
  }

  function breedForName(name) {
    return BREED_IDS[hash(name) % BREED_IDS.length];
  }

  function fillCats(root = document) {
    root.querySelectorAll("[data-cat]").forEach((el) => {
      const breed = el.hasAttribute("data-mascot") ? mascot()
        : el.dataset.breed || (el.dataset.catName ? breedForName(el.dataset.catName) : "ginger");
      el.innerHTML = makeCat({ breed, mood: el.dataset.cat || "neutral", accessory: el.dataset.accessory });
      if (BREEDS[breed]) el.title = BREEDS[breed].name;
    });
  }

  window.Cats = { makeCat, fillCats, BREEDS, BREED_IDS, mascot, setMascot, breedForName };
  document.addEventListener("DOMContentLoaded", () => fillCats());
})();
