document.addEventListener("DOMContentLoaded", () => {
  const chatForm = document.getElementById("chatForm");
  const userInput = document.getElementById("userInput");
  const chatArea = document.getElementById("chatArea");
  const sendBtn = document.getElementById("sendBtn");
  const clearBtn = document.getElementById("clearBtn");
  const newChatBtn = document.getElementById("newChatBtn");
  const clearAllBtn = document.getElementById("clearAllBtn");
  const themeBtn = document.getElementById("themeBtn");
  const charCount = document.getElementById("charCount");
  const toast = document.getElementById("toast");
  const welcomeScreen = document.getElementById("welcomeScreen");
  const conversationList = document.getElementById("conversationList");
  const mobileMenuBtn = document.getElementById("mobileMenuBtn");
  const sidebar = document.getElementById("sidebar");
  const sidebarOverlay = document.getElementById("sidebarOverlay");
  const chatTitle = document.getElementById("chatTitle");

  let isSending = false;
  let currentConversationId = localStorage.getItem("anvi_current_conversation") || null;

  // --- THEME ---
  const savedTheme = localStorage.getItem("anvi_theme") || "light";
  document.documentElement.setAttribute("data-theme", savedTheme);
  updateThemeIcon();
  themeBtn?.addEventListener("click", () => {
    const cur = document.documentElement.getAttribute("data-theme");
    const next = cur === "light" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem("anvi_theme", next);
    updateThemeIcon();
    showToast(next === "dark" ? "Dark mode activated" : "Light mode activated");
  });
  function updateThemeIcon() {
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    if (themeBtn) themeBtn.innerHTML = isDark ? "☀️ <span>Switch to light</span>" : "🌙 <span>Switch to dark</span>";
  }

  // --- MOBILE SIDEBAR + OVERLAY ---
  function openSidebar() {
    sidebar?.classList.add("mobile-open");
    sidebarOverlay?.classList.add("show");
  }
  function closeSidebar() {
    sidebar?.classList.remove("mobile-open");
    sidebarOverlay?.classList.remove("show");
  }
  mobileMenuBtn?.addEventListener("click", openSidebar);
  sidebarOverlay?.addEventListener("click", closeSidebar);

  // --- INPUT ---
  userInput.addEventListener("input", () => {
    charCount.textContent = `${userInput.value.length}/4000`;
    userInput.style.height = "auto";
    userInput.style.height = Math.min(userInput.scrollHeight, 150) + "px";
  });
  userInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); chatForm.requestSubmit(); }
  });

  // --- SUGGESTIONS ---
  document.querySelectorAll(".suggestion").forEach(btn => {
    btn.addEventListener("click", () => {
      const prompt = btn.dataset.prompt;
      if (!prompt) return;
      userInput.value = prompt;
      charCount.textContent = `${prompt.length}/4000`;
      userInput.focus();
      userInput.dispatchEvent(new Event("input"));
    });
  });

  // --- CONVERSATIONS ---
  async function loadConversations() {
    try {
      const res = await fetch("/api/conversations");
      const data = await res.json();
      renderConversationList(data.conversations || []);
    } catch {}
  }
  function escapeHtml(s) { const d = document.createElement("div"); d.textContent = s; return d.innerHTML; }
  function renderConversationList(convs) {
    if (!conversationList) return;
    conversationList.innerHTML = "";
    if (!convs.length) {
      conversationList.innerHTML = `<p class="empty-history">No conversations yet</p>`;
      return;
    }
    convs.forEach(c => {
      const item = document.createElement("div");
      item.className = "conversation-item" + (c.id === currentConversationId ? " active" : "");
      item.innerHTML = `<button type="button" class="conversation-open" title="${escapeHtml(c.title)}">${escapeHtml(c.title)}</button>
        <div class="conversation-menu">
          <button type="button" class="rename-btn" title="Rename">✎</button>
          <button type="button" class="delete-btn" title="Delete">🗑</button>
        </div>`;
      item.querySelector(".conversation-open").addEventListener("click", () => openConversation(c.id, c.title));
      item.querySelector(".rename-btn").addEventListener("click", async () => {
        const title = prompt("Rename conversation:", c.title);
        if (!title) return;
        await fetch(`/api/conversations/${c.id}`, { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ title }) });
        loadConversations();
      });
      item.querySelector(".delete-btn").addEventListener("click", async () => {
        if (!confirm("Delete this conversation?")) return;
        await fetch(`/api/conversations/${c.id}`, { method: "DELETE" });
        if (c.id === currentConversationId) { currentConversationId = null; localStorage.removeItem("anvi_current_conversation"); resetChatUI(); }
        loadConversations();
      });
      conversationList.appendChild(item);
    });
  }

  async function openConversation(id, title) {
    currentConversationId = id;
    localStorage.setItem("anvi_current_conversation", id);
    if (chatTitle) chatTitle.textContent = title || "Anvi Assistant";
    try {
      const res = await fetch(`/api/conversations/${id}`);
      const data = await res.json();
      chatArea.innerHTML = "";
      if (welcomeScreen) chatArea.appendChild(welcomeScreen);
      welcomeScreen?.classList.add("hidden");
      (data.messages || []).forEach(m => addMessage(m.content, m.role === "user" ? "user" : "assistant", m.created_at));
      closeSidebar();
      loadConversations();
    } catch { showToast("Could not load conversation"); }
  }

  function resetChatUI() {
    chatArea.innerHTML = "";
    if (welcomeScreen) { chatArea.appendChild(welcomeScreen); welcomeScreen.classList.remove("hidden"); }
    if (chatTitle) chatTitle.textContent = "Anvi Assistant";
    userInput.value = ""; userInput.style.height = "auto"; charCount.textContent = "0/4000"; userInput.focus();
  }

  function startNewChatUI() {
    currentConversationId = null;
    localStorage.removeItem("anvi_current_conversation");
    resetChatUI();
    loadConversations();
  }

  newChatBtn?.addEventListener("click", async () => {
    if (isSending) return;
    try {
      const res = await fetch("/api/conversations", { method: "POST" });
      const data = await res.json();
      currentConversationId = data.conversation_id;
      localStorage.setItem("anvi_current_conversation", currentConversationId);
    } catch {}
    resetChatUI();
    loadConversations();
    closeSidebar();
  });

  // --- SEND ---
  chatForm.addEventListener("submit", (e) => {
    e.preventDefault();
    if (isSending) return;
    const message = userInput.value.trim();
    if (!message) return;
    addMessage(message, "user");
    userInput.value = ""; userInput.style.height = "auto"; charCount.textContent = "0/4000";
    deliverMessage(message, crypto.randomUUID());
  });

  async function deliverMessage(message, requestId) {
    isSending = true; sendBtn.disabled = true; sendBtn.textContent = "...";
    const typing = addTypingIndicator();
    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json", "Idempotency-Key": requestId },
        body: JSON.stringify({ message, conversation_id: currentConversationId, request_id: requestId }),
      });
      let data = {};
      try { data = await res.json(); } catch {}
      if (!res.ok) throw new Error(data.detail || "Something went wrong.");
      typing.remove();
      currentConversationId = data.conversation_id;
      localStorage.setItem("anvi_current_conversation", currentConversationId);
      addMessage(data.response || "I couldn't generate a response.", "assistant");
      loadConversations();
    } catch (err) {
      typing.remove();
      const bubble = addMessage("Sorry, I couldn't connect. Please check your connection and try again.", "assistant", undefined, undefined, false);
      attachRetryButton(bubble, () => retryMessage(message, requestId));
      console.error(err); showToast("Something went wrong!");
    } finally {
      isSending = false; sendBtn.disabled = false; sendBtn.textContent = "➤"; userInput.focus();
    }
  }

  function retryMessage(message, requestId) {
    if (isSending) { showToast("Please wait..."); return; }
    chatArea.querySelectorAll(".message[data-failed='true']").forEach(n => n.remove());
    deliverMessage(message, requestId);
  }

  // --- MESSAGES ---
  function addMessage(message, sender, timestamp, messageId, allowRegenerate = true) {
    welcomeScreen?.classList.add("hidden");
    const wrapper = document.createElement("div");
    wrapper.className = `message ${sender}-message`;
    wrapper.dataset.messageId = messageId || crypto.randomUUID();
    const avatar = document.createElement("div");
    avatar.className = "message-avatar"; avatar.textContent = sender === "user" ? "V" : "A";
    const content = document.createElement("div"); content.className = "message-content";
    const name = document.createElement("div"); name.className = "message-name";
    name.textContent = sender === "user" ? "Varnika" : "Anvi";
    const text = document.createElement("div"); text.className = "message-text"; text.textContent = message;
    const time = document.createElement("div"); time.className = "message-time";
    time.textContent = new Date(timestamp || Date.now()).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    content.append(name, text, time);
    if (sender === "assistant" && allowRegenerate) {
      const controls = document.createElement("div"); controls.className = "message-controls";
      const copyBtn = document.createElement("button"); copyBtn.type = "button"; copyBtn.className = "message-action"; copyBtn.textContent = "Copy";
      copyBtn.onclick = async () => { await navigator.clipboard.writeText(message); showToast("Copied!"); };
      const regenBtn = document.createElement("button"); regenBtn.type = "button"; regenBtn.className = "message-action"; regenBtn.textContent = "Regenerate";
      regenBtn.onclick = async () => { await regenerateLast(); };
      controls.append(copyBtn, regenBtn); content.appendChild(controls);
    }
    wrapper.append(avatar, content);
    chatArea.appendChild(wrapper);
    chatArea.scrollTo({ top: chatArea.scrollHeight, behavior: "smooth" });
    return wrapper;
  }

  async function regenerateLast() {
    if (!currentConversationId || isSending) return;
    isSending = true;
    const typing = addTypingIndicator();
    try {
      const res = await fetch(`/api/conversations/${currentConversationId}/regenerate`, { method: "POST" });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Failed");
      typing.remove();
      const bubbles = chatArea.querySelectorAll(".message.assistant-message");
      bubbles[bubbles.length - 1]?.remove();
      addMessage(data.response, "assistant");
    } catch { typing.remove(); showToast("Could not regenerate"); } finally { isSending = false; }
  }

  function attachRetryButton(el, onRetry) {
    el.dataset.failed = "true";
    const btn = document.createElement("button");
    btn.type = "button"; btn.className = "retry-btn"; btn.textContent = "↻ Retry";
    btn.addEventListener("click", onRetry);
    el.querySelector(".message-content")?.appendChild(btn);
  }

  function addTypingIndicator() {
    welcomeScreen?.classList.add("hidden");
    const typing = document.createElement("div");
    typing.className = "message assistant-message typing-message";
    typing.innerHTML = `<div class="message-avatar">A</div><div class="message-content"><div class="message-name">Anvi</div><div class="message-text"><div>Anvi is thinking</div><div class="typing-dots"><span></span><span></span><span></span></div></div></div>`;
    chatArea.appendChild(typing); chatArea.scrollTop = chatArea.scrollHeight;
    return typing;
  }

  // --- CLEAR ---
  async function clearCurrent() {
    if (isSending) { showToast("Please wait..."); return; }
    try {
      if (currentConversationId) await fetch("/api/clear", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ conversation_id: currentConversationId }) });
    } catch {}
    currentConversationId = null; localStorage.removeItem("anvi_current_conversation");
    resetChatUI(); loadConversations(); showToast("New conversation started");
  }
  clearBtn?.addEventListener("click", clearCurrent);

  clearAllBtn?.addEventListener("click", async () => {
    if (isSending) return;
    if (!confirm("Delete ALL conversations? This cannot be undone.")) return;
    await fetch("/api/clear", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({}) });
    currentConversationId = null; localStorage.removeItem("anvi_current_conversation");
    resetChatUI(); loadConversations(); showToast("All conversations cleared");
  });

  function showToast(msg) {
    if (!toast) return;
    toast.textContent = msg; toast.classList.add("show");
    setTimeout(() => toast.classList.remove("show"), 2500);
  }

  loadConversations();
  if (currentConversationId) openConversation(currentConversationId, "Anvi Assistant");
  console.log("Anvi AI initialized");
});