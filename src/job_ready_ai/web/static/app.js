const $ = (selector) => document.querySelector(selector);

const output = $("#output");
const runLabel = $("#runLabel");

async function requestJson(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(error.detail || "Request failed");
  }
  return response.json();
}

function item(title, detail, state = "") {
  const node = document.createElement("div");
  node.className = `item ${state}`;
  node.innerHTML = `<strong>${title}</strong><span>${detail}</span>`;
  return node;
}

async function loadStatus() {
  const status = await requestJson("/api/status");
  $("#activeProvider").textContent = `Active: ${status.activeProvider}`;
  $("#liveMode").textContent = status.liveCallsEnabled ? "Live calls" : "Safe mode";

  const providers = $("#providers");
  providers.innerHTML = "";
  status.providers.forEach((provider) => {
    providers.appendChild(
      item(
        provider.name,
        provider.configured ? `${provider.keyCount} key source(s)` : "No key configured",
        provider.configured ? "good" : "warn",
      ),
    );
  });

  const agents = $("#agents");
  agents.innerHTML = "";
  status.agents.forEach((agent, index) => {
    agents.appendChild(item(`${index + 1}. ${agent.role}`, agent.name));
  });
}

async function loadRuns() {
  const payload = await requestJson("/api/runs");
  const runs = $("#runs");
  runs.innerHTML = "";
  if (!payload.runs.length) {
    runs.appendChild(item("No runs", "Completed runs will appear here.", "warn"));
    return;
  }

  payload.runs.forEach((run) => {
    const button = document.createElement("button");
    button.className = "run-button";
    button.textContent = `#${run.id} ${run.objective.slice(0, 80)}`;
    button.addEventListener("click", async () => {
      const detail = await requestJson(`/api/runs/${run.id}`);
      runLabel.textContent = `Run #${detail.id}`;
      output.textContent = detail.final_answer;
    });
    runs.appendChild(button);
  });
}

$("#taskForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const objective = $("#objective").value.trim();
  if (!objective) return;

  output.textContent = "Agents are working...";
  runLabel.textContent = "Running";
  try {
    const payload = await requestJson("/api/runs", {
      method: "POST",
      body: JSON.stringify({ objective }),
    });
    runLabel.textContent = `Run #${payload.runId}`;
    output.textContent = payload.finalAnswer;
    await loadRuns();
  } catch (error) {
    runLabel.textContent = "Error";
    output.textContent = error.message;
  }
});

$("#memoryForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const query = $("#memoryQuery").value.trim();
  if (!query) return;

  const memoryHits = $("#memoryHits");
  memoryHits.innerHTML = "";
  try {
    const payload = await requestJson("/api/memory/search", {
      method: "POST",
      body: JSON.stringify({ query, limit: 5 }),
    });
    if (!payload.hits.length) {
      memoryHits.appendChild(item("No memory yet", "Run the agents to create recall.", "warn"));
      return;
    }
    payload.hits.forEach((hit) => {
      memoryHits.appendChild(
        item(`${hit.agentName} - ${hit.score.toFixed(2)}`, hit.content.slice(0, 180)),
      );
    });
  } catch (error) {
    memoryHits.appendChild(item("Search failed", error.message, "warn"));
  }
});

$("#refreshRuns").addEventListener("click", loadRuns);

loadStatus();
loadRuns();

