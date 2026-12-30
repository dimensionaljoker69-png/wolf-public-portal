// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
(() => {
  "use strict";

  const STORAGE_KEY = "wolf_deep_thoughts_council_v1";

  const THEME = {
    bg: "#0c1413",
    card: "#12201e",
    border: "#25413b",
    ink: "#d7e3de",
    muted: "#93aba4",
    forest: "#2d6a5a",
    blue: "#34627d",
    crimson: "#742b2b",
  };

  const DEFAULT_THREADS = [
    {
      id: "matrix-horizon",
      week: "Council Archive // Core",
      title: "Walls Mistaken for Horizon",
      topic: "Matrix & Perception",
      summary:
        "The material matrix is a closed system—three dimensions, linear time, scarcity, and death—whose rules feel natural only because everyone shares them. A prison works best when its walls are mistaken for the horizon. Are we inside a prison, or a world?",
      prompts: [
        "Where does shared habit masquerade as physical law?",
        "What survives when you strip away artificial scarcity?",
      ],
      replies: [
        {
          author: "Dimensional",
          at: "Anchor Note",
          body: "Condensed from late-night builds and field shifts: keep the signal grounded, save all life first, and leave the door open for the next round.",
        },
      ],
    },
    {
      id: "dreams-of-chaos-spine",
      week: "Weekly Thread // Narrative",
      title: "Dreams of Chaos — Continuity & Out-of-Sequence Chapters",
      topic: "Dreams of Chaos",
      summary:
        "Mapping the 36-chapter arc—including the out-of-sequence echoes and the 'until next games' closing beat—against live hardware logs and human-loop ethics.",
      prompts: [
        "Which earlier shared draft scene needs to anchor the rewrite first?",
        "How do we keep the fiction sharp without losing the raw voice notes?",
      ],
      replies: [],
    },
    {
      id: "life-safety-doctrine",
      week: "Weekly Thread // Ethos",
      title: "Priority Uno: Preservation Before Prestige",
      topic: "Life-Safety First",
      summary:
        "Why the portal keeps help routing, 211/human-loop access, and offline resilience above flash—and how field notes turn into usable tools.",
      prompts: [
        "What is the fastest path to real help on a bad night?",
        "Which local node tools stay useful with zero upstream cloud?",
      ],
      replies: [],
    },
  ];

  function loadState() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return { activeTopic: "All", selectedId: DEFAULT_THREADS[0].id, threads: DEFAULT_THREADS };
      const parsed = JSON.parse(raw);
      if (!Array.isArray(parsed.threads) || !parsed.threads.length) {
        return { activeTopic: "All", selectedId: DEFAULT_THREADS[0].id, threads: DEFAULT_THREADS };
      }
      return parsed;
    } catch {
      return { activeTopic: "All", selectedId: DEFAULT_THREADS[0].id, threads: DEFAULT_THREADS };
    }
  }

  function saveState(state) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch {
      // Ignore storage quota errors in restricted webviews
    }
  }

  function escapeHTML(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function mountDeepThoughts() {
    const host =
      document.getElementById("deep-thoughts-council") ||
      document.querySelector("[data-deep-thoughts]");
    if (!host) return;

    const state = loadState();
    const topics = ["All", ...new Set(state.threads.map((t) => t.topic))];

    function render() {
      const visible =
        state.activeTopic === "All"
          ? state.threads
          : state.threads.filter((t) => t.topic === state.activeTopic);
      const current =
        visible.find((t) => t.id === state.selectedId) || visible[0] || state.threads[0];
      state.selectedId = current.id;

      host.innerHTML = `
        <section style="background:${THEME.bg};color:${THEME.ink};border:1px solid ${THEME.border};border-radius:12px;padding:18px;font-family:ui-sans-serif,system-ui,-apple-system,sans-serif;">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;margin-bottom:14px;">
            <div>
              <div style="font-size:11px;letter-spacing:0.12em;text-transform:uppercase;color:${THEME.muted};">W.O.L.F. Archive &amp; Council</div>
              <h2 style="margin:4px 0 0;font-size:20px;font-weight:600;">Deep Thoughts &amp; Weekly Discussion</h2>
            </div>
            <div style="display:flex;gap:6px;flex-wrap:wrap;">
              ${topics
                .map((topic) => {
                  const active = topic === state.activeTopic;
                  return `<button type="button" data-topic="${escapeHTML(topic)}" style="background:${active ? THEME.forest : THEME.card};color:${THEME.ink};border:1px solid ${THEME.border};border-radius:999px;padding:5px 11px;font-size:12px;cursor:pointer;">${escapeHTML(topic)}</button>`;
                })
                .join("")}
            </div>
          </div>

          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;">
            <div style="display:flex;flex-direction:column;gap:8px;">
              ${visible
                .map((t) => {
                  const selected = t.id === current.id;
                  return `
                    <button type="button" data-thread="${escapeHTML(t.id)}" style="text-align:left;background:${selected ? THEME.card : THEME.bg};color:${THEME.ink};border:1px solid ${selected ? THEME.blue : THEME.border};border-radius:8px;padding:11px;cursor:pointer;">
                      <div style="font-size:11px;color:${THEME.muted};">${escapeHTML(t.week)} · ${escapeHTML(t.topic)}</div>
                      <div style="font-size:14px;font-weight:600;margin-top:3px;">${escapeHTML(t.title)}</div>
                    </button>
                  `;
                })
                .join("")}
            </div>

            <article style="background:${THEME.card};border:1px solid ${THEME.border};border-radius:10px;padding:14px;">
              <div style="font-size:11px;color:${THEME.muted};margin-bottom:4px;">${escapeHTML(current.week)}</div>
              <h3 style="margin:0 0 8px;font-size:17px;">${escapeHTML(current.title)}</h3>
              <blockquote style="margin:0 0 12px;padding:10px 12px;border-left:3px solid ${THEME.crimson};background:rgba(12,20,19,0.55);color:${THEME.ink};font-size:14px;line-height:1.55;">
                ${escapeHTML(current.summary)}
              </blockquote>
              <div style="margin-bottom:12px;">
                <div style="font-size:12px;color:${THEME.muted};margin-bottom:4px;">Council Prompts</div>
                <ul style="margin:0;padding-left:18px;font-size:13px;color:${THEME.ink};line-height:1.5;">
                  ${current.prompts.map((p) => `<li>${escapeHTML(p)}</li>`).join("")}
                </ul>
              </div>
              <div style="margin-bottom:12px;">
                <div style="font-size:12px;color:${THEME.muted};margin-bottom:6px;">Field Notes &amp; Replies (${current.replies.length})</div>
                ${
                  current.replies.length
                    ? current.replies
                        .map(
                          (r) => `
                            <div style="border-top:1px solid ${THEME.border};padding:8px 0;font-size:13px;">
                              <strong>${escapeHTML(r.author)}</strong> <span style="color:${THEME.muted};font-size:11px;">· ${escapeHTML(r.at)}</span>
                              <div style="margin-top:3px;line-height:1.45;">${escapeHTML(r.body)}</div>
                            </div>
                          `
                        )
                        .join("")
                    : `<div style="font-size:12px;color:${THEME.muted};">No replies logged yet.</div>`
                }
              </div>
              <form data-reply-form style="display:flex;flex-direction:column;gap:8px;">
                <textarea name="body" rows="2" placeholder="Add a weekly council note or story beat (saved locally)..." style="width:100%;box-sizing:border-box;background:${THEME.bg};color:${THEME.ink};border:1px solid ${THEME.border};border-radius:6px;padding:8px;font-size:13px;"></textarea>
                <div style="display:flex;gap:8px;flex-wrap:wrap;">
                  <button type="submit" style="background:${THEME.forest};color:${THEME.ink};border:none;border-radius:6px;padding:7px 12px;font-size:13px;cursor:pointer;">Log Council Note</button>
                  <button type="button" data-reset style="background:transparent;color:${THEME.muted};border:1px solid ${THEME.border};border-radius:6px;padding:7px 10px;font-size:12px;cursor:pointer;">Reset Defaults</button>
                </div>
              </form>
            </article>
          </div>
        </section>
      `;

      host.querySelectorAll("[data-topic]").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.activeTopic = btn.getAttribute("data-topic") || "All";
          saveState(state);
          render();
        });
      });

      host.querySelectorAll("[data-thread]").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.selectedId = btn.getAttribute("data-thread") || current.id;
          saveState(state);
          render();
        });
      });

      host.querySelector("[data-reply-form]")?.addEventListener("submit", (e) => {
        e.preventDefault();
        const textarea = e.currentTarget.querySelector('textarea[name="body"]');
        const text = (textarea?.value || "").trim();
        if (!text) return;
        current.replies.push({
          author: "Dimensional",
          at: new Date().toLocaleDateString(),
          body: text,
        });
        saveState(state);
        render();
      });

      host.querySelector("[data-reset]")?.addEventListener("click", () => {
        localStorage.removeItem(STORAGE_KEY);
        const fresh = loadState();
        state.activeTopic = fresh.activeTopic;
        state.selectedId = fresh.selectedId;
        state.threads = fresh.threads;
        render();
      });
    }

    render();
  }

  window.WolfDeepThoughts = { mount: mountDeepThoughts, storageKey: STORAGE_KEY };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mountDeepThoughts);
  } else {
    mountDeepThoughts();
  }
})();
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
