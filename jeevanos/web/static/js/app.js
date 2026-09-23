// JeevanOS Dashboard Client Logic

let activeScenario = 'flagship';
let currentResult = null;
let currentLanguage = 'kn';
let isLowBandwidth = false;
let allTasks = [];

document.addEventListener('DOMContentLoaded', () => {
  // Initialize Mermaid with dark theme
  mermaid.initialize({
    startOnLoad: false,
    theme: 'dark',
    themeVariables: {
      primaryColor: '#2563EB',
      primaryTextColor: '#F1F5F9',
      primaryBorderColor: '#3B82F6',
      lineColor: '#60A5FA',
      secondaryColor: '#10B981',
      tertiaryColor: '#1E293B',
    }
  });

  // Load flagship scenario by default
  loadScenario('flagship');
});

// Switch language handler
function switchLanguage() {
  currentLanguage = document.getElementById('langSelect').value;
  const langBadge = document.getElementById('languageBadge');
  if (langBadge) {
    langBadge.innerText = `Language: ${currentLanguage.toUpperCase()}`;
  }
}

// Low-bandwidth toggle
function toggleLowBandwidth() {
  isLowBandwidth = document.getElementById('lowBandwidthToggle').checked;
}

// Pre-load scenario into input box
async function loadScenario(scenarioKey) {
  activeScenario = scenarioKey;

  // Update button active states
  document.querySelectorAll('.scenario-chip').forEach(btn => {
    btn.classList.remove('active');
  });
  event?.target?.classList.add('active');

  try {
    const res = await fetch('/api/scenarios');
    const scenarios = await res.json();
    const sc = scenarios[scenarioKey];
    if (sc) {
      document.getElementById('userPrompt').value = sc.user_message;
      if (sc.language) {
        document.getElementById('langSelect').value = sc.language;
        switchLanguage();
      }
      // Auto-run pipeline for smooth experience
      runPipeline();
    }
  } catch (err) {
    console.error('Failed to load scenario:', err);
  }
}

// Simulated Voice Input
function simulateVoiceInput() {
  const btn = document.getElementById('voiceBtnLabel');
  btn.innerText = 'Listening...';
  setTimeout(() => {
    btn.innerText = 'Voice';
    document.getElementById('userPrompt').value = 'My mother needs urgent treatment at Victoria Hospital and my college fee is due. We cannot afford private care.';
    runPipeline();
  }, 1200);
}

// Execute Multi-Agent Pipeline
async function runPipeline() {
  const message = document.getElementById('userPrompt').value.trim();
  if (!message) return;

  const loading = document.getElementById('loadingIndicator');
  const submitBtn = document.getElementById('submitBtn');

  loading.classList.remove('hidden');
  submitBtn.disabled = true;

  try {
    const response = await fetch('/api/orchestrate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: message,
        language: currentLanguage,
        low_bandwidth: isLowBandwidth,
        user_id: 'citizen_001',
      })
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }

    currentResult = await response.json();
    renderResults(currentResult);

  } catch (err) {
    alert(`Error executing multi-agent pipeline: ${err.message}`);
    console.error(err);
  } finally {
    loading.classList.add('hidden');
    submitBtn.disabled = false;
  }
}

// Render Results onto Dashboard
function renderResults(data) {
  // 1. Render Mermaid Visual DAG
  renderMermaidDiagram(data.visual_trace_mermaid);

  // 2. Render Timeline Steps
  renderTimeline(data.dag_plan.tiers, data.agent_responses);

  // 3. Render Why Did JeevanOS Do This? Trace
  renderWhyTrace(data.why_trace);

  // 4. Render Scorecard
  renderScorecard(data.master_scorecard);

  // 5. Render Life Admin Tasks
  const lifeAdminResp = data.agent_responses['life_admin'];
  allTasks = (lifeAdminResp && lifeAdminResp.tasks) ? lifeAdminResp.tasks : [];
  renderTasks(allTasks);

  // 6. Render Accessibility & Vernacular Translation
  renderAccessibility(data.agent_responses['accessibility']);

  // Refresh icons
  if (window.lucide) {
    lucide.createIcons();
  }
}

// Render Mermaid Diagram
async function renderMermaidDiagram(graphCode) {
  const container = document.getElementById('mermaidContainer');
  if (!container || !graphCode) return;

  try {
    const id = 'mermaidSvg_' + Date.now();
    const { svg } = await mermaid.render(id, graphCode);
    container.innerHTML = svg;
  } catch (e) {
    console.warn('Mermaid render fallback:', e);
    container.innerHTML = `<pre style="font-size:0.75rem; color:#94A3B8; text-align:left;">${graphCode}</pre>`;
  }
}

// Render Timeline
function renderTimeline(tiers, agentResponses) {
  const timeline = document.getElementById('agentTraceTimeline');
  timeline.innerHTML = '';

  tiers.forEach((tierAgents, idx) => {
    tierAgents.forEach(agentName => {
      const resp = agentResponses[agentName];
      if (!resp) return;

      const iconMap = {
        healthcare: '🏥',
        education: '🎓',
        finance: '💰',
        government: '🏛️',
        life_admin: '📋',
        accessibility: '♿',
      };

      const step = document.createElement('div');
      step.className = 'trace-step';
      step.innerHTML = `
        <div class="trace-step-icon">${iconMap[agentName] || '🤖'}</div>
        <div class="trace-step-content">
          <div class="trace-step-header">
            <span class="trace-agent-name">${agentName.toUpperCase()} AGENT</span>
            <span class="trace-tier-tag">Tier ${idx + 1} &bull; ${tierAgents.length > 1 ? 'PARALLEL' : 'SEQUENTIAL'}</span>
          </div>
          <div class="trace-step-desc">${resp.summary}</div>
        </div>
      `;
      timeline.appendChild(step);
    });
  });
}

// Render Why Trace
function renderWhyTrace(whyList) {
  const list = document.getElementById('whyTraceList');
  list.innerHTML = '';
  (whyList || []).slice(0, 8).forEach(item => {
    const li = document.createElement('li');
    li.innerText = item;
    list.appendChild(li);
  });
}

// Render Scorecard
function renderScorecard(sc) {
  if (!sc) return;

  document.getElementById('scoreRelevance').innerText = `${sc.relevance}%`;
  document.getElementById('barRelevance').style.width = `${sc.relevance}%`;

  document.getElementById('scoreEvidence').innerText = `${sc.evidence}%`;
  document.getElementById('barEvidence').style.width = `${sc.evidence}%`;

  document.getElementById('scoreConfidence').innerText = `${sc.confidence}%`;
  document.getElementById('barConfidence').style.width = `${sc.confidence}%`;

  document.getElementById('scoreCompleteness').innerText = `${sc.completeness}%`;
  document.getElementById('barCompleteness').style.width = `${sc.completeness}%`;

  document.getElementById('overallConfidenceBadge').innerText = `Confidence: ${sc.confidence}%`;
  document.getElementById('urgencyTag').innerHTML = `<i data-lucide="clock" class="micro-icon"></i> Urgency: ${sc.urgency}`;
  document.getElementById('riskTag').innerHTML = `<i data-lucide="shield-check" class="micro-icon"></i> Risk: ${sc.risk}`;
}

// Render Life Admin Tasks
function renderTasks(tasks) {
  const container = document.getElementById('taskList');
  container.innerHTML = '';

  document.getElementById('taskPhaseCount').innerText = `${tasks.length} Tasks Scheduled`;

  if (!tasks || tasks.length === 0) {
    container.innerHTML = '<div style="color:#64748B; padding:12px;">No active tasks generated.</div>';
    return;
  }

  tasks.forEach(task => {
    const isBlocked = task.status === 'BLOCKED';
    const depText = (task.depends_on && task.depends_on.length > 0)
      ? `Blocked by: ${task.depends_on.join(', ')}`
      : 'Ready to proceed';

    const card = document.createElement('div');
    card.className = 'task-item';
    card.innerHTML = `
      <div class="task-item-header">
        <span class="task-phase-badge ${(task.phase || '').toLowerCase()}">${task.phase}</span>
        <span style="font-size:0.75rem; color:#64748B;">Due: ${task.deadline || 'This week'}</span>
      </div>
      <div class="task-title">${task.title}</div>
      <div class="task-desc">${task.description}</div>
      <div class="task-meta">
        <span class="${isBlocked ? 'task-dep' : ''}">
          <i data-lucide="${isBlocked ? 'lock' : 'check-circle'}" class="micro-icon"></i> ${depText}
        </span>
        ${task.human_approval_required ? `
          <button class="task-btn action-btn" onclick="openConsentModal('${task.task_id}', '${task.title}')">
            <i data-lucide="shield" class="micro-icon"></i> Authorize Submission
          </button>
        ` : `
          <button class="task-btn" onclick="markTaskDone('${task.task_id}')">
            <i data-lucide="check" class="micro-icon"></i> Mark Done
          </button>
        `}
      </div>
    `;
    container.appendChild(card);
  });
}

// Filter tasks by phase
function filterTasks(phase) {
  document.querySelectorAll('.task-tab').forEach(b => b.classList.remove('active'));
  event?.target?.classList.add('active');

  if (phase === 'ALL') {
    renderTasks(allTasks);
  } else {
    const filtered = allTasks.filter(t => t.phase === phase);
    renderTasks(filtered);
  }
}

// Render Accessibility View
function renderAccessibility(acc) {
  if (!acc) return;

  const vernBox = document.getElementById('vernacularBox');
  const findings = acc.findings || [];
  vernBox.innerHTML = findings.map(f => `<p style="margin-bottom:8px;">${f}</p>`).join('');

  const smsText = document.getElementById('smsPayloadText');
  if (acc.summary) {
    smsText.innerText = acc.summary;
  }
}

// Audio Playback Simulation
function toggleAudioPlayback() {
  const btn = document.getElementById('audioPlayBtn');
  btn.classList.add('btn-primary');
  btn.innerHTML = '<i data-lucide="volume-x"></i> <span>Playing Vernacular Audio...</span>';
  lucide.createIcons();

  setTimeout(() => {
    btn.classList.remove('btn-primary');
    btn.innerHTML = '<i data-lucide="volume-2"></i> <span>Play Vernacular Audio Guide</span>';
    lucide.createIcons();
    alert('Audio playback simulation complete. Synthesized in high-fidelity Wavenet voice.');
  }, 2500);
}

// Consent Modal
let pendingConsentActionId = null;

function openConsentModal(actionId, actionTitle) {
  pendingConsentActionId = actionId;
  const modal = document.getElementById('consentModal');
  const body = document.getElementById('consentModalBody');
  body.innerText = `You are about to approve: "${actionTitle}". Under JeevanOS Section 10 Trust rules, this action requires your explicit legal consent before transmission to external government servers.`;
  modal.classList.remove('hidden');
}

async function closeConsentModal(approved) {
  const modal = document.getElementById('consentModal');
  modal.classList.add('hidden');

  if (pendingConsentActionId) {
    try {
      const res = await fetch('/api/action/consent', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action_id: pendingConsentActionId, approved: approved })
      });
      const data = await res.json();
      alert(`Human Consent: ${data.status} for ${data.action_id}. Logged to immutable audit trail.`);
    } catch (e) {
      console.error(e);
    }
    pendingConsentActionId = null;
  }
}

function markTaskDone(taskId) {
  alert(`Task ${taskId} marked completed! Proactive monitor will check for dependent tasks to unblock.`);
}
