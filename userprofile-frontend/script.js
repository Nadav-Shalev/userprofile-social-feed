const API_BASE = "/api";
const path = window.location.pathname;

// ── Helpers ───────────────────────────────────────────────────────────────────

function formatPostDate(dateString) {
    if (!dateString) return "";
    const date = new Date(dateString);
    if (isNaN(date)) return "";
    return date.toLocaleString([], {
        year: "numeric",
        month: "2-digit",
        day: "2-digit",
        hour: "2-digit",
        minute: "2-digit"
    });
}

// ── Post body preview helpers ─────────────────────────────────────────────────

function buildPostBody(body) {
    const PREVIEW_LENGTH = 250;
    if (body.length <= PREVIEW_LENGTH) {
        return `<p class="post-body">${body}</p>`;
    }
    const preview = body.slice(0, PREVIEW_LENGTH).trimEnd() + "...";
    return `<p class="post-body"><span class="body-preview">${preview}</span><span class="body-full" style="display:none">${body}</span> <button class="show-more-btn" type="button">Show more</button></p>`;
}

function attachShowMoreListener(card) {
    const btn = card.querySelector(".show-more-btn");
    if (!btn) return;
    btn.addEventListener("click", () => {
        const preview = card.querySelector(".body-preview");
        const full = card.querySelector(".body-full");
        if (btn.textContent === "Show more") {
            preview.style.display = "none";
            full.style.display = "inline";
            btn.textContent = "Show less";
        } else {
            preview.style.display = "inline";
            full.style.display = "none";
            btn.textContent = "Show more";
        }
    });
}

// ── Shared: render a list of posts into a container ──────────────────────────

function renderPosts(posts, container, append = false) {
    if (!append) container.innerHTML = "";
    posts.forEach(post => {
        const tagsHtml = (post.tags || [])
            .map(tag => `<a class="tag" href="/tag/${encodeURIComponent(tag)}">#${tag}</a>`)
            .join(" ");
        const el = document.createElement("div");
        el.className = "post-card";
        el.innerHTML = `
            <div class="post-meta">
                <div class="post-author-row">
                    ${post.avatar ? `<img class="post-avatar" src="${post.avatar}" alt="Author avatar">` : ""}
                    <a class="post-author" href="/user/${post.author_id}">${post.author}</a>
                </div>
                <span class="post-date">${formatPostDate(post.created_at)}</span>
            </div>
            <h3>${post.title}</h3>
            ${buildPostBody(post.body)}
            <div class="post-tags">${tagsHtml}</div>
        `;
        container.appendChild(el);
        attachShowMoreListener(el);
    });
}

// ── Feed / Tag view ──────────────────────────────────────────────────────────

let feedApiUrl    = null;
let feedOffset    = 0;
let feedLoading   = false;
let feedExhausted = false;
const FEED_LIMIT  = 10;

let profileOffset    = 0;
let profileLoading   = false;
let profileExhausted = false;

async function loadMorePosts() {
    if (feedLoading || feedExhausted) return;
    feedLoading = true;

    const isFirstBatch = feedOffset === 0;
    const loader = document.getElementById("feed-loader");
    loader.classList.remove("hidden");

    const url = `${feedApiUrl}?limit=${FEED_LIMIT}&offset=${feedOffset}`;
    const response = await fetch(url);
    const posts = await response.json();

    loader.classList.add("hidden");

    const container = document.getElementById("feed-posts");
    if (posts.length === 0) {
        feedExhausted = true;
        if (isFirstBatch) {
            container.innerHTML = '<p class="empty-state">No posts yet.</p>';
        }
    } else {
        renderPosts(posts, container, true);
        feedOffset += posts.length;
        if (posts.length < FEED_LIMIT) {
            feedExhausted = true;
        }
    }

    feedLoading = false;
}

async function loadFeed(apiUrl, title) {
    const feedTitle = document.getElementById("feed-title");
    feedTitle.textContent = title;
    feedTitle.style.display = title ? "block" : "none";
    document.querySelector(".feed-view").style.display = "block";
    document.querySelector(".profile").style.display = "none";

    feedApiUrl    = apiUrl;
    feedOffset    = 0;
    feedLoading   = false;
    feedExhausted = false;
    document.getElementById("feed-posts").innerHTML = "";

    await loadMorePosts();
}

// ── Profile view ─────────────────────────────────────────────────────────────

const pathParts = path.split("/");
const USER_ID = parseInt(pathParts[pathParts.length - 1]) || 1;

async function loadUserProfile() {
    const loading    = document.getElementById("profile-loading");
    const notFound   = document.getElementById("profile-not-found");
    const content    = document.getElementById("profile-content");

    // Reset state before every load
    loading.style.display  = "block";
    notFound.style.display = "none";
    content.style.display  = "none";
    document.querySelector(".full-name").textContent         = "";
    document.getElementById("username-content").textContent  = "";
    document.getElementById("email-content").textContent     = "";
    document.getElementById("bio-content").textContent       = "";
    document.getElementById("profile-image").src             = "";

    const response = await fetch(`${API_BASE}/user/${USER_ID}`);

    loading.style.display = "none";

    if (response.status === 404) {
        notFound.style.display = "block";
        return;
    }

    const user = await response.json();

    document.querySelector(".full-name").textContent         = user.name;
    document.getElementById("username-content").textContent  = user.username;
    document.getElementById("email-content").textContent     = user.email;
    document.getElementById("bio-content").textContent       = user.bio;
    document.getElementById("profile-image").src             = user.avatar;

    content.style.display = "block";
}

async function loadMoreUserPosts() {
    if (profileLoading || profileExhausted) return;
    profileLoading = true;

    const isFirstBatch = profileOffset === 0;
    const loader = document.getElementById("profile-loader");
    loader.classList.remove("hidden");

    const url = `${API_BASE}/posts/${USER_ID}?limit=${FEED_LIMIT}&offset=${profileOffset}`;
    const response = await fetch(url);
    const posts = await response.json();

    loader.classList.add("hidden");

    const postsList = document.querySelector(".posts-list");
    if (posts.length === 0) {
        profileExhausted = true;
        if (isFirstBatch) {
            postsList.innerHTML = '<p class="empty-state">This user has no posts.</p>';
        }
    } else {
        posts.forEach(post => {
            const tagsHtml = (post.tags && post.tags.length)
                ? `<div class="post-tags">${post.tags.map(tag =>
                    `<a class="tag" href="/tag/${encodeURIComponent(tag)}">#${tag}</a>`
                  ).join(" ")}</div>`
                : "";
            const postElement = document.createElement("div");
            postElement.className = "post-card";
            postElement.innerHTML = `
                <h3>${post.title}</h3>
                ${buildPostBody(post.body)}
                <span class="post-date">${formatPostDate(post.created_at)}</span>
                ${tagsHtml}
            `;
            postsList.appendChild(postElement);
            attachShowMoreListener(postElement);
        });
        profileOffset += posts.length;
        if (posts.length < FEED_LIMIT) {
            profileExhausted = true;
        }
    }

    profileLoading = false;
}

async function loadUserPosts() {
    profileOffset    = 0;
    profileLoading   = false;
    profileExhausted = false;
    document.querySelector(".posts-list").innerHTML = "";
    await loadMoreUserPosts();
}

// ── Header: home button + search ─────────────────────────────────────────────

document.getElementById("home-button").onclick = () => {
    window.location.href = "/";
};

document.getElementById("new-post-button").onclick = () => {
    const form = document.getElementById("post-form");
    form.style.display = (form.style.display === "block") ? "none" : "block";
};

document.getElementById("register-button").onclick = () => {
    const form = document.getElementById("register-form");
    form.style.display = (form.style.display === "block") ? "none" : "block";
};

document.getElementById("submit-register").onclick = async () => {
    const name     = document.getElementById("reg-name").value.trim();
    const username = document.getElementById("reg-username").value.trim();
    const email    = document.getElementById("reg-email").value.trim();
    const bio      = document.getElementById("reg-bio").value.trim();
    const messageDiv = document.getElementById("register-message");

    if (!name || !username || !email) {
        messageDiv.textContent = "Name, username, and email are required.";
        messageDiv.className = "post-message error";
        return;
    }

    if (name.length > 100) {
        messageDiv.textContent = "Name must be 100 characters or fewer.";
        messageDiv.className = "post-message error";
        return;
    }

    if (username.length > 50) {
        messageDiv.textContent = "Username must be 50 characters or fewer.";
        messageDiv.className = "post-message error";
        return;
    }

    if (email.length > 100) {
        messageDiv.textContent = "Email must be 100 characters or fewer.";
        messageDiv.className = "post-message error";
        return;
    }

    if (bio.length > 300) {
        messageDiv.textContent = "Bio must be 300 characters or fewer.";
        messageDiv.className = "post-message error";
        return;
    }

    if (!/^[a-zA-Z0-9_.]+$/.test(username)) {
        messageDiv.textContent = "Username can only contain letters, numbers, underscores, and dots.";
        messageDiv.className = "post-message error";
        return;
    }

    if (!email.includes("@") || !email.includes(".")) {
        messageDiv.textContent = "Please enter a valid email address.";
        messageDiv.className = "post-message error";
        return;
    }

    const res = await fetch("/api/users", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, username, email, bio })
    });

    if (res.ok) {
        messageDiv.textContent = "Registration successful! You can now search for your account.";
        messageDiv.className = "post-message success";
        document.getElementById("reg-name").value     = "";
        document.getElementById("reg-username").value = "";
        document.getElementById("reg-email").value    = "";
        document.getElementById("reg-bio").value      = "";
        document.getElementById("register-form").style.display = "none";
    } else {
        const err = await res.json();
        messageDiv.textContent = err.error || "Registration failed.";
        messageDiv.className = "post-message error";
    }
};

document.getElementById("submit-post").onclick = async () => {
    const email     = document.getElementById("post-email").value.trim();
    const title     = document.getElementById("post-title").value.trim();
    const body      = document.getElementById("post-body").value.trim();
    const tagsInput = document.getElementById("post-tags").value;
    const messageDiv = document.getElementById("post-message");

    if (!email || !title || !body) {
        messageDiv.textContent = "Email, title, and body are required.";
        messageDiv.className = "post-message error";
        return;
    }

    const tags = tagsInput
        ? tagsInput.split(",").map(t => t.trim()).filter(t => t)
        : [];

    if (tags.length > 10) {
        messageDiv.textContent = "You can add at most 10 tags.";
        messageDiv.className = "post-message error";
        return;
    }

    const res = await fetch("/api/posts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, title, body, tags })
    });

    if (res.ok) {
        messageDiv.textContent = "Post created successfully!";
        messageDiv.className = "post-message success";
        document.getElementById("post-email").value = "";
        document.getElementById("post-title").value = "";
        document.getElementById("post-body").value  = "";
        document.getElementById("post-tags").value  = "";
        document.getElementById("post-form").style.display = "none";
        window.location.href = "/";
    } else {
        const err = await res.json();
        messageDiv.textContent = err.error || "Error creating post";
        messageDiv.className = "post-message error";
    }
};

document.getElementById("post-title").addEventListener("input", function () {
    document.getElementById("title-counter").textContent = this.value.length + " / 150";
});

document.getElementById("post-body").addEventListener("input", function () {
    document.getElementById("body-counter").textContent = this.value.length + " / 5000";
});

document.getElementById("post-form").addEventListener("keypress", (e) => {
    if (e.key === "Enter") {
        e.preventDefault();
        document.getElementById("submit-post").click();
    }
});

const searchInput = document.getElementById("search-input");
const resultsDiv  = document.getElementById("search-results");

let searchQuery     = "";
let searchOffset    = 0;
let searchLoading   = false;
let searchExhausted = false;
const SEARCH_LIMIT  = 10;

async function loadMoreSearchResults(q) {
    if (searchLoading || searchExhausted) return;
    searchLoading = true;

    const isFirstBatch = searchOffset === 0;

    const loader = document.createElement("div");
    loader.className = "search-loading";
    loader.textContent = "Loading...";
    resultsDiv.appendChild(loader);

    const res   = await fetch(`/api/users/search?q=${encodeURIComponent(q)}&limit=${SEARCH_LIMIT}&offset=${searchOffset}`);
    const users = await res.json();

    resultsDiv.querySelectorAll(".search-loading").forEach(el => el.remove());

    if (q !== searchQuery) {
        searchLoading = false;
        return;
    }

    if (users.length === 0) {
        searchExhausted = true;
        if (isFirstBatch) {
            const emptyMsg = document.createElement("div");
            emptyMsg.className = "search-empty";

            const USERNAME_PATTERN = /^[a-zA-Z0-9_.]+$/;
            const canPrefill = USERNAME_PATTERN.test(q);

            emptyMsg.innerHTML = `
                <div class="search-empty-title">User Not Found</div>
                <div class="search-empty-hint">Sign in and be the @${q} user</div>
                <button type="button" class="search-register-btn">Register</button>
            `;

            emptyMsg.querySelector(".search-register-btn").addEventListener("click", () => {
                resultsDiv.innerHTML = "";
                const registerForm = document.getElementById("register-form");
                registerForm.style.display = "block";
                if (canPrefill) {
                    document.getElementById("reg-username").value = q;
                }
                registerForm.scrollIntoView({ behavior: "smooth" });
            });

            resultsDiv.appendChild(emptyMsg);
        }
    } else {
        users.forEach(user => {
            const item = document.createElement("div");
            item.className = "search-item";
            item.dataset.id = user.id;
            item.textContent = `${user.name} (${user.username})`;
            item.onclick = () => {
                window.location.href = `/user/${user.id}`;
            };
            resultsDiv.appendChild(item);
        });
        searchOffset += users.length;
        if (users.length < SEARCH_LIMIT) {
            searchExhausted = true;
        }
    }

    searchLoading = false;
}

searchInput.addEventListener("input", async () => {
    const q = searchInput.value.trim();

    searchQuery     = q;
    searchOffset    = 0;
    searchLoading   = false;
    searchExhausted = false;
    resultsDiv.innerHTML = "";

    if (!q) return;
    await loadMoreSearchResults(q);
});

resultsDiv.addEventListener("scroll", () => {
    if (searchLoading || searchExhausted) return;
    const scrollBottom = resultsDiv.scrollTop + resultsDiv.clientHeight;
    const scrollHeight = resultsDiv.scrollHeight;
    if (scrollBottom >= scrollHeight - 50) {
        loadMoreSearchResults(searchQuery);
    }
});

document.addEventListener("click", (e) => {
    if (!searchInput.contains(e.target) && !resultsDiv.contains(e.target)) {
        resultsDiv.innerHTML = "";
    }
});

// ── Infinite scroll ──────────────────────────────────────────────────────────

window.addEventListener("scroll", () => {
    const scrollBottom = window.innerHeight + window.scrollY;
    const pageHeight   = document.body.offsetHeight;
    if (scrollBottom < pageHeight - 300) return;

    if (feedApiUrl && !feedLoading && !feedExhausted) {
        loadMorePosts();
    } else if (path.startsWith("/user/") && !profileLoading && !profileExhausted) {
        loadMoreUserPosts();
    }
});

// ── Router ───────────────────────────────────────────────────────────────────

document.getElementById("profile-register-btn").addEventListener("click", () => {
    const registerForm = document.getElementById("register-form");
    registerForm.style.display = "block";
    registerForm.scrollIntoView({ behavior: "smooth" });
});

document.addEventListener("DOMContentLoaded", async () => {
    document.getElementById("new-post-button").style.display  = (path === "/") ? "block" : "none";
    document.getElementById("register-button").style.display  = (path === "/") ? "block" : "none";

    try {
        if (path === "/" || path === "") {
            await loadFeed(`${API_BASE}/posts`, "");
        } else if (path.startsWith("/tag/")) {
            const tagName = decodeURIComponent(path.split("/tag/")[1]);
            await loadFeed(
                `${API_BASE}/tags/${encodeURIComponent(tagName)}/posts`,
                `#${tagName}`
            );
        } else if (path.startsWith("/user/")) {
            document.querySelector(".profile").style.display = "block";
            document.querySelector(".feed-view").style.display = "none";
            await Promise.all([loadUserProfile(), loadUserPosts()]);
        }
    } catch (error) {
        console.error("Failed to load data:", error);
    }
});
