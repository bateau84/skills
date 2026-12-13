---
name: visual-companion
description: Browser-based visual brainstorming companion for showing mockups, diagrams, and interactive A/B/C choices during conversation. Use when a question would be clearer shown than described — UI mockups, wireframes, architecture diagrams, side-by-side comparisons, flowcharts.
---

# Visual Companion

Browser-based visual brainstorming companion for showing mockups, diagrams, and interactive options during conversation.

## When to Use

Decide per-question, not per-session. The test: **would the user understand this better by seeing it than reading it?**

**Use the browser** when the content IS visual:

- UI mockups, wireframes, layouts, component designs
- Architecture diagrams, data flow, relationship maps
- Side-by-side visual comparisons
- Design polish — look and feel, spacing, visual hierarchy
- State machines, flowcharts, entity relationships

**Use the terminal** when the content is text:

- Requirements and scope questions
- Conceptual A/B/C choices described in words
- Tradeoff lists, pros/cons tables
- Technical decisions — API design, data modeling
- Clarifying questions

A question _about_ a UI topic is not automatically visual. "What kind of wizard do you want?" → terminal. "Which of these wizard layouts feels right?" → browser.

## Offering the Companion

Do NOT offer it upfront. Wait until a question would genuinely be clearer shown than told. The first time that happens, offer it as its own message:

> "This next part might be easier if I show you — I can put together mockups, diagrams, and comparisons in a browser tab as we go. Want me to?"

This offer MUST be its own message — no other content. Wait for the user's response. If they decline, continue text-only.

## Starting a Session

**Scratch** is disposable after a bounded operation and its required results are preserved. **Work** is state needed to resume unfinished work; keep it across turns, session exits and restarts until the owning work completes and its needed outputs are durable. Visual discussions normally use work so screens and decisions survive a server stopping. Choose scratch only when all session contents may be discarded as soon as that server exits.

The bundled launcher uses `AGENT_WORKSPACE_ROOT`, or `${XDG_DATA_HOME:-$HOME/.local/share}/agent-workspaces`, with separate `scratch/` and `work/` directories. Override it with `--workspace-root /absolute/disk/path`. Verify capacity; on Linux the launcher refuses a detected memory-backed filesystem and never falls back to `/tmp`. The optional `--project-dir` records which project the session concerns; it does not place new files in that project.

These lifetimes and cleanup duties apply without an agent charter or Loom. When `loom_workspace` or another host workspace capability is available, allocate the intended kind there first and pass its returned path as `--workspace-root`, with the same `--workspace-kind`. The companion creates an owned child session inside that allocation; its stop script never removes the manager-owned outer directory. Keep the outer workspace reference as well as the returned session paths. A denied or failed allocation is not permission to use the standalone fallback. Only when no manager is installed, let the bundled launcher allocate directly under the configured root. Keep the purpose and retention decision in the existing task record or handoff.

```bash
SKILL_DIR="/absolute/path/to/installed/visual-companion"  # resolve from the actual loaded SKILL.md location
SCRIPTS="$SKILL_DIR/scripts"
"$SCRIPTS/start-server.sh" --project-dir /path/to/project --workspace-kind work --open
```

Returns JSON with `screen_dir`, `state_dir`, `workspace_kind`, and `url`. Save the active connection values and record the session's workspace reference, purpose, owner and cleanup condition in the existing task record or Loom ledger.
Share the full URL (includes session key) with the user as a fallback.

## The Loop

1. **Check server is alive** — verify `$STATE_DIR/server-info` exists and `$STATE_DIR/server-stopped` does not. Restarting creates a new session directory and normally a new URL/token, even for the same `--project-dir`. Before restarting, account for the old session in the existing task record or Loom ledger: keep its session path, any outer workspace ID, needed contents, owner and cleanup condition until its disposition is resolved. Parse the fresh JSON output and replace only the **active connection** values (`screen_dir`, `state_dir` and URL); retain the previous workspace reference separately. Copy required screens into the new directory and keep prior evidence discoverable. The launcher no longer reads project `.brainstorm/.last-port` or `.last-token` for reconnection. Never continue writing to paths from the stopped session or reuse its browser link as evidence of current state.

2. **Write HTML** to a new file in `screen_dir`:
   - Use semantic filenames: `layout.html`, `architecture.html`, `comparison.html`
   - Never reuse filenames — each screen gets a fresh file
   - Use your file-creation tool — never cat/heredoc
   - Server automatically serves the newest file

3. **Tell user what to expect and end your turn:**
   - Remind them of the URL
   - Brief text summary of what's on screen
   - Ask them to respond: "Take a look and let me know what you think."

4. **On your next turn:**
   - Read `$STATE_DIR/events` if it exists — JSON lines of user clicks
   - Merge with their terminal text for the full picture
   - Terminal message is primary; events provide structured interaction data

5. **Iterate or advance** — if feedback changes current screen, write a new version (e.g., `layout-v2.html`). Only move on when current step is validated.

6. **Unload when returning to text** — when the next point doesn't need the browser, push a waiting screen:
   ```html
   <!-- filename: waiting-unique-step-id.html -->
   <div
     style="display:flex;align-items:center;justify-content:center;min-height:60vh"
   >
     <p class="subtitle">Continuing in terminal...</p>
   </div>
   ```

## Writing Content Fragments

Write just the content — no `<html>`, no CSS, no `<script>`. The server wraps it in the frame template automatically.

```html
<h2>Which layout works better?</h2>
<p class="subtitle">Consider readability and visual hierarchy</p>

<div class="options">
  <div class="option" data-choice="a" onclick="toggleSelect(this)">
    <div class="letter">A</div>
    <div class="content">
      <h3>Single Column</h3>
      <p>Clean, focused reading experience</p>
    </div>
  </div>
  <div class="option" data-choice="b" onclick="toggleSelect(this)">
    <div class="letter">B</div>
    <div class="content">
      <h3>Two Column</h3>
      <p>Sidebar navigation with main content</p>
    </div>
  </div>
</div>
```

## CSS Classes Available

### Options (A/B/C choices)

```html
<div class="options">
  <div class="option" data-choice="a" onclick="toggleSelect(this)">
    <div class="letter">A</div>
    <div class="content">
      <h3>Title</h3>
      <p>Description</p>
    </div>
  </div>
</div>
```

Multi-select: Add `data-multiselect` to the container.

### Cards (visual designs)

```html
<div class="cards">
  <div class="card" data-choice="design1" onclick="toggleSelect(this)">
    <div class="card-image"><!-- mockup --></div>
    <div class="card-body">
      <h3>Name</h3>
      <p>Description</p>
    </div>
  </div>
</div>
```

### Mockup container

```html
<div class="mockup">
  <div class="mockup-header">Preview: Dashboard</div>
  <div class="mockup-body"><!-- content --></div>
</div>
```

### Split view (side-by-side)

```html
<div class="split">
  <div class="mockup"><!-- left --></div>
  <div class="mockup"><!-- right --></div>
</div>
```

### Pros/Cons

```html
<div class="pros-cons">
  <div class="pros">
    <h4>Pros</h4>
    <ul>
      <li>Benefit</li>
    </ul>
  </div>
  <div class="cons">
    <h4>Cons</h4>
    <ul>
      <li>Drawback</li>
    </ul>
  </div>
</div>
```

### Mock elements (wireframe building blocks)

```html
<div class="mock-nav">Logo | Home | About | Contact</div>
<div style="display:flex;">
  <div class="mock-sidebar">Navigation</div>
  <div class="mock-content">Main content area</div>
</div>
<button class="mock-button">Action Button</button>
<input class="mock-input" placeholder="Input field" />
<div class="placeholder">Placeholder area</div>
```

## Browser Events Format

```jsonl
{"type":"click","choice":"a","text":"Option A - Simple Layout","timestamp":1706000101000}
{"type":"click","choice":"b","text":"Option B - Hybrid","timestamp":1706000115000}
```

For **single-select**, the latest event can indicate the most recent clicked choice. For **multi-select**, a click can toggle an option *off*; the event does not record the resulting selected set. Confirm the active selection from the UI or with the user; do not treat the last clicked value as the final multi-selection.
Event timestamps are milliseconds since the Unix epoch (`Date.now()`), not seconds. A missing events file is missing evidence, not proof of no interaction: a new screen filename resets it. `text` is the clicked option's full text content, not a separately supplied label.

## Design Tips

- Scale fidelity to the question — wireframes for layout, polish for polish questions
- Explain the question on each page
- 2-4 options max per screen
- Use real content when it matters (Unsplash images for visual work)
- Keep mockups simple — layout and structure, not pixel-perfect

## Cleaning Up

```bash
SESSION_DIR="$(dirname "$STATE_DIR")"  # stop-server expects the parent of state_dir, not state_dir itself
"$SCRIPTS/stop-server.sh" "$SESSION_DIR"
```

Read the returned `status` and `cleanup` values. Work sessions retain screens, logs and interaction state when the server stops. Scratch sessions remove their owned directory after normal shutdown, including idle/owner-exit shutdown; after a crash, invoke the stop script to reconcile the exact recorded session. An unknown or still-running process blocks cleanup. If process inspection fails, preserve the session and metadata, restore inspection and retry; an inspection error does not establish that a process stopped. A path being old or located under `/tmp` is never deletion authority.

When the discussion's work is complete, preserve required designs and decisions in their durable project home, confirm no other consumer needs the session, then remove that owned work session:

```bash
"$SCRIPTS/stop-server.sh" "$SESSION_DIR" --remove
```

For a manager-allocated workspace, release this consumer and request outer-workspace removal through that manager only after the server has stopped and all required results are preserved. Never remove the outer allocation with a shell command. Resolve the active session and every retained earlier session from this discussion; a new connection does not discharge an older workspace's cleanup duty. Report each as removed, retained with an owner and reason, or blocked with the next cleanup action, and update its existing record. The scripts never recursively remove an unmarked legacy session, even with `--remove`; legacy `.brainstorm/` contents and tokens require separately scoped cleanup after checking their ownership and remaining consumers. Node and a reachable browser are prerequisites; on SSH/headless hosts expose loopback through an approved tunnel, never silently bind publicly or claim `--open` displayed a browser.
