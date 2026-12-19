// <score-player src="NAME.play/score.json">: sheet music whose notes are colored while they sound.
// See design/score-widget.md. What is inside the tag shows until the score has loaded, and if it cannot load.

const NEAR = 24; // pixels: how far from a note head a click still counts
const EARLY = 0.005; // seconds: after a seek, the audio can be a hair before the note
let playing = null; // only one player sounds at a time

const STYLE = `
  :host { display: block; position: relative; margin: 1.25rem 0; --color: var(--playing, #d1123f); }
  :host([hidden]) { display: none; }
  figure { margin: 0; border: 1px solid #d5d5d5; border-radius: 8px; overflow: hidden; background: #fff; color: #000; }
  .score { overflow: auto; max-height: var(--score-height, none); padding: 8px; cursor: pointer;
           -webkit-tap-highlight-color: transparent; }
  .score.still { cursor: auto; }
  svg { display: block; max-width: 100%; height: auto; }
  .on { color: var(--color); }
  .bar { display: flex; align-items: center; gap: 12px; padding: 6px 12px 6px 8px; background: #f6f6f6;
         border-top: 1px solid #e4e4e4; font: 13px/1 system-ui, sans-serif; color: #444; }
  button { flex: none; width: 36px; height: 36px; padding: 0; border: 0; border-radius: 50%; background: var(--color);
           color: #fff; cursor: pointer; display: grid; place-items: center; }
  button:focus-visible, input:focus-visible { outline: 2px solid #1456c8; outline-offset: 2px; }
  button svg { width: 16px; height: 16px; }
  input { flex: 1; min-width: 0; accent-color: var(--color); margin: 0; }
  time { flex: none; font-variant-numeric: tabular-nums; }
  .error { margin: 0; padding: 8px 12px; font: 13px/1.4 system-ui, sans-serif; color: #8a1c1c; background: #fdf1f1; }
`;
const ICONS = { play: "M4 2l10 6-10 6z", pause: "M3 2h4v12H3zM9 2h4v12H9z" };

const clock = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;

class ScorePlayer extends HTMLElement {
  connectedCallback() {
    if (this.shadowRoot) return;
    this.attachShadow({ mode: "open" }).innerHTML = `<style>${STYLE}</style><slot></slot>`;
    // With many players on a page, each loads when it comes near the screen.
    const seen = new IntersectionObserver(
      (entries) => {
        if (!entries.some((e) => e.isIntersecting)) return;
        seen.disconnect();
        this.load().catch((error) => this.fail(error));
      },
      { rootMargin: "800px" },
    );
    seen.observe(this);
  }

  disconnectedCallback() {
    this.audio?.pause();
  }

  fail(error) {
    console.error("score-player:", error);
    const note = document.createElement("p");
    note.className = "error";
    note.textContent = `This score cannot be played: ${error.message}`;
    this.shadowRoot.append(note);
  }

  async load() {
    const get = async (url) => {
      const response = await fetch(url);
      if (!response.ok) throw new Error(`${url.pathname.split("/").pop()} is missing (${response.status})`);
      return response;
    };
    const base = new URL(this.getAttribute("src"), document.baseURI);
    const data = await (await get(base)).json();
    const text = await (await get(new URL(data.svg, base))).text();
    const svg = document.importNode(new DOMParser().parseFromString(text, "image/svg+xml").documentElement, true);
    if (svg.localName !== "svg") throw new Error(`${data.svg} is not a drawing`);
    const label = this.getAttribute("label") || this.querySelector("img")?.alt || data.title;
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", label);
    // One scale for all scores of a page: at the full line width of 190 mm, a score is about 800 pixels wide.
    svg.style.width = `${parseFloat(svg.getAttribute("width")) * 4.1}px`;

    const figure = document.createElement("figure");
    figure.innerHTML = `<div class="score"></div>`;
    this.score = figure.firstChild;
    this.score.append(svg);
    this.shadowRoot.querySelector("slot").replaceWith(figure);

    if (!data.notes.length) {
      this.score.classList.add("still");
      return;
    }
    this.shapes = new Map();
    for (const shape of svg.querySelectorAll("[data-note]")) {
      const id = shape.dataset.note;
      this.shapes.set(id, [...(this.shapes.get(id) || []), shape]);
    }
    this.notes = data.notes;
    this.byId = new Map(data.notes.map((n) => [n.id, n]));
    this.heads = [...svg.querySelectorAll(".NoteHead")];
    this.on = new Set();
    this.follow = true;
    this.addControls(figure, label, new URL(data.audio, base).href);
    this.score.addEventListener("click", (event) => this.clickScore(event));
    for (const kind of ["wheel", "touchmove"]) {
      this.score.addEventListener(kind, () => (this.follow = false), { passive: true });
    }
  }

  addControls(figure, label, source) {
    const bar = document.createElement("div");
    bar.className = "bar";
    bar.innerHTML = `<button type="button"><svg viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor"/></svg></button>
      <input type="range" min="0" max="1" step="0.01" value="0"><time>0:00</time>`;
    figure.append(bar);
    [this.button, this.slider, this.time] = bar.children;
    this.slider.setAttribute("aria-label", `Position in ${label}`);

    const audio = (this.audio = new Audio());
    audio.preload = "metadata";
    audio.src = source;
    const last = Math.max(...this.notes.map((n) => n.end ?? n.start));
    const length = () => (Number.isFinite(audio.duration) ? audio.duration : last);
    const showState = () => {
      this.button.querySelector("path").setAttribute("d", audio.paused ? ICONS.play : ICONS.pause);
      this.button.setAttribute("aria-label", `${audio.paused ? "Play" : "Pause"} ${label}`);
    };
    this.show = () => {
      this.slider.max = length();
      this.slider.value = audio.currentTime;
      const text = `${clock(audio.currentTime)} / ${clock(length())}`;
      if (this.time.textContent !== text) this.time.textContent = text;
      this.slider.setAttribute("aria-valuetext", text);
      this.color(audio.currentTime + EARLY);
    };
    const tick = () => {
      this.show();
      if (!audio.paused) requestAnimationFrame(tick);
    };
    audio.addEventListener("play", () => {
      if (playing !== audio) playing?.pause();
      playing = audio;
      this.follow = true;
      showState();
      requestAnimationFrame(tick);
    });
    for (const kind of ["pause", "ended"]) audio.addEventListener(kind, showState);
    for (const kind of ["loadedmetadata", "seeked", "ended"]) audio.addEventListener(kind, this.show);
    audio.addEventListener("error", () => this.fail(new Error("its sound could not be loaded")));
    this.button.addEventListener("click", () => {
      if (!audio.paused) audio.pause();
      else audio.play().catch((error) => error.name !== "AbortError" && this.fail(error));
    });
    this.slider.addEventListener("input", () => this.seek(Number(this.slider.value)));
    showState();
    this.show();
  }

  seek(seconds) {
    this.audio.currentTime = seconds;
    this.show();
  }

  clickScore({ clientX: x, clientY: y }) {
    const distance = (head) => {
      const box = head.getBoundingClientRect();
      return Math.hypot(
        Math.max(box.left - x, 0, x - box.right),
        Math.max(box.top - y, 0, y - box.bottom),
      );
    };
    let best = null;
    for (const head of this.heads) {
      const away = distance(head);
      if (away <= NEAR && (!best || away < best.away)) best = { head, away };
    }
    if (!best) return;
    this.follow = true;
    this.seek(this.byId.get(best.head.dataset.note).start);
  }

  color(now) {
    const on = new Set();
    for (const note of this.notes) {
      if (note.start > now) break; // sorted by start
      if (note.end !== null && now < note.end) on.add(note.id);
    }
    const paint = (id, yes) => this.shapes.get(id)?.forEach((shape) => shape.classList.toggle("on", yes));
    for (const id of this.on) if (!on.has(id)) paint(id, false);
    let fresh = null;
    for (const id of on) {
      if (this.on.has(id)) continue;
      paint(id, true);
      fresh ??= this.shapes.get(id)?.find((shape) => shape.classList.contains("NoteHead"));
    }
    this.on = on;
    if (fresh && this.follow) this.scrollTo(fresh);
  }

  // Scrolls inside the player only, when the page has limited its height. The page itself never moves.
  scrollTo(head) {
    if (this.score.scrollHeight <= this.score.clientHeight) return;
    const view = this.score.getBoundingClientRect();
    const box = head.getBoundingClientRect();
    const margin = view.height * 0.2;
    if (box.top < view.top + margin || box.bottom > view.bottom - margin) {
      this.score.scrollBy({ top: box.top - view.top - view.height * 0.35, behavior: "smooth" });
    }
  }
}

customElements.define("score-player", ScorePlayer);
