// Renders the curriculum, skills, milestones and progress tracker from data/*.json.
// Plain JavaScript, no build step, so it runs on GitHub Pages as-is.

const CORE_SKILLS = [
  ["Python", ""], ["APIs / backend services (FastAPI)", ""], ["LLM APIs & prompting", ""],
  ["AI agents / tool use / MCP", ""], ["Evals / testing of AI systems", ""],
  ["Customer-facing communication", "already have"], ["Product sense / ownership", "partly have"],
  ["Prototyping / shipping fast", ""], ["Security / privacy / PII", ""],
  ["Enterprise integrations", ""], ["Distributed-systems basics (queues, retries, limits)", ""],
  ["ML fundamentals (embeddings, metrics)", ""], ["TypeScript/JavaScript (reading level)", ""],
];

const MILESTONES = [
  ["M0", "Days 1–2", "Setup", "Repo, uv, .env, git workflow, first tests"],
  ["M1", "Days 3–6", "LLM client", "One function for Gemini/Groq: JSON output, retries, cost logging"],
  ["M2", "Days 8–10", "RAG core", "Ingest → chunk → embed → retrieve → cited answers"],
  ["M3", "Days 11–13", "API service", "FastAPI, validation, rate limit, cost cap, traces"],
  ["M4", "Days 15–18", "Eval engine", "Golden set, synthetic tests, LLM judge, report, model compare"],
  ["M5", "Days 19–20", "Safety", "Prompt-injection pack, PII redaction"],
  ["M6", "Days 22–23", "Agent + MCP", "Triage agent; MCP server with ask/run_eval tools"],
  ["M7", "Days 24–27", "Ship", "Postgres/pgvector, dashboard, Docker, CI, live deploy"],
];

const STORAGE_KEY = "aicareeros-progress-v1";

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text == null ? "" : String(text);
  return div.innerHTML;
}

function readProgress() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");
  } catch (error) {
    return {};
  }
}

function saveProgress(progress) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(progress));
  } catch (error) {
    /* storage blocked (private mode / preview): the tracker still works for this visit */
  }
}

function dateForDay(startDate, day) {
  const date = new Date(startDate + "T00:00:00");
  date.setDate(date.getDate() + day - 1);
  return date.toLocaleDateString("en-IN", { weekday: "short", day: "numeric", month: "short" });
}

function renderSkills() {
  document.getElementById("skillList").innerHTML = CORE_SKILLS
    .map(([name, note]) => `<li>${escapeHtml(name)}${note ? `<span class="have">${note}</span>` : ""}</li>`)
    .join("");
}

function renderMilestones() {
  document.getElementById("milestones").innerHTML = MILESTONES
    .map(([id, days, name, desc]) => `<div class="ms"><span class="mid">${id}</span> <strong>${name}</strong><div class="mdays">${days}</div><p>${desc}</p></div>`)
    .join("");
}

function resourceItem(r) {
  return `<li><span class="rid">${r.id}</span><a href="${escapeHtml(r.url)}" target="_blank" rel="noopener">${escapeHtml(r.title)}</a>
    <span class="rmeta">${escapeHtml(r.channel)} · ${escapeHtml(r.duration)} · ${r.type}</span>
    <span class="rwhy"><em>Why:</em> ${escapeHtml(r.why)}</span>
    <span class="rwhy"><em>After:</em> ${escapeHtml(r.after_this_you_can)}</span></li>`;
}

function renderCurriculum(curriculum, resources) {
  const byDay = {};
  resources.forEach((r) => { (byDay[r.day] = byDay[r.day] || []).push(r); });

  const tabs = document.getElementById("weekTabs");
  const weeksEl = document.getElementById("weeks");

  curriculum.weeks.forEach((week) => {
    const days = curriculum.days.filter((d) => d.week === week.week);
    const first = days[0].day;
    const last = days[days.length - 1].day;
    const skills = [...new Set(days.flatMap((d) => d.topics))].slice(0, 10);

    tabs.insertAdjacentHTML("beforeend", `<a href="#week-${week.week}" data-week="${week.week}">Week ${week.week}</a>`);

    const dayRows = days.map((d) => {
      const res = byDay[d.day] || [];
      const learn = res.length
        ? `<ol class="res">${res.map(resourceItem).join("")}</ol>`
        : `<p class="muted">No new resources: review, practise and catch up.</p>`;
      return `<details class="day" id="day-${d.day}">
        <summary><span class="dnum">Day ${d.day}</span><span class="dgoal">${escapeHtml(d.goal)}</span><span class="dtype">${dateForDay(curriculum.start_date, d.day)}${d.type === "review" ? " · lighter" : ""}</span></summary>
        <div class="day-body">
          <div><h4>Learn (in this order)</h4>${learn}</div>
          <div><h4>Build</h4>
            <div class="task"><b>Topics</b>${d.topics.map(escapeHtml).join(" · ")}</div>
            <div class="task"><b>Build task (ShipReady)</b>${escapeHtml(d.build)}</div>
            <div class="task"><b>Deliverable / commit</b>${escapeHtml(d.deliverable)}</div>
            <div class="task"><b>Job hunt slot</b>${escapeHtml(d.job_hunt)}</div>
          </div>
        </div>
      </details>`;
    }).join("");

    weeksEl.insertAdjacentHTML("beforeend", `
      <article class="week-card" id="week-${week.week}">
        <div class="week-grid">
          <div class="rail"><div><div class="lbl">Week</div><div class="num">${String(week.week).padStart(2, "0")}</div></div>
            <div><div class="lbl">Days</div><div class="days">${first}–${last}</div></div></div>
          <div class="week-content">
            <h3>${escapeHtml(week.title)}</h3>
            <p class="goal"><b>Milestone:</b> ${escapeHtml(week.milestone)}</p>
            <p class="goal muted">By day ${last}: ${escapeHtml(days[days.length - 1].deliverable)}</p>
            <div class="pills">${skills.map((s) => `<span class="pill">${escapeHtml(s)}</span>`).join("")}</div>
            ${dayRows}
          </div>
        </div>
      </article>`);
  });

  // Highlight the week tab for the week currently on screen
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        const id = entry.target.id.replace("week-", "");
        tabs.querySelectorAll("a").forEach((a) => a.classList.toggle("active", a.dataset.week === id));
      }
    });
  }, { rootMargin: "-40% 0px -55% 0px" });
  document.querySelectorAll(".week-card").forEach((card) => observer.observe(card));

  // Schedules
  const schedHtml = Object.entries(curriculum.schedules).map(([name, rows]) =>
    `<div><h4>${name === "weekday" ? "Mon–Sat (~12 h)" : "Sunday (lighter, ~8 h)"}</h4><table><tbody>${rows.map(([t, a]) => `<tr><td>${t}</td><td>${escapeHtml(a)}</td></tr>`).join("")}</tbody></table></div>`
  ).join("");
  document.getElementById("schedules").innerHTML = schedHtml;

  if (resources[0]) document.getElementById("verifiedOn").textContent = resources[0].verified_on;
}

function renderTracker(curriculum) {
  const progress = readProgress();
  const tracker = document.getElementById("tracker");
  tracker.innerHTML = curriculum.days.map((d) =>
    `<label><input type="checkbox" data-day="${d.day}" ${progress[d.day] ? "checked" : ""}> Day ${d.day}</label>`
  ).join("");

  function update() {
    const done = Object.values(progress).filter(Boolean).length;
    document.getElementById("progressFill").style.width = `${(done / curriculum.days.length) * 100}%`;
    document.getElementById("progressText").textContent = `${done} / ${curriculum.days.length} days complete`;
  }
  tracker.addEventListener("change", (event) => {
    const day = event.target.dataset.day;
    progress[day] = event.target.checked;
    saveProgress(progress);
    update();
  });
  update();
}

function setupTheme() {
  const button = document.getElementById("themeToggle");
  try {
    const saved = localStorage.getItem("aicareeros-theme");
    if (saved) document.documentElement.dataset.theme = saved;
  } catch (error) { /* ignore */ }
  button.addEventListener("click", () => {
    const isDark = document.documentElement.dataset.theme === "dark" ||
      (!document.documentElement.dataset.theme && matchMedia("(prefers-color-scheme: dark)").matches);
    const next = isDark ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem("aicareeros-theme", next); } catch (error) { /* ignore */ }
  });
}

async function main() {
  setupTheme();
  renderSkills();
  renderMilestones();
  try {
    const [curriculum, resources] = await Promise.all([
      fetch("data/curriculum.json").then((r) => r.json()),
      fetch("data/resources.json").then((r) => r.json()),
    ]);
    renderCurriculum(curriculum, resources);
    renderTracker(curriculum);
  } catch (error) {
    document.getElementById("weeks").innerHTML =
      `<p class="muted">Could not load the curriculum data (${escapeHtml(error.message)}). If you opened this file directly, serve the folder instead: <code>python3 -m http.server</code>.</p>`;
  }
}

main();
