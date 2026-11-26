#
# This file is part of TEN Framework, an open source project.
# Licensed under the Apache License, Version 2.0.
#
"""Large-screen dashboard for the meeting uploader.

The phone remains the recorder and uploader. This page makes the board's
local processing visible to a room: newest meetings, current state, summary,
topics, and transcript.
"""

from aiohttp import web


HTML = r"""<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>N1-655 Local Meeting AI</title>
  <style>
    :root {
      color-scheme: light;
      --bg: #f4f7f6;
      --panel: #ffffff;
      --ink: #17201d;
      --muted: #64736f;
      --line: #d9e2df;
      --accent: #0f766e;
      --accent-soft: #d9f1ed;
      --warn: #9a5b12;
      --bad: #b42318;
      --ok: #177245;
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      min-height: 100vh;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont,
        "Segoe UI", sans-serif;
      color: var(--ink);
      background: var(--bg);
    }

    button, input {
      font: inherit;
    }

    a {
      color: var(--accent);
      text-decoration: none;
    }

    .shell {
      min-height: 100vh;
      display: grid;
      grid-template-columns: minmax(280px, 340px) minmax(0, 1fr);
    }

    .sidebar {
      border-right: 1px solid var(--line);
      background: #eef4f2;
      padding: 24px 18px;
      display: flex;
      flex-direction: column;
      gap: 18px;
    }

    .brand {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .eyebrow {
      color: var(--accent);
      font-size: 12px;
      font-weight: 800;
      letter-spacing: 0;
      text-transform: uppercase;
    }

    h1, h2, h3, p {
      margin: 0;
    }

    h1 {
      font-size: 24px;
      line-height: 1.1;
    }

    h2 {
      font-size: 18px;
      line-height: 1.2;
    }

    .muted {
      color: var(--muted);
    }

    .tiny {
      color: var(--muted);
      font-size: 12px;
    }

    .toolbar {
      display: flex;
      gap: 8px;
      align-items: center;
    }

    .icon-button {
      width: 38px;
      height: 38px;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: var(--panel);
      color: var(--ink);
      cursor: pointer;
    }

    .token-box {
      display: none;
      gap: 8px;
      align-items: stretch;
    }

    .token-box.visible {
      display: flex;
    }

    .token-box input {
      min-width: 0;
      flex: 1;
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 0 10px;
      background: var(--panel);
    }

    .meetings {
      display: flex;
      flex-direction: column;
      gap: 8px;
      overflow: auto;
      padding-right: 2px;
    }

    .meeting {
      width: 100%;
      min-height: 78px;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: var(--panel);
      padding: 12px;
      text-align: left;
      cursor: pointer;
    }

    .meeting.active {
      border-color: var(--accent);
      box-shadow: 0 0 0 2px var(--accent-soft);
    }

    .meeting-title {
      display: flex;
      gap: 8px;
      justify-content: space-between;
      align-items: flex-start;
      color: var(--ink);
      font-weight: 700;
    }

    .state {
      display: inline-flex;
      min-height: 24px;
      align-items: center;
      border-radius: 999px;
      padding: 2px 9px;
      white-space: nowrap;
      background: #e9eeec;
      color: #47524f;
      font-size: 12px;
      font-weight: 800;
    }

    .state.archived { background: #dff3e8; color: var(--ok); }
    .state.failed { background: #fde4df; color: var(--bad); }
    .state.queued { background: #fff1d7; color: var(--warn); }
    .state.processing { background: var(--accent-soft); color: var(--accent); }

    .main {
      min-width: 0;
      padding: 26px 30px 34px;
      display: flex;
      flex-direction: column;
      gap: 18px;
    }

    .top {
      display: grid;
      grid-template-columns: minmax(0, 1fr) auto;
      gap: 18px;
      align-items: start;
    }

    .title-block {
      display: flex;
      flex-direction: column;
      gap: 8px;
      min-width: 0;
    }

    .title-block h2 {
      font-size: clamp(24px, 3vw, 42px);
      line-height: 1.05;
      overflow-wrap: anywhere;
    }

    .board-mark {
      border: 1px solid var(--line);
      border-radius: 8px;
      background: var(--panel);
      padding: 12px 14px;
      min-width: 220px;
    }

    .metrics {
      display: grid;
      grid-template-columns: repeat(4, minmax(130px, 1fr));
      gap: 10px;
    }

    .metric {
      min-height: 82px;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: var(--panel);
      padding: 12px;
    }

    .metric strong {
      display: block;
      margin-top: 5px;
      font-size: 24px;
      line-height: 1.1;
    }

    .content {
      min-height: 0;
      display: grid;
      grid-template-columns: minmax(300px, 0.92fr) minmax(380px, 1.35fr);
      gap: 16px;
    }

    .panel {
      border: 1px solid var(--line);
      border-radius: 8px;
      background: var(--panel);
      padding: 16px;
      min-width: 0;
    }

    .panel h3 {
      margin-bottom: 10px;
      font-size: 16px;
    }

    .summary {
      white-space: pre-wrap;
      line-height: 1.55;
      font-size: 17px;
    }

    .topics {
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    .topic {
      border-top: 1px solid var(--line);
      padding-top: 12px;
    }

    .topic:first-child {
      border-top: 0;
      padding-top: 0;
    }

    .topic-head {
      display: flex;
      gap: 10px;
      justify-content: space-between;
      color: var(--muted);
      font-size: 13px;
      margin-bottom: 6px;
    }

    .transcript {
      max-height: calc(100vh - 300px);
      overflow: auto;
      display: flex;
      flex-direction: column;
      gap: 8px;
      padding-right: 3px;
    }

    .utterance {
      display: grid;
      grid-template-columns: 72px 90px minmax(0, 1fr);
      gap: 10px;
      align-items: start;
      border-top: 1px solid var(--line);
      padding-top: 8px;
      line-height: 1.45;
    }

    .utterance:first-child {
      border-top: 0;
      padding-top: 0;
    }

    .speaker {
      font-weight: 800;
      color: var(--accent);
    }

    .empty {
      min-height: 340px;
      display: grid;
      place-items: center;
      text-align: center;
      color: var(--muted);
      border: 1px dashed #b9c8c3;
      border-radius: 8px;
      background: rgba(255, 255, 255, 0.56);
      padding: 24px;
    }

    .error {
      color: var(--bad);
      font-weight: 700;
    }

    @media (max-width: 980px) {
      .shell {
        grid-template-columns: 1fr;
      }

      .sidebar {
        border-right: 0;
        border-bottom: 1px solid var(--line);
      }

      .main {
        padding: 20px 16px 28px;
      }

      .top, .content {
        grid-template-columns: 1fr;
      }

      .metrics {
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }

      .transcript {
        max-height: none;
      }
    }

    @media (max-width: 560px) {
      .metrics {
        grid-template-columns: 1fr;
      }

      .utterance {
        grid-template-columns: 1fr;
        gap: 3px;
      }
    }
  </style>
</head>
<body>
  <div class="shell">
    <aside class="sidebar">
      <div class="brand">
        <div class="eyebrow">N1-655 Local AI</div>
        <h1>會議紀錄大屏</h1>
        <p class="muted">手機錄音上傳，板端本地處理並展示結果。</p>
      </div>
      <div class="toolbar">
        <button class="icon-button" id="refresh" title="Refresh">↻</button>
        <span class="tiny" id="last-updated">waiting</span>
      </div>
      <div class="token-box" id="token-box">
        <input id="token" autocomplete="off" placeholder="Bearer token">
        <button class="icon-button" id="save-token" title="Save token">✓</button>
      </div>
      <div class="meetings" id="meetings"></div>
    </aside>
    <main class="main">
      <section class="top">
        <div class="title-block">
          <div class="eyebrow" id="pipeline-label">waiting for phone upload</div>
          <h2 id="meeting-title">等待會議上傳</h2>
          <p class="muted" id="meeting-subtitle">在手機 App 結束錄音並上傳後，這裡會自動更新。</p>
        </div>
        <div class="board-mark">
          <div class="tiny">Presentation source</div>
          <strong>http://<span id="host"></span>:8765/</strong>
          <p class="tiny">Results are read from the board uploader API.</p>
        </div>
      </section>

      <section class="metrics">
        <div class="metric">
          <span class="tiny">State</span><strong id="metric-state">idle</strong>
        </div>
        <div class="metric">
          <span class="tiny">Topics</span><strong id="metric-topics">0/0</strong>
        </div>
        <div class="metric">
          <span class="tiny">Speakers</span><strong id="metric-speakers">-</strong>
        </div>
        <div class="metric">
          <span class="tiny">Duration</span><strong id="metric-duration">-</strong>
        </div>
      </section>

      <section id="empty" class="empty">
        <div>
          <h2>Board ready</h2>
          <p>Start a meeting on the phone, upload it, and keep this screen open.</p>
        </div>
      </section>

      <section id="content" class="content" hidden>
        <div class="panel">
          <h3>摘要</h3>
          <p class="summary" id="summary"></p>
          <div style="height: 16px"></div>
          <h3>話題</h3>
          <div class="topics" id="topics"></div>
        </div>
        <div class="panel">
          <h3>逐字稿</h3>
          <div class="transcript" id="transcript"></div>
        </div>
      </section>
    </main>
  </div>

  <script>
    const state = {
      meetings: [],
      selectedId: null,
      token: localStorage.getItem("meeting-dashboard-token") || "",
    };

    const $ = (id) => document.getElementById(id);
    const stateClass = (s) => {
      if (s === "archived") return "archived";
      if (s === "failed" || s === "empty") return "failed";
      if (s === "queued") return "queued";
      if (!s || s === "idle") return "";
      return "processing";
    };

    function headers() {
      return state.token ? {"Authorization": "Bearer " + state.token} : {};
    }

    async function api(path) {
      const response = await fetch(path, {headers: headers(), cache: "no-store"});
      if (response.status === 401) {
        $("token-box").classList.add("visible");
        throw new Error("Authorization token required");
      }
      if (!response.ok) {
        const text = await response.text();
        throw new Error(text || response.statusText);
      }
      return response.json();
    }

    function mmss(seconds) {
      if (!Number.isFinite(seconds)) return "-";
      const total = Math.max(0, Math.floor(seconds));
      const h = Math.floor(total / 3600);
      const m = Math.floor((total % 3600) / 60);
      const s = total % 60;
      if (h > 0) return `${h}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
      return `${m}:${String(s).padStart(2, "0")}`;
    }

    function when(ts) {
      if (!ts) return "";
      return new Date(ts * 1000).toLocaleString([], {
        month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit"
      });
    }

    function titleOf(meeting) {
      return meeting?.title || meeting?.record?.title || "未命名會議";
    }

    function stateText(s) {
      const names = {
        queued: "queued",
        received: "received",
        segmenting: "segmenting",
        transcribing: "transcribing",
        summarizing: "summarizing",
        archived: "archived",
        failed: "failed",
        empty: "empty",
      };
      return names[s] || s || "idle";
    }

    function renderMeetings() {
      const root = $("meetings");
      root.innerHTML = "";
      if (!state.meetings.length) {
        root.innerHTML = '<p class="muted">No meetings yet.</p>';
        return;
      }
      for (const meeting of state.meetings) {
        const button = document.createElement("button");
        button.className = "meeting" + (meeting.meeting_id === state.selectedId ? " active" : "");
        button.onclick = () => {
          state.selectedId = meeting.meeting_id;
          renderMeetings();
          loadSelected();
        };
        button.innerHTML = `
          <div class="meeting-title">
            <span>${escapeHtml(titleOf(meeting))}</span>
            <span class="state ${stateClass(meeting.state)}">
              ${escapeHtml(stateText(meeting.state))}
            </span>
          </div>
          <div class="tiny">${escapeHtml(meeting.meeting_id)} ${when(meeting.received_at)}</div>
        `;
        root.appendChild(button);
      }
    }

    function renderEmpty(message, detail = "") {
      $("empty").hidden = false;
      $("content").hidden = true;
      $("empty").innerHTML = `
        <div><h2>${escapeHtml(message)}</h2><p>${escapeHtml(detail)}</p></div>
      `;
    }

    function renderStatusOnly(status, meeting) {
      $("pipeline-label").textContent = "processing on N1-655";
      $("meeting-title").textContent = titleOf(meeting);
      $("meeting-subtitle").textContent = status.error ||
        "The board is processing this meeting locally.";
      $("metric-state").textContent = stateText(status.state);
      $("metric-topics").textContent =
        `${status.progress?.topics_done || 0}/${status.progress?.topics_total || 0}`;
      $("metric-speakers").textContent = "-";
      $("metric-duration").textContent = "-";
      renderEmpty(
        status.error ? "Meeting needs attention" : "Processing in progress",
        status.error || "Summary and transcript will appear here when archived."
      );
    }

    function renderRecord(status, meeting) {
      const record = status.record;
      $("empty").hidden = true;
      $("content").hidden = false;
      $("pipeline-label").textContent = "archived on N1-655";
      $("meeting-title").textContent = titleOf({...meeting, record});
      $("meeting-subtitle").textContent = [
        record.meeting_id,
        record.recorded_at ? when(record.recorded_at) : "",
      ].filter(Boolean).join(" · ");
      $("metric-state").textContent = stateText(status.state);
      $("metric-topics").textContent = [
        status.progress?.topics_done || record.topics?.length || 0,
        status.progress?.topics_total || record.topics?.length || 0,
      ].join("/");
      $("metric-speakers").textContent = record.speaker_count || "-";
      $("metric-duration").textContent = mmss(record.duration_s);
      $("summary").textContent = record.summary || "沒有產出摘要。";
      renderTopics(record.topics || []);
      renderTranscript(record.topics || []);
    }

    function renderTopics(topics) {
      const root = $("topics");
      root.innerHTML = "";
      if (!topics.length) {
        root.innerHTML = '<p class="muted">No topics.</p>';
        return;
      }
      topics.forEach((topic, index) => {
        const item = document.createElement("div");
        item.className = "topic";
        item.innerHTML = `
          <div class="topic-head">
            <strong>話題 ${index + 1}</strong>
            <span>${mmss(topic.start_s)}-${mmss(topic.end_s)}</span>
          </div>
          <p>${escapeHtml(topic.error || topic.summary || "沒有話題摘要。")}</p>
        `;
        root.appendChild(item);
      });
    }

    function renderTranscript(topics) {
      const root = $("transcript");
      root.innerHTML = "";
      const rows = [];
      for (const topic of topics) {
        for (const utterance of topic.utterances || []) {
          rows.push({
            at: (topic.start_s || 0) + (utterance.start_s || 0),
            speaker: (utterance.speaker ?? 0) + 1,
            text: utterance.text || "",
          });
        }
      }
      if (!rows.length) {
        root.innerHTML = '<p class="muted">No transcript.</p>';
        return;
      }
      for (const row of rows) {
        const item = document.createElement("div");
        item.className = "utterance";
        item.innerHTML = `
          <div class="tiny">${mmss(row.at)}</div>
          <div class="speaker">說話人 ${row.speaker}</div>
          <div>${escapeHtml(row.text)}</div>
        `;
        root.appendChild(item);
      }
    }

    async function loadMeetings() {
      try {
        const body = await api("/meetings");
        state.meetings = body.meetings || [];
        if (!state.selectedId && state.meetings.length) {
          state.selectedId = state.meetings[0].meeting_id;
        }
        if (!state.meetings.find((m) => m.meeting_id === state.selectedId)) {
          state.selectedId = state.meetings[0]?.meeting_id || null;
        }
        renderMeetings();
        if (state.selectedId) {
          await loadSelected();
        } else {
          resetHeader();
          renderEmpty(
            "Board ready",
            "Start a meeting on the phone, upload it, and keep this screen open."
          );
        }
        $("last-updated").textContent = new Date().toLocaleTimeString();
      } catch (error) {
        renderEmpty("Dashboard cannot read the board", error.message);
      }
    }

    async function loadSelected() {
      if (!state.selectedId) return;
      const meeting = state.meetings.find((m) => m.meeting_id === state.selectedId) || {};
      const status = await api(`/meeting/${encodeURIComponent(state.selectedId)}`);
      if (status.record) renderRecord(status, meeting);
      else renderStatusOnly(status, meeting);
    }

    function resetHeader() {
      $("pipeline-label").textContent = "waiting for phone upload";
      $("meeting-title").textContent = "等待會議上傳";
      $("meeting-subtitle").textContent = "在手機 App 結束錄音並上傳後，這裡會自動更新。";
      $("metric-state").textContent = "idle";
      $("metric-topics").textContent = "0/0";
      $("metric-speakers").textContent = "-";
      $("metric-duration").textContent = "-";
    }

    function escapeHtml(value) {
      return String(value ?? "").replace(/[&<>"']/g, (c) => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
      }[c]));
    }

    $("host").textContent = location.hostname || "board";
    $("refresh").onclick = loadMeetings;
    $("token").value = state.token;
    $("save-token").onclick = () => {
      state.token = $("token").value.trim();
      localStorage.setItem("meeting-dashboard-token", state.token);
      loadMeetings();
    };

    loadMeetings();
    setInterval(loadMeetings, 5000);
  </script>
</body>
</html>
"""


async def page(_request: web.Request) -> web.Response:
    return web.Response(text=HTML, content_type="text/html")
