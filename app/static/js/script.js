
document.addEventListener("DOMContentLoaded", () => {

    const chatForm = document.getElementById("chatForm");
    const userInput = document.getElementById("userInput");
    const chatArea = document.getElementById("chatArea");

    const sendBtn = document.getElementById("sendBtn");
    const clearBtn = document.getElementById("clearBtn");
    const clearChatPanel = document.getElementById("clearChatPanel");

    const themeBtn = document.getElementById("themeBtn");
    const charCount = document.getElementById("charCount");

    const toast = document.getElementById("toast");
    const welcomeScreen = document.getElementById("welcomeScreen");

    let isSending = false;

    // SESSION MANAGEMENT

    let sessionId = sessionStorage.getItem("anvi_session_id");

    if (!sessionId) {
        sessionId = crypto.randomUUID();
        sessionStorage.setItem("anvi_session_id", sessionId);
    }


    // THEME MANAGEMENT

    const savedTheme = localStorage.getItem("anvi_theme") || "light";

    document.documentElement.setAttribute("data-theme", savedTheme);

    updateThemeIcon();

    themeBtn.addEventListener("click", () => {

        const currentTheme =
            document.documentElement.getAttribute("data-theme");

        const newTheme =
            currentTheme === "light" ? "dark" : "light";

        document.documentElement.setAttribute(
            "data-theme",
            newTheme
        );

        localStorage.setItem("anvi_theme", newTheme);

        updateThemeIcon();

        showToast(
            newTheme === "dark"
                ? "Dark mode activated 🌙"
                : "Light mode activated ☀️"
        );
    });


    function updateThemeIcon() {

        const isDark =
            document.documentElement.getAttribute("data-theme") === "dark";

        themeBtn.innerHTML = isDark
            ? "☀️ <span>Switch to light</span>"
            : "🌙 <span>Switch to dark</span>";
    }


    // INPUT MANAGEMENT

    userInput.addEventListener("input", () => {

        charCount.textContent =
            `${userInput.value.length}/4000`;

        // Automatic textarea height

        userInput.style.height = "auto";

        userInput.style.height =
            Math.min(userInput.scrollHeight, 150) + "px";
    });


    // SEND MESSAGE

    chatForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        if (isSending) return;

        const message = userInput.value.trim();

        if (!message) return;

        isSending = true;

        addMessage(message, "user");

        userInput.value = "";
        userInput.style.height = "auto";

        charCount.textContent = "0/4000";

        sendBtn.disabled = true;
        sendBtn.textContent = "...";

        const typingMessage = addTypingIndicator();

        try {

            const response = await fetch("/api/chat", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    message: message,
                    session_id: sessionId
                })

            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail || "Something went wrong."
                );
            }

            typingMessage.remove();

            addMessage(
                data.response || data.answer ||
                "I couldn't generate a response.",
                "assistant"
            );

        } catch (error) {

            typingMessage.remove();

            addMessage(
                "I'm sorry, Varnika! I couldn't connect to the server. Please check your internet connection, API key and server.",
                "assistant"
            );

            console.error("Anvi API error:", error);

            showToast("Something went wrong!");

        } finally {

            isSending = false;

            sendBtn.disabled = false;
            sendBtn.textContent = "➤";

            userInput.focus();
        }
    });


    // CREATE MESSAGE

    function addMessage(message, sender) {

        welcomeScreen?.classList.add("hidden");

        const wrapper = document.createElement("div");

        wrapper.className = `message ${sender}-message`;

        const avatar = document.createElement("div");

        avatar.className = "message-avatar";

        avatar.textContent =
            sender === "user" ? "V" : "A";

        const content = document.createElement("div");

        content.className = "message-content";

        const name = document.createElement("div");

        name.className = "message-name";

        name.textContent =
            sender === "user" ? "Varnika" : "Anvi";

        const text = document.createElement("div");

        text.className = "message-text";

        // Safe text rendering

        text.textContent = message;

        content.appendChild(name);
        content.appendChild(text);

        wrapper.appendChild(avatar);
        wrapper.appendChild(content);

        chatArea.appendChild(wrapper);

        chatArea.scrollTo({
            top: chatArea.scrollHeight,
            behavior: "smooth"
        });
    }


    // TYPING INDICATOR

    function addTypingIndicator() {

        welcomeScreen?.classList.add("hidden");

        const typing = document.createElement("div");

        typing.className =
            "message assistant-message typing-message";

        const avatar = document.createElement("div");

        avatar.className = "message-avatar";
        avatar.textContent = "A";

        const content = document.createElement("div");

        content.className = "message-content";

        const name = document.createElement("div");

        name.className = "message-name";
        name.textContent = "Anvi";

        const text = document.createElement("div");

        text.className = "message-text";

        const label = document.createElement("div");

        label.textContent = "Anvi is thinking";

        const dots = document.createElement("div");

        dots.className = "typing-dots";

        for (let i = 0; i < 3; i++) {

            const dot = document.createElement("span");

            dots.appendChild(dot);
        }

        text.appendChild(label);
        text.appendChild(dots);

        content.appendChild(name);
        content.appendChild(text);

        typing.appendChild(avatar);
        typing.appendChild(content);

        chatArea.appendChild(typing);

        chatArea.scrollTop = chatArea.scrollHeight;

        return typing;
    }


    // CLEAR CONVERSATION

    async function clearConversation() {

        if (isSending) {
            showToast("Please wait for Anvi to finish responding.");
            return;
        }

        try {

            const response = await fetch("/api/clear", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    session_id: sessionId
                })

            });

            if (!response.ok) {
                throw new Error("Could not clear conversation.");
            }

        } catch (error) {

            console.error("Clear conversation error:", error);

        }

        chatArea.innerHTML = "";

        if (welcomeScreen) {

            chatArea.appendChild(welcomeScreen);

            welcomeScreen.classList.remove("hidden");
        }

        userInput.value = "";
        userInput.style.height = "auto";

        charCount.textContent = "0/4000";

        showToast("Welcome back, Varnika! ✨");

        userInput.focus();
    }


    clearBtn.addEventListener(
        "click",
        clearConversation
    );

    clearChatPanel.addEventListener(
        "click",
        clearConversation
    );


    // INTERACTIVE SUGGESTIONS

    document.querySelectorAll(".suggestion").forEach(button => {

        button.addEventListener("click", () => {

            const prompt = button.dataset.prompt;

            if (prompt) {

                userInput.value = prompt;

                charCount.textContent =
                    `${prompt.length}/4000`;

                userInput.focus();

                userInput.dispatchEvent(
                    new Event("input")
                );
            }

        });

    });


    // TOAST NOTIFICATION

    function showToast(message) {

        if (!toast) return;

        toast.textContent = message;

        toast.classList.add("show");

        setTimeout(() => {

            toast.classList.remove("show");

        }, 2500);
    }


    // ENTER TO SEND

    userInput.addEventListener("keydown", event => {

        if (
            event.key === "Enter" &&
            !event.shiftKey
        ) {

            event.preventDefault();

            chatForm.requestSubmit();
        }

    });


    console.log("✨ Anvi AI interface initialized successfully!");

});
