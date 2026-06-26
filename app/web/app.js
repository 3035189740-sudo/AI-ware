const state = {
  inventory: [],
  report: null,
};

const statusLabels = {
  normal: "正常",
  attention: "关注",
  warning: "预警",
};

const qs = (selector) => document.querySelector(selector);
const qsa = (selector) => [...document.querySelectorAll(selector)];

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: options.body instanceof FormData ? {} : { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `请求失败：${response.status}`);
  }
  return response.json();
}

function setText(selector, value) {
  qs(selector).textContent = value;
}

function clearNode(node) {
  while (node.firstChild) {
    node.removeChild(node.firstChild);
  }
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function switchView(viewId) {
  qsa(".view").forEach((view) => view.classList.toggle("active", view.id === viewId));
  qsa(".nav-item").forEach((item) => item.classList.toggle("active", item.dataset.view === viewId));
}

function renderInventory() {
  const body = qs("#inventoryRows");
  clearNode(body);
  state.inventory.forEach((item) => {
    const row = document.createElement("tr");
    const nameCell = document.createElement("td");
    nameCell.appendChild(el("strong", "", item.product_name));
    row.append(
      nameCell,
      el("td", "", item.sku),
      el("td", "", `${item.quantity}${item.unit}`),
      el("td", "", `${item.safe_stock}${item.unit}`),
      el("td", "", item.location),
    );
    const statusCell = document.createElement("td");
    statusCell.appendChild(el("span", `badge ${item.status}`, statusLabels[item.status] || item.status));
    row.appendChild(statusCell);
    body.appendChild(row);
  });
  setText("#inventoryCount", `${state.inventory.length} 项`);
}

function renderReport() {
  const report = state.report;
  if (!report) return;
  setText("#metricInbound", `${report.inbound}`);
  setText("#metricOutbound", `${report.outbound}`);
  setText("#metricWarning", `${report.warning}`);
  setText("#metricTurnover", report.turnover_rate.toFixed(4));
  setText("#suggestionCount", `${report.purchase_suggestions.length} 条`);

  const list = qs("#suggestionList");
  clearNode(list);
  const suggestions = report.purchase_suggestions.length
    ? report.purchase_suggestions
    : [{ product_name: "暂无补货建议", recommend: 0, reason: "当前库存处于安全范围。" }];
  suggestions.forEach((item) => {
    const card = el("article", "stack-item");
    const title =
      item.recommend > 0 ? `${item.product_name} · 建议 ${item.recommend}件` : item.product_name;
    card.append(el("strong", "", title), el("p", "", item.reason));
    list.appendChild(card);
  });
}

async function refreshDashboard() {
  const [inventory, report] = await Promise.all([api("/api/inventory"), api("/api/report/daily")]);
  state.inventory = inventory.items;
  state.report = report;
  renderInventory();
  renderReport();
}

function appendMessage(role, text) {
  const node = document.createElement("div");
  node.className = `message ${role}`;
  node.textContent = text;
  qs("#chatLog").appendChild(node);
  qs("#chatLog").scrollTop = qs("#chatLog").scrollHeight;
}

async function handleChat(event) {
  event.preventDefault();
  const input = qs("#chatInput");
  const message = input.value.trim();
  if (!message) return;
  input.value = "";
  appendMessage("user", message);
  try {
    const result = await api("/api/chat", {
      method: "POST",
      body: JSON.stringify({ message }),
    });
    appendMessage("agent", result.answer);
  } catch (error) {
    appendMessage("agent", error.message);
  }
}

async function handlePurchase(event) {
  event.preventDefault();
  const productId = Number(qs("#purchaseProductId").value);
  qs("#purchaseResult").textContent = "计算中...";
  try {
    const result = await api("/api/purchase/recommend", {
      method: "POST",
      body: JSON.stringify({ product_id: productId }),
    });
    qs("#purchaseResult").textContent = [
      `商品：${result.product_name}`,
      `当前库存：${result.current_stock}`,
      `安全库存：${result.safe_stock}`,
      `预测需求：${result.predict_sales}`,
      `建议补货：${result.recommend}`,
      "",
      result.reason,
    ].join("\n");
  } catch (error) {
    qs("#purchaseResult").textContent = error.message;
  }
}

async function handleOperation(event) {
  event.preventDefault();
  const operationType = qs("#operationType").value;
  const productId = Number(qs("#operationProductId").value);
  const count = Number(qs("#operationCount").value);
  const note = qs("#operationNote").value.trim() || null;
  const endpoint = operationType === "adjust" ? "/api/inventory/adjust" : `/api/inventory/${operationType}`;
  const payload =
    operationType === "adjust"
      ? { product_id: productId, quantity: count, note }
      : { product_id: productId, count, note };

  setText("#operationStatus", "Submitting");
  qs("#operationResult").textContent = "提交中...";
  try {
    const result = await api(endpoint, {
      method: "POST",
      body: JSON.stringify(payload),
    });
    qs("#operationResult").textContent = `${result.message}\n状态：${statusLabels[result.product.status] || result.product.status}`;
    setText("#operationStatus", "Done");
    await refreshDashboard();
  } catch (error) {
    qs("#operationResult").textContent = error.message;
    setText("#operationStatus", "Failed");
  }
}

async function handleRag(event) {
  event.preventDefault();
  const question = qs("#ragInput").value.trim();
  if (!question) return;
  qs("#ragResult").textContent = "检索中...";
  try {
    const result = await api("/api/rag/chat", {
      method: "POST",
      body: JSON.stringify({ question }),
    });
    qs("#ragResult").textContent = `${result.answer}\n\n来源：${result.sources.join(", ") || "无"}`;
  } catch (error) {
    qs("#ragResult").textContent = error.message;
  }
}

async function handleUpload(event) {
  event.preventDefault();
  const file = qs("#knowledgeFile").files[0];
  if (!file) return;
  const formData = new FormData();
  formData.append("file", file);
  qs("#uploadStatus").textContent = "上传中...";
  try {
  const result = await api("/api/rag/upload", {
      method: "POST",
      body: formData,
    });
    qs("#uploadStatus").textContent = `上传成功，新增 ${result.chunks} 个片段。`;
  } catch (error) {
    qs("#uploadStatus").textContent = error.message;
  }
}

function bindEvents() {
  qsa(".nav-item").forEach((button) => {
    button.addEventListener("click", () => switchView(button.dataset.view));
  });
  qs("#refreshBtn").addEventListener("click", refreshDashboard);
  qs("#chatForm").addEventListener("submit", handleChat);
  qs("#operationForm").addEventListener("submit", handleOperation);
  qs("#purchaseForm").addEventListener("submit", handlePurchase);
  qs("#ragForm").addEventListener("submit", handleRag);
  qs("#uploadForm").addEventListener("submit", handleUpload);
}

bindEvents();
refreshDashboard()
  .then(() => setText("#serviceStatus", "在线"))
  .catch((error) => {
    setText("#serviceStatus", "连接异常");
    const body = qs("#inventoryRows");
    clearNode(body);
    const row = document.createElement("tr");
    const cell = el("td", "", error.message);
    cell.colSpan = 6;
    row.appendChild(cell);
    body.appendChild(row);
  });
