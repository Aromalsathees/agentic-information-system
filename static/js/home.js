

const chatForm = document.getElementById("chatForm");
const userInput = document.getElementById("userInput");
const chatMessages = document.getElementById("chatMessages");
const jobsSection = document.getElementById("jobsSection");
const jobsContainer = document.getElementById("jobsContainer");
const jobCount = document.getElementById("jobCount");
const sendBtn = document.getElementById("sendBtn");

let activeStreamController = null;

function isJobSearchMessage(message) {
    const pattern = /\b(job|jobs|vacancy|vacancies|opening|openings|hiring|intern|internship|fresher|freshers|developer|engineer|analyst|scientist|designer|tester|testing|devops|python|django|react|java|javascript|node|frontend|backend|full\s*stack|infopark|technopark|kochi|trivandrum|thiruvananthapuram|calicut|kozhikode|thrissur|kollam|bangalore|bengaluru|chennai|hyderabad|coimbatore)\b/i;
    return pattern.test(message);
}

function getReplyText(reply) {
    if (typeof reply === "string") {
        return reply;
    }

    if (Array.isArray(reply)) {
        return reply.map(item => {
            if (typeof item === "string") return item;
            if (item && item.type === "text") return item.text || "";
            return "";
        }).filter(Boolean).join("\n\n");
    }

    if (reply && typeof reply === "object") {
        if (typeof reply.text === "string") return reply.text;
        if (typeof reply.content === "string") return reply.content;
        if (Array.isArray(reply.content)) return getReplyText(reply.content);
    }

    return "I'm ready to help you!";
}

function renderMarkdown(text) {
    if (typeof marked === "undefined" || typeof DOMPurify === "undefined") {
        return null;
    }

    const html = marked.parse(text || "");
    return DOMPurify.sanitize(html, {
        USE_PROFILES: { html: true }
    });
}

function addMessage(message, sender) {
    const div = document.createElement("div");
    div.className = sender === "user"
        ? "message user-message"
        : "message bot-message";

    if (sender === "bot") {
        const label = document.createElement("div");
        label.className = "chat-label";
        label.textContent = "TECHOLAS AI";
        div.appendChild(label);
    }

    const content = document.createElement("div");

    if (sender === "bot") {
        content.className = "markdown-content";
        const html = renderMarkdown(message);

        if (html !== null) {
            content.innerHTML = html;
        } else {
            content.textContent = message;
        }
    } else {
        content.textContent = message;
    }

    div.appendChild(content);
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function showLoading(text = "✦ AI is thinking...") {
    hideLoading();

    const div = document.createElement("div");
    div.className = "typing";
    div.id = "typingIndicator";
    div.textContent = text;

    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function hideLoading() {
    const loading = document.getElementById("typingIndicator");
    if (loading) loading.remove();
}

function getSafeUrl(url) {
    if (!url || typeof url !== "string") return null;

    try {
        const parsed = new URL(url);
        if (parsed.protocol === "https:" || parsed.protocol === "http:") {
            return parsed.href;
        }
    } catch (error) {
        return null;
    }

    return null;
}

function createJobCard(job) {
    const card = document.createElement("article");
    card.className = "job-card";

    const title = document.createElement("h3");
    title.className = "job-title";
    title.textContent = job.title || "Job Vacancy";

    const company = document.createElement("p");
    company.className = "company";
    company.textContent = job.company || "Company not specified";

    const statusValue = String(
        job.status || job.job_status || job.deadline_status || "UNKNOWN"
    ).toUpperCase();

    let status = "UNKNOWN";
    if (
        statusValue.includes("ACTIVE") ||
        statusValue.includes("OPEN") ||
        statusValue.includes("RECENTLY POSTED")
    ) {
        status = "ACTIVE";
    } else if (
        statusValue.includes("EXPIRED") ||
        statusValue.includes("CLOSED")
    ) {
        status = "EXPIRED";
    }

    const badge = document.createElement("span");
    badge.className = "badge " +
        (status === "ACTIVE" ? "active" :
         status === "EXPIRED" ? "expired" : "unknown");
    badge.textContent = status;

    const info = document.createElement("div");
    info.className = "job-info";

    const fields = [
        ["LOCATION", job.location || "Not specified"],
        ["EXPERIENCE", job.experience || "Not specified"],
        ["POSTED DATE", job.posted_date || "Not specified"],
        ["DEADLINE", job.deadline || "Not specified"]
    ];

    fields.forEach(([label, value]) => {
        const item = document.createElement("div");

        const labelElement = document.createElement("div");
        labelElement.className = "info-label";
        labelElement.textContent = label;

        const valueElement = document.createElement("div");
        valueElement.className = "info-value";
        valueElement.textContent = value;

        item.append(labelElement, valueElement);
        info.appendChild(item);
    });

    const link = document.createElement("a");
    const safeUrl = getSafeUrl(
        job.apply_link || job.job_link || job.apply_url
    );

    link.className = "apply-btn";

    if (safeUrl) {
        link.href = safeUrl;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = "View Job ↗";
    } else {
        link.textContent = "Application link unavailable";
        link.classList.add("disabled");
    }

    card.append(title, company, badge, info, link);
    return card;
}

function displayJobs(jobs) {
    jobsContainer.innerHTML = "";
    jobCount.textContent =
        jobs.length + (jobs.length === 1 ? " job found" : " jobs found");
    jobsSection.style.display = "block";

    if (jobs.length === 0) {
        jobsContainer.innerHTML = `
            <div class="empty-jobs">
                <div class="empty-icon">🔍</div>
                <h3>No matching jobs found</h3>
                <p>No jobs matched your search criteria. Try another role or location.</p>
            </div>`;
        return;
    }

    jobs.forEach(job => {
        jobsContainer.appendChild(createJobCard(job));
    });
}

function appendJobCard(job, currentCount) {
    if (currentCount === 1) jobsContainer.innerHTML = "";

    jobCount.textContent = currentCount +
        (currentCount === 1 ? " job found (loading more...)" : " jobs found (loading more...)");
    jobsSection.style.display = "block";
    jobsContainer.appendChild(createJobCard(job));
}

async function streamJobSearch(message) {
    if (activeStreamController) activeStreamController.abort();
    activeStreamController = new AbortController();

    jobsContainer.innerHTML = `
        <div class="empty-jobs">
            <div class="empty-icon">⏳</div>
            <h3>Searching live openings...</h3>
            <p>Jobs will appear here immediately as they arrive.</p>
        </div>`;
    jobCount.textContent = "Searching...";

    let count = 0;
    const response = await fetch(
        `/stream_jobs/?q=${encodeURIComponent(message)}`,
        { signal: activeStreamController.signal }
    );

    if (!response.ok || !response.body) {
        throw new Error("Stream request failed: " + response.status);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const parts = buffer.split("\n\n");
        buffer = parts.pop() || "";

        for (const part of parts) {
            for (const line of part.split("\n")) {
                if (!line.startsWith("data: ")) continue;

                const event = JSON.parse(line.slice(6));

                if (event.type === "job") {
                    count += 1;
                    appendJobCard(event.job, count);
                } else if (event.type === "done") {
                    hideLoading();
                    jobCount.textContent =
                        count + (count === 1 ? " job found" : " jobs found");

                    if (count === 0) {
                        displayJobs([]);
                        addMessage(
                            "No matching active jobs were found for your search. Try broadening the role or location.",
                            "bot"
                        );
                    } else {
                        addMessage(
                            `Found **${count}** matching job opening${count === 1 ? "" : "s"}. Check the job cards on the right!`,
                            "bot"
                        );
                    }
                } else if (event.type === "error") {
                    throw new Error(event.message || "Error streaming jobs");
                }
            }
        }
    }
}

function getCookie(name) {
    let cookieValue = null;

    if (document.cookie) {
        const cookies = document.cookie.split(";");

        for (let cookie of cookies) {
            cookie = cookie.trim();

            if (cookie.startsWith(name + "=")) {
                cookieValue = decodeURIComponent(
                    cookie.substring(name.length + 1)
                );
                break;
            }
        }
    }

    return cookieValue;
}

chatForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const message = userInput.value.trim();
    if (!message || sendBtn.disabled) return;

    addMessage(message, "user");
    userInput.value = "";
    sendBtn.disabled = true;

    try {
        if (isJobSearchMessage(message)) {
            showLoading("✦ Searching live jobs...");
            await streamJobSearch(message);
        } else {
            showLoading("✦ AI is thinking...");

            const response = await fetch("/call_agent/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": getCookie("csrftoken")
                },
                body: JSON.stringify({ message: message })
            });

            if (!response.ok) {
                throw new Error("Backend request failed: " + response.status);
            }

            const data = await response.json();
            hideLoading();

            addMessage(getReplyText(data.reply), "bot");

            if (Array.isArray(data.jobs) && data.jobs.length > 0) {
                displayJobs(data.jobs);
            } else if (data.search_performed === true) {
                displayJobs([]);
            }
        }
    } catch (error) {
        if (error.name !== "AbortError") {
            hideLoading();
            console.error("Error:", error);
            addMessage(
                "Sorry! Something went wrong while connecting to the AI agent. Please try again.",
                "bot"
            );
        }
    } finally {
        sendBtn.disabled = false;
        userInput.focus();
    }
});
