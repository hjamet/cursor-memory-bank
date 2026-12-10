---
name: briefing
description: "Maintains a living, 100% self-sufficient English Shared Project Note (`notes/Project Overview <Project>.md`) for supervisors and collaborators via `obsidian-comment-share` (`henri-obsidian-share.web.app`): meeting-ready instant snapshot opening with an ordered experiment roadmap & outcome table (completed -> active -> planned), concise per-optimization structure (idea + quantified improvement metric + brief explanation without technical plumbing), prominent empirical comparison plots/tables (zero decorative images), strict first-person `I` / `my` (never `we decided`), explicit dates (zero relative words), atomic question headings, concise senior scientific-writing prose (zero bullet lists, zero em-dashes), zero spin or conclusions, `[!quote]` callouts attributing feedback by first name (`Michalis:` / `Yash:` + new line `Henri:`), and ABSOLUTE BAN on unsolicited questions to readers (zero `[!question]` callouts, question subsections, or interrogative body sentences; purge legacy ones on every update; add questions ONLY when Henri explicitly instructs them). Trigger on /briefing."
---
# 📋 `/briefing` — Self-Sufficient Collaborator Project Notes (`obsidian-comment-share`)

**Purpose**: Maintain **one single living English Shared Project Note per research project** (`notes/Project Overview <Project>.md`, replacing legacy dated briefings and Loop pages) published and updated in place on `https://henri-obsidian-share.web.app` via the **`obsidian-comment-share`** plugin CLI (`share_url`, **mandatory** short English `share_description`, and `share_readers` persisted in YAML frontmatter so collaborators see their personal `My Notes` hub, exact `vN -> vN+1` AST word-diffs, step with `↑`/`↓`, validate individual diffs with `Ctrl+Enter`, and leave inline comments on text and figures).

> [!IMPORTANT]
> **Mandatory Co-Activation with [`scientific-writing`](file:///c:/Users/hjamet/Documents/VoiceNotes/_agents/skills/scientific-writing/SKILL.md)**: Always enforce `scientific-writing` before drafting or updating any `Project Overview <Project>.md` note, and run `avoid-ai-writing` (`detect.js` + `check-style.js`) plus the zero-questions check below before publishing.

---

## 🎯 1. Core Communication Norms with Supervisors & Collaborators (MANDATORY)

1. **Meeting-Ready Instant Snapshot — Ordered Roadmap Table + 3-Part Chronological Structure (`Past` / `Present` / `Future`)**:
   - Every `Project Overview <Project>.md` note MUST work as a **5-second meeting-ready snapshot** for supervision meetings without unnecessary low-level technical details.
   - **Opening Ordered Roadmap & Results Table** (*directive by Henri, 10/12/2026*): right below the H1 (before or opening `Past`), display one compact master table listing **every major experiment and optimization in exact execution order** (completed $\to$ active $\to$ planned) with columns `Order` (`1, 2, 3...`), `Experiment / Optimization`, `Status` (`Done` / `In Progress` / `Todo`), and `Key Measured Gain / Outcome`, so Henri and supervisors immediately see the full experimental sequence, what each step yielded, and what comes next.
   - **Three Chronological H2 Sections** (each phrased as a concise atomic English question ending with `?`, containing atomic question `H3` subsections inside):
     1. **Past (`What Have I Completed and Verified So Far?`)**: core research question, submitted manuscripts and notification/decision dates, verified empirical tables and prominent comparative plots for major model/method comparisons, and resolved audits/feedback.
     2. **Present (`What Am I Working On Right Now?`)**: active workstreams with explicit `Status` (`Done` / `In Progress` / `Todo`), live partial results, current observations, and active blockers (factual status report only, zero questions).
     3. **Future (`What Is My Planned Roadmap and Next Steps?`)**: ordered upcoming experiments, candidate directions, target conference/venue comparisons, and concrete next steps (present plans and trade-offs neutrally; zero questions directed to readers).
   - **Uniform 3-Part Micro-Structure per Optimization / Experiment** (*directive by Henri, 10/12/2026*): for each completed or evaluated optimization/experiment inside `Past` / `Present`, present concisely (in continuous prose + table/plot, zero bullet lists, zero unnecessary technical plumbing): (a) **the idea** in one clear sentence, (b) **the clear quantified improvement metric** (exact measured delta vs baseline in table/plot plus orientation gain), and (c) **a short explanatory paragraph** (`2` to `4` tight sentences) clarifying the magnitude of the effect and why the optimization helped or failed.
2. **Strict First-Person Singular Voice (`I` / `my`) — NEVER `we` / `our`**:
   - This note is maintained solely by Henri as his personal research briefing to supervisors and collaborators. **Always write in the first person singular (`I ran`, `I propose`, `my analysis`, `my view`)** and **never write *"we decided"*, *"we chose"*, or *"our plan"*** (which falsely implies collaborators already approved pending choices). Refer to shared manuscripts neutrally (*"the submitted manuscript"*, *"the Phase I dataset"*).
3. **100% English, Atomic Question Headings & Tight Non-Verbose Prose**:
   - Every `H2` (`##`) and `H3` (`###`) heading MUST be a concise, atomic question in plain academic English ending with `?`. Reserve `?` **exclusively** for structural headings, never for asking readers questions in body prose.
   - **Concise continuous paragraphs (`2` to `4` tight sentences), zero bullet lists, numbers in tables**: explain *what I tested*, *why*, *current status* (`Done`, `In Progress`, `Todo`), and *how to read the table/figure* without verbose padding or multi-clause walls of text. Keep exact numbers, means $\pm$ SEM/SD, test statistics, and $p$-values in Markdown tables and figures (at most 1–2 orientation magnitudes in prose). Target `0` em-dashes (`—`, `--`) and `0` AI clichés (`avoid-ai-writing`).
4. **ZERO Decorative Images — Empirical Graphs, Plots & Technical Diagrams ONLY**:
   - **Strictly forbid** AI-generated header illustrations or decorative cover banners (omit `Image:` from body; use only scientific visuals). Only embed data plots, statistical comparison charts, heatmaps, protocol/architecture Mermaid diagrams, and timeline Gantt charts (`![[plot.png]]`).
5. **100% Self-Sufficient Snapshot & Explicit Calendar Dates (ZERO Relative Words)**:
   - **Zero internal vault links or plumbing**: never include `[[notes/...]]`, local `file:///...` paths, script names, internal IDs (`#7201`, `LOOP #...`), server IPs, participant hashes, or low-level hyperparameters. Use only public external URLs (OpenReview, Overleaf view-only link, OSF DOI, live study prototypes, companion `/briefing` share URLs, published papers).
   - **Explicit dates only (NEVER `"today"`, `"yesterday"`, `"tomorrow"`, `"this week"`)** (*directive by Henri, 01/12/2026*): shared briefings are read asynchronously days or weeks later. Always write explicit calendar dates (e.g., *"on November 30, 2026"*, *"as of December 1, 2026"*).
   - **Clean general prose**: keep headings, tables, figures, and status prose neutral and universal so the same link serves all readers cleanly (first-name attribution is used inside feedback callouts below).
6. **Collaborator Feedback (`[!quote]` with `Michalis:` / `Yash:` & `Henri:`), Zero Spin & ABSOLUTE Ban on Unsolicited Questions**:
   - Surface prior critiques or requests inside the relevant section using a compact **`> [!quote] Feedback Addressed (<Date>): <Topic>`** callout formatted on **two lines** (*directive by Henri, 01/12/2026*):
     ```markdown
     > [!quote] Feedback Addressed (November 18, 2026): <Topic>
     > Yash: <concise factual summary of the feedback or request>
     > Henri: <concise factual response and verified resolution>
     ```
     Use the exact collaborator first name(s) who raised the point (`Yash:`, `Michalis:`, `Michalis & Yash:`, etc.), followed on a **new line** by `Henri:` (NEVER `"Feedback raised:"` / `"My response:"`). Include **no "Conclusion" section** and report null, marginal, and counter-intuitive results side-by-side in tables without spin.
   - **STRICT ZERO-QUESTIONS RULE — Pure Factual Status Report ONLY** (*directives by Henri, 30/11 & 01/12/2026*): A briefing strictly reports progress, results, designs, and trade-offs. **NEVER invent, add, or keep ANY question directed to supervisors or collaborators on your own initiative** — zero `> [!question]` callouts, zero `"Open Questions"` / `"Decisions Needed"` / `"Strategic Decisions"` subsections, and **zero interrogative sentences in body prose** (*"Should I...?"*, *"Would you prefer...?"*, *"Which option...?"*). Agent-invented questions produce hollow filler repeating the paragraph right above; supervisors leave inline comments freely wherever they wish.
   - **Sole Exception & Mandatory Legacy Purge**: Include specific supervisor questions **ONLY** when Henri explicitly decides to ask them and instructs you to add them (delete them once resolved). On every update to an existing `Project Overview <Project>.md`, **audit and immediately delete any pre-existing `[!question]` callouts, decision-alignment question subsections, or body-prose questions** not explicitly requested by Henri.

---

## 🔄 2. Verification & `obsidian-comment-share` Publication Workflow

```powershell
# 1. Verify scientific prose hygiene (0 em-dashes, no AI clichés) & ZERO unsolicited body questions
node "c:\Users\hjamet\Documents\VoiceNotes\_agents\scripts-for-skills\avoid-ai-writing\skills\ai-writing-detector\scripts\detect.js" --file "c:\Users\hjamet\Documents\VoiceNotes\notes\Project Overview <Project>.md" --context technical
node "c:\Users\hjamet\Documents\VoiceNotes\_agents\scripts-for-skills\avoid-ai-writing\scripts\check-style.js" "c:\Users\hjamet\Documents\VoiceNotes\notes\Project Overview <Project>.md" --config technical
Select-String -Path "c:\Users\hjamet\Documents\VoiceNotes\notes\Project Overview <Project>.md" -Pattern '\[!question\]|^(?!\s*#).*\?(?:\s|$|\*\*|\)|"|'')|\b(today|yesterday|tomorrow|this week)\b|Feedback raised:|My response:' # MUST return 0 hits unless Henri explicitly requested specific questions

# 2. Pull any pending collaborator comments, then publish/update the Shared Project Note in place
node "c:\Users\hjamet\Documents\VoiceNotes\.obsidian\plugins\obsidian-comment-share\cli.cjs" pull
node "c:\Users\hjamet\Documents\VoiceNotes\.obsidian\plugins\obsidian-comment-share\cli.cjs" share "notes/Project Overview <Project>.md"
```

**Mandatory Reporting to Henri**: Always provide `[Project Overview <Project>.md](file:///...)`, the live capability URL `https://henri-obsidian-share.web.app/n/<shareId>?k=<readKey>` (`vN`), and the exact `node "...\cli.cjs" share "notes/Project Overview <Project>.md"` command.
