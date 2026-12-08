// Renders the curriculum, skills, live roadmap and progress tracker from data/*.json and GitHub Issues.
// Plain JavaScript, no build step, so it runs on GitHub Pages as-is.

// Share of posts asking for each skill, from 10,137 AI job posts collected 2026-12-03
// ("target pool" = India-open, early-career AI posts; FDE = Forward Deployed Engineer posts).
const CORE_SKILLS = [
  ["Python", "66% of target pool"], ["LLM APIs & prompting", "55%"],
  ["AI agents / tool use / MCP", "40% · 58% of AI Engineer posts"], ["Agent orchestration + harness engineering", "multi-agent in 15% of AI posts"], ["APIs / backend (FastAPI)", "34% · 67% of FDE posts"],
  ["RAG / retrieval / hybrid search", "32%"], ["Cloud (AWS / GCP / Azure)", "29% · 36% of FDE posts"],
  ["Databases + SQL", "24% / 18%"], ["Evals / testing of AI systems", "19% · 43% of FDE posts"],
  ["System design", "19% · 38% of FDE posts"], ["LLMOps / observability", "18%"],
  ["Agent frameworks (LangChain / LangGraph)", "17%"], ["Docker + CI/CD", "17% / 15%"],
  ["TypeScript", "15% · 46% of FDE posts"], ["Customer-facing work", "70% of FDE posts · already have"],
  ["Security, guardrails, PII", "17% / 11%"],
  ["Using coding agents (Claude Code)", "18% of AI Engineer posts"],
];

const REPO = "aiwithsubh/shipready";
const ISSUE_URL = (n) => n ? `https://github.com/${REPO}/issues/${n}` : `https://github.com/${REPO}/issues`;  // F26-F29 have no issue yet

const STORAGE_KEY = "aicareeros-45-progress-v1";  // separate from the 40-day tracker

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

const SCHEDULE_NAMES = {
  weekday: "Feature day (Mon–Sat)",
  depth: "Depth day (no new feature: learn, live drill, explain)",
  sunday: "Sunday (lighter, release day)",
  light: "Holiday (light: about 2 hours in total)",
  setup: "Day 2: first day at the company: functions + F01",
};

const DAY_TAGS = { review: " · lighter", depth: " · depth day", light: " · light day", setup: " · first day at the company", launch: " · launch day" };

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

// Live roadmap: GitHub Issues are the source of truth (closed = shipped).
// If the GitHub API is unreachable or rate-limited, fall back to the plan in data/features.json.
async function loadIssueStates() {
  try {
    const response = await fetch(`https://api.github.com/repos/${REPO}/issues?state=all&per_page=100`);
    if (!response.ok) throw new Error(`GitHub API ${response.status}`);
    const issues = await response.json();
    const states = {};
    issues.forEach((issue) => { states[issue.number] = issue.state; });
    return { states, live: true };
  } catch (error) {
    return { states: {}, live: false };
  }
}

function renderRoadmap(plan, issueStates) {
  const isShipped = (issue) => issueStates.states[issue] === "closed";
  const releases = plan.releases.map((release) => {
    const features = plan.features.filter((f) => f.release === release.version);
    const done = (features.length > 0 && features.every((f) => isShipped(f.issue)));
    return { ...release, features, done };
  });
  const current = releases.find((r) => !r.done);
  const shipped = releases.filter((r) => r.done);
  const next = releases.filter((r) => !r.done && r !== current);

  const featureLi = (f) => `<li class="${isShipped(f.issue) ? "is-done" : ""}"><span class="fid">${f.id}</span>
    <a href="${ISSUE_URL(f.issue)}" target="_blank" rel="noopener">${f.name ? `<b>${escapeHtml(f.name)}</b>: ` : ""}${escapeHtml(f.title)}</a>
    <span class="fday">Day ${f.day}</span></li>`;
  const releaseBlock = (r) => `<div class="rel"><div class="rel-head"><span class="rv">${r.version}</span>
    <strong>${r.codename ? `“${escapeHtml(r.codename)}” · ` : ""}${escapeHtml(r.title)}</strong><span class="rdue">${r.done ? "shipped" : "due " + r.due.slice(5)}</span></div>
    <p class="muted">${r.codename_why ? `<i>${escapeHtml(r.codename)}: ${escapeHtml(r.codename_why)}.</i> ` : ""}${escapeHtml(r.summary)}</p>${r.features.length ? `<ul class="flist">${r.features.map(featureLi).join("")}</ul>` : ""}</div>`;

  const column = (title, cls, inner) => `<div class="rm-col ${cls}"><h3>${title}</h3>${inner}</div>`;
  document.getElementById("roadmap").innerHTML =
    column("✅ Shipped", "col-shipped", shipped.map(releaseBlock).join("") || `<p class="muted">Nothing yet.</p>`) +
    column("🚧 Shipping now", "col-now", current ? releaseBlock(current) : `<p class="muted">All planned releases shipped.</p>`) +
    column("⏭️ Next", "col-next", next.map(releaseBlock).join("") || `<p class="muted">Nothing scheduled.</p>`) +
    column("💡 Later", "col-later", `<ul class="flist">${plan.later.map((idea) =>
      `<li><a href="${ISSUE_URL(idea.issue)}" target="_blank" rel="noopener">${escapeHtml(idea.title)}</a><span class="rwhy">${escapeHtml(idea.why)}</span></li>`).join("")}</ul>`);

  const total = plan.features.length;
  const done = plan.features.filter((f) => isShipped(f.issue)).length;
  document.getElementById("roadmapStatus").textContent = issueStates.live
    ? `Live from GitHub Issues: ${done} of ${total} features shipped.`
    : `Showing the plan (GitHub was unreachable, so live status isn't shown).`;
}

// "LEARN (IN THIS ORDER) - 2h 30m" -> heading text plus a time that keeps its lower-case letters
function timedHeading(text) {
  const [name, time] = text.split(" - ");
  return time ? `${escapeHtml(name)} - <span class="dur">${escapeHtml(time)}</span>` : escapeHtml(name);
}

function resourceItem(r) {
  return `<li><span class="rid">${r.id}</span><a href="${escapeHtml(r.url)}" target="_blank" rel="noopener">${escapeHtml(r.title)}</a>
    <span class="rmeta">${escapeHtml(r.channel)} · ${escapeHtml(r.duration)} · ${r.type}</span>
    ${r.plan_note ? `<span class="rplan">Today: ${r.plan_minutes} min (${escapeHtml(r.plan_note)})</span>` : ""}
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
        <summary><span class="dnum">Day ${d.day}</span><span class="dgoal">${escapeHtml(d.goal)}</span><span class="dtype">${d.date_label ? escapeHtml(d.date_label) : dateForDay(curriculum.start_date, d.day)}${DAY_TAGS[d.type] || ""}${d.times ? ` · ${d.times.total_label}` : ""}</span></summary>
        <div class="day-body">
          <div><h4>${d.times ? timedHeading(d.times.learn_label) : "Learn (in this order)"}</h4>
            ${d.times && d.times.learn_exact_label ? `<p class="muted learn-sum">The resources below add up to ${escapeHtml(d.times.learn_exact_label)}${d.times.learn_exact_label !== d.times.learn_label.split(" - ")[1] ? `, rounded up to ${escapeHtml(d.times.learn_label.split(" - ")[1])} for the timetable` : ""}.</p>` : ""}
            ${learn}</div>
          <div><h4>${d.times ? timedHeading(d.times.build_label) : "Build"}</h4>
            ${d.ship ? `<div class="ship"><span class="ship-k">Ship today</span><a href="${ISSUE_URL(d.ship.issue)}" target="_blank" rel="noopener">${d.ship.id} ${d.ship.name ? `<b>${escapeHtml(d.ship.name)}</b>: ` : ""}${escapeHtml(d.ship.title)}${d.ship.issue ? ` (#${d.ship.issue})` : ""}</a><span class="ship-r">→ ${d.ship.release}</span></div>${d.ship.ticket ? `<div class="task"><b>Ticket from ${escapeHtml(d.ship.ticket.from)}</b>${escapeHtml(d.ship.ticket.context)}</div>` : ""}` : ""}
            ${d.release ? `<div class="ship release"><span class="ship-k">Release day</span><a href="https://github.com/${REPO}/releases" target="_blank" rel="noopener">${d.release.version}${d.release.codename ? ` “${escapeHtml(d.release.codename)}”` : ""}: ${escapeHtml(d.release.title)}</a></div>` : ""}
            ${d.exercism ? `<div class="task exercism"><b>Exercism: yesterday's exercise, the next morning (${d.type === "light" ? "optional, " : ""}15–20 min, no AI)</b><a href="${escapeHtml(d.exercism.url)}" target="_blank" rel="noopener">${escapeHtml(d.exercism.slug)}</a> · ${escapeHtml(d.exercism.why)}<code class="excmd">exercism download --track=python --exercise=${escapeHtml(d.exercism.slug)}</code></div>` : ""}
            <div class="task"><b>Topics</b>${d.topics.map(escapeHtml).join(" · ")}</div>
            <div class="task"><b>${d.ship ? "Feature" : "Tasks"}</b>${escapeHtml(d.build)}</div>
            ${d.company && d.company.length ? `<div class="task"><b>Company (simulation)</b><ul>${d.company.map((x) => `<li>${escapeHtml(x)}</li>`).join("")}</ul></div>` : ""}
            <div class="task"><b>Shipped when</b>${escapeHtml(d.deliverable)}</div>
            <div class="task"><b>Job hunt slot</b>${escapeHtml(d.job_hunt)}</div>
            ${d.schedule ? `<div class="task timetable"><b>Today's timetable (${escapeHtml(d.times.total_label)} of work)</b><table><tbody>${d.schedule.map(([t, a]) => `<tr><td>${t}</td><td>${escapeHtml(a)}</td></tr>`).join("")}</tbody></table></div>` : ""}
            ${d.explain ? `<div class="task explain"><b>Explain it (out loud, before you call the day done)</b><ul>${d.explain.map((q) => `<li>${escapeHtml(q)}</li>`).join("")}</ul></div>` : ""}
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
            <p class="goal"><b>Ends with:</b> ${escapeHtml(week.milestone)}</p>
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
    `<div><h4>${SCHEDULE_NAMES[name] || name}</h4><table><tbody>${rows.map(([t, a]) => `<tr><td>${t}</td><td>${escapeHtml(a)}</td></tr>`).join("")}</tbody></table></div>`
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
  try {
    const [curriculum, resources, plan, issueStates] = await Promise.all([
      fetch("data/curriculum.json").then((r) => r.json()),
      fetch("data/resources.json").then((r) => r.json()),
      fetch("data/features.json").then((r) => r.json()),
      loadIssueStates(),
    ]);
    renderRoadmap(plan, issueStates);
    renderCurriculum(curriculum, resources);
    renderTracker(curriculum);
  } catch (error) {
    document.getElementById("weeks").innerHTML =
      `<p class="muted">Could not load the curriculum data (${escapeHtml(error.message)}). If you opened this file directly, serve the folder instead: <code>python3 -m http.server</code>.</p>`;
  }
}

main();
