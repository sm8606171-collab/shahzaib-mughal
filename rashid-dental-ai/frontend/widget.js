(function () {
  const CONFIG = window.RDC_CHAT_CONFIG || {};
  const BACKEND_URL = CONFIG.backendUrl || "http://localhost:8000";

  let sessionId = null; // kept only in memory for this browser tab (see LIMITATIONS.md)

  // ---------- Build DOM ----------
  const bubble = document.createElement("div");
  bubble.id = "rdc-chat-bubble";
  bubble.innerText = "🦷";
  document.body.appendChild(bubble);

  const win = document.createElement("div");
  win.id = "rdc-chat-window";
  win.innerHTML = `
    <div id="rdc-chat-header">
      <div>Rashid Dental Clinic<br><small>AI Assistant — not a real dentist</small></div>
      <div id="rdc-chat-close">&times;</div>
    </div>
    <div id="rdc-chat-messages"></div>
    <div class="rdc-suggestions" id="rdc-suggestions"></div>
    <div id="rdc-chat-inputbar">
      <input id="rdc-chat-input" type="text" maxlength="1000" placeholder="Type your question..." />
      <button id="rdc-chat-send">Send</button>
    </div>
  `;
  document.body.appendChild(win);

  const messagesEl = win.querySelector("#rdc-chat-messages");
  const suggestionsEl = win.querySelector("#rdc-suggestions");
  const inputEl = win.querySelector("#rdc-chat-input");
  const sendBtn = win.querySelector("#rdc-chat-send");
  const closeBtn = win.querySelector("#rdc-chat-close");

  bubble.addEventListener("click", () => {
    win.classList.toggle("open");
    if (win.classList.contains("open") && messagesEl.children.length === 0) {
      addBotMessage(
        "Hi! I'm the Rashid Dental Clinic AI assistant. I can share clinic info, services, hours, and help you request an appointment. How can I help?",
        [],
        ["What services do you offer?", "What are your opening hours?", "I want to book an appointment"]
      );
    }
  });
  closeBtn.addEventListener("click", () => win.classList.remove("open"));

  function scrollToBottom() {
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function addUserMessage(text) {
    const div = document.createElement("div");
    div.className = "rdc-msg user";
    div.innerHTML = `<div class="rdc-bubble"></div>`;
    div.querySelector(".rdc-bubble").innerText = text;
    messagesEl.appendChild(div);
    scrollToBottom();
  }

  function addBotMessage(text, sources, suggestions) {
    const div = document.createElement("div");
    div.className = "rdc-msg bot";
    const bubbleDiv = document.createElement("div");
    bubbleDiv.className = "rdc-bubble";
    bubbleDiv.innerText = text;
    div.appendChild(bubbleDiv);

    if (sources && sources.length) {
      const src = document.createElement("div");
      src.className = "rdc-sources";
      src.innerText = "Source: " + sources.map((s) => `${s.file} — ${s.heading}`).join(", ");
      div.appendChild(src);
    }
    messagesEl.appendChild(div);
    scrollToBottom();
    renderSuggestions(suggestions || []);
  }

  function renderSuggestions(list) {
    suggestionsEl.innerHTML = "";
    list.forEach((q) => {
      const chip = document.createElement("div");
      chip.className = "rdc-suggestion-chip";
      chip.innerText = q;
      chip.addEventListener("click", () => {
        inputEl.value = q;
        sendMessage();
      });
      suggestionsEl.appendChild(chip);
    });
  }

  async function sendMessage() {
    const text = inputEl.value.trim();
    if (!text) return;
    inputEl.value = "";
    sendBtn.disabled = true;
    addUserMessage(text);

    // Simple client-side trigger: if user clearly wants to book, show the form.
    if (/\bbook|appointment|schedule\b/i.test(text) && !/\bstatus\b/i.test(text)) {
      addBotMessage(
        "I'd be happy to help you request an appointment. Please fill in the short form below.",
        [],
        []
      );
      showAppointmentForm();
      sendBtn.disabled = false;
      return;
    }

    try {
      const res = await fetch(`${BACKEND_URL}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId, message: text }),
      });
      if (!res.ok) throw new Error("Request failed");
      const data = await res.json();
      sessionId = data.session_id;
      addBotMessage(data.reply, data.sources, data.suggested_questions);

      if (data.is_emergency || data.handoff_offered) {
        renderSuggestions(["Talk to clinic staff", "What are your opening hours?"]);
      }
    } catch (err) {
      addBotMessage(
        "Sorry, I couldn't reach the clinic assistant service right now. Please try again shortly or call the clinic directly.",
        [],
        []
      );
    } finally {
      sendBtn.disabled = false;
    }
  }

  sendBtn.addEventListener("click", sendMessage);
  inputEl.addEventListener("keydown", (e) => {
    if (e.key === "Enter") sendMessage();
  });

  // ---------- Appointment form ----------
  function showAppointmentForm() {
    const div = document.createElement("div");
    div.className = "rdc-msg bot";
    div.innerHTML = `
      <div class="rdc-bubble" style="width:100%;">
        <form id="rdc-appt-form" style="display:flex;flex-direction:column;gap:6px;">
          <input required name="patient_name" placeholder="Full name" style="padding:6px;border-radius:6px;border:1px solid #ccc;" />
          <input required name="phone_number" placeholder="Phone number" style="padding:6px;border-radius:6px;border:1px solid #ccc;" />
          <input name="service_requested" placeholder="Service (e.g. check-up)" style="padding:6px;border-radius:6px;border:1px solid #ccc;" />
          <input name="preferred_date" placeholder="Preferred date (e.g. 2026-07-20)" style="padding:6px;border-radius:6px;border:1px solid #ccc;" />
          <input name="preferred_time" placeholder="Preferred time (e.g. afternoon)" style="padding:6px;border-radius:6px;border:1px solid #ccc;" />
          <button type="submit" style="background:#0f3d5c;color:white;border:none;border-radius:6px;padding:6px;">Submit request</button>
        </form>
      </div>`;
    messagesEl.appendChild(div);
    scrollToBottom();

    div.querySelector("#rdc-appt-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const form = e.target;
      const payload = {
        session_id: sessionId,
        patient_name: form.patient_name.value.trim(),
        phone_number: form.phone_number.value.trim(),
        service_requested: form.service_requested.value.trim() || null,
        preferred_date: form.preferred_date.value.trim() || null,
        preferred_time: form.preferred_time.value.trim() || null,
      };
      form.querySelector("button").disabled = true;

      try {
        const res = await fetch(`${BACKEND_URL}/appointments`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || "Failed");
        sessionId = sessionId || payload.session_id;
        addBotMessage(data.message, [], DEFAULT_SUGGESTIONS());
      } catch (err) {
        addBotMessage(
          "I couldn't submit that request — please check the details and try again, or call the clinic directly.",
          [],
          []
        );
      }
    });
  }

  function DEFAULT_SUGGESTIONS() {
    return ["What are your opening hours?", "Where is the clinic located?"];
  }
})();
