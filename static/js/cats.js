// Little cat drawings, made with code (no image files needed).
// makeCat({ fur, mood, accessory }) returns an <svg> as text.
// Any element with data-cat="mood" (and optional data-fur / data-accessory)
// is filled with a cat when the page loads.

(function () {
  const INK = "#3b2f2f";
  const PINK = "#ff9eb1";

  const FURS = {
    ginger: { base: "#f7a95c", dark: "#d9833a" },
    grey:   { base: "#aab4c3", dark: "#7d8899" },
    cream:  { base: "#f5dfb8", dark: "#dcbb85" },
    black:  { base: "#4a4458", dark: "#2f2a3a" },
    white:  { base: "#fbf8f3", dark: "#e4ddd2" },
    brown:  { base: "#c4936a", dark: "#996a45" },
    lilac:  { base: "#cdbcf0", dark: "#a593d6" },
    calico: { base: "#fbf8f3", dark: "#f7a95c", patch: "#4a4458" },
  };
  const FUR_NAMES = Object.keys(FURS);
  const ACCESSORIES = ["none", "bow", "bowtie", "flower", "none", "scarf"];

  function hash(text) {
    let h = 0;
    for (const ch of String(text)) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
    return h;
  }

  // Pick a fur and accessory that always stay the same for one name.
  function catFor(name) {
    const h = hash(name);
    return { fur: FUR_NAMES[h % FUR_NAMES.length], accessory: ACCESSORIES[(h >> 4) % ACCESSORIES.length] };
  }

  function eyes(mood, fur) {
    const shine = '<circle cx="-1.6" cy="-2.2" r="1.8" fill="#fff"/>';
    const open = (x, r = 5.5) =>
      `<g transform="translate(${x} 64)"><ellipse rx="${r}" ry="${r + 1}" fill="${INK}"/>${shine}</g>`;
    const arc = (x, up) =>
      `<path d="M${x - 6} 65 Q${x} ${up ? 57 : 71} ${x + 6} 65" fill="none" stroke="${INK}" stroke-width="3.2" stroke-linecap="round"/>`;
    switch (mood) {
      case "cheerful": case "friendly": case "story":
        return arc(44, true) + arc(76, true);
      case "calm": case "whisper":
        return arc(44, false) + arc(76, false);
      case "excited":
        return open(44, 7) + open(76, 7) +
          '<path d="M30 46 l2 4 4 1 -4 1 -2 4 -2 -4 -4 -1 4 -1z" fill="#ffd54a"/>' +
          '<path d="M92 44 l2 4 4 1 -4 1 -2 4 -2 -4 -4 -1 4 -1z" fill="#ffd54a"/>';
      case "surprised":
        return `<circle cx="44" cy="63" r="7" fill="#fff" stroke="${INK}" stroke-width="3"/><circle cx="44" cy="63" r="3" fill="${INK}"/>` +
               `<circle cx="76" cy="63" r="7" fill="#fff" stroke="${INK}" stroke-width="3"/><circle cx="76" cy="63" r="3" fill="${INK}"/>`;
      case "sad":
        return open(44) + open(76) +
          `<path d="M36 54 L50 50 M84 54 L70 50" stroke="${INK}" stroke-width="3" stroke-linecap="round"/>` +
          '<path d="M38 72 q-3 6 0 9 q3 -3 0 -9z" fill="#7cc6f2"/>';
      case "angry":
        return open(44, 5) + open(76, 5) +
          `<path d="M35 52 L51 57 M85 52 L69 57" stroke="${INK}" stroke-width="3.4" stroke-linecap="round"/>`;
      case "nervous":
        return open(44, 4.5) + open(76, 4.5) +
          '<path d="M96 48 q-4 6 0 9 q4 -3 0 -9z" fill="#7cc6f2"/>';
      case "serious":
        return open(44, 4.5) + open(76, 4.5) +
          `<g fill="none" stroke="${INK}" stroke-width="2.6"><circle cx="44" cy="64" r="10"/><circle cx="76" cy="64" r="10"/><path d="M54 63 h12"/></g>`;
      default:
        return open(44) + open(76);
    }
  }

  function mouth(mood) {
    switch (mood) {
      case "sad": case "nervous":
        return `<path d="M52 87 Q60 81 68 87" fill="none" stroke="${INK}" stroke-width="3" stroke-linecap="round"/>`;
      case "angry":
        return `<path d="M52 86 L68 86" stroke="${INK}" stroke-width="3" stroke-linecap="round"/>`;
      case "surprised":
        return `<ellipse cx="60" cy="86" rx="4" ry="5" fill="${INK}"/>`;
      case "excited": case "cheerful": case "story":
        return `<path d="M51 81 Q60 95 69 81 Z" fill="${INK}"/><path d="M55 86 Q60 92 65 86 Z" fill="${PINK}"/>`;
      case "whisper":
        return `<circle cx="60" cy="84" r="2.5" fill="${INK}"/>`;
      default:
        return `<path d="M52 80 Q56 86 60 80 Q64 86 68 80" fill="none" stroke="${INK}" stroke-width="3" stroke-linecap="round"/>`;
    }
  }

  function accessory(kind) {
    switch (kind) {
      case "bow":
        return `<g transform="translate(86 28) rotate(15)" stroke="${INK}" stroke-width="2.5" stroke-linejoin="round">
          <path d="M0 0 L-13 -8 L-13 8 Z M0 0 L13 -8 L13 8 Z" fill="#ff7aa2"/><circle r="4" fill="#ff7aa2"/></g>`;
      case "bowtie":
        return `<g transform="translate(60 106)" stroke="${INK}" stroke-width="2.5" stroke-linejoin="round">
          <path d="M0 0 L-12 -7 L-12 7 Z M0 0 L12 -7 L12 7 Z" fill="#6f8cff"/><circle r="3.5" fill="#6f8cff"/></g>`;
      case "flower":
        return `<g transform="translate(30 30)" stroke="${INK}" stroke-width="2">
          ${[0, 72, 144, 216, 288].map((a) => `<ellipse rx="4.5" ry="7" transform="rotate(${a}) translate(0 -6)" fill="#ffd54a"/>`).join("")}
          <circle r="4" fill="#ff8a65"/></g>`;
      case "scarf":
        return `<path d="M26 98 Q60 112 94 98 L96 106 Q60 121 24 106 Z" fill="#2bb673" stroke="${INK}" stroke-width="2.5" stroke-linejoin="round"/>`;
      case "headphones":
        return `<g stroke="${INK}" stroke-width="3" stroke-linejoin="round">
          <path d="M14 70 Q14 18 60 18 Q106 18 106 70" fill="none" stroke-width="6"/>
          <rect x="6" y="58" width="16" height="28" rx="7" fill="#ff7a59"/>
          <rect x="98" y="58" width="16" height="28" rx="7" fill="#ff7a59"/></g>`;
      default:
        return "";
    }
  }

  let counter = 0;

  function makeCat({ fur = "ginger", mood = "neutral", accessory: acc = "none" } = {}) {
    const f = FURS[fur] || FURS.ginger;
    const clip = `catclip${++counter}`;
    const patch = f.patch
      ? `<path d="M68 34 Q92 30 100 52 Q88 50 76 46 Z" fill="${f.patch}"/><path d="M22 58 Q30 44 44 44 Q34 52 30 64 Z" fill="${f.dark}"/>`
      : `<path d="M54 32 l2 10 M60 31 v11 M66 32 l-2 10" stroke="${f.dark}" stroke-width="3.5" stroke-linecap="round"/>`;
    return `<svg viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="cat">
      <g stroke="${INK}" stroke-width="3.2" stroke-linejoin="round">
        <path d="M20 54 L28 12 L56 32 Z" fill="${f.base}"/>
        <path d="M100 54 L92 12 L64 32 Z" fill="${f.base}"/>
        <path d="M30 40 L32 22 L45 32 Z" fill="${PINK}" stroke-width="0"/>
        <path d="M90 40 L88 22 L75 32 Z" fill="${PINK}" stroke-width="0"/>
        <ellipse cx="60" cy="70" rx="46" ry="39" fill="${f.base}"/>
      </g>
      <clipPath id="${clip}"><ellipse cx="60" cy="70" rx="44" ry="37"/></clipPath>
      <g clip-path="url(#${clip})">${patch}</g>
      ${eyes(mood, fur)}
      <ellipse cx="32" cy="79" rx="7" ry="4.5" fill="${PINK}" opacity=".55"/>
      <ellipse cx="88" cy="79" rx="7" ry="4.5" fill="${PINK}" opacity=".55"/>
      <path d="M56 74 h8 l-4 4.5 z" fill="${PINK}" stroke="${INK}" stroke-width="2" stroke-linejoin="round"/>
      ${mouth(mood)}
      <g stroke="${INK}" stroke-width="2" stroke-linecap="round" opacity=".7">
        <path d="M14 72 L30 75 M14 82 L30 80 M106 72 L90 75 M106 82 L90 80"/>
      </g>
      ${accessory(acc)}
    </svg>`;
  }

  function fillCats(root = document) {
    root.querySelectorAll("[data-cat]").forEach((el) => {
      const named = el.dataset.catName ? catFor(el.dataset.catName) : {};
      el.innerHTML = makeCat({
        mood: el.dataset.cat || "neutral",
        fur: el.dataset.fur || named.fur,
        accessory: el.dataset.accessory || named.accessory,
      });
    });
  }

  window.Cats = { makeCat, catFor, fillCats };
  document.addEventListener("DOMContentLoaded", () => fillCats());
})();
