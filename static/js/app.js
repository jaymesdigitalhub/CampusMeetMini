let csrfToken = "";
let currentUserId = "";

const authSection = document.getElementById("auth-section");
const dashboard = document.getElementById("dashboard");
const message = document.getElementById("auth-message");

async function api(url, options = {}) {
    const headers = {
        "Content-Type": "application/json",
        ...(options.headers || {})
    };

    if (csrfToken && !["GET", "HEAD"].includes(options.method || "GET")) {
        headers["X-CSRFToken"] = csrfToken;
    }

    const response = await fetch(url, {
        ...options,
        headers,
        credentials: "same-origin"
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(data.error || data.msg || "Something went wrong.");
    }

    return data;
}

async function refreshCsrf() {
    const data = await api("/api/csrf");
    csrfToken = data.csrf_token;
}

function showMessage(text) {
    message.textContent = text;
}

function showDashboard() {
    authSection.hidden = true;
    dashboard.hidden = false;
    loadDashboard();
}

function showLogin() {
    authSection.hidden = false;
    dashboard.hidden = true;
}

document.getElementById("login-tab").addEventListener("click", () => {
    document.getElementById("login-form").hidden = false;
    document.getElementById("register-form").hidden = true;
    document.getElementById("login-tab").classList.add("active");
    document.getElementById("register-tab").classList.remove("active");
});

document.getElementById("register-tab").addEventListener("click", () => {
    document.getElementById("login-form").hidden = true;
    document.getElementById("register-form").hidden = false;
    document.getElementById("register-tab").classList.add("active");
    document.getElementById("login-tab").classList.remove("active");
});

document.getElementById("register-form").addEventListener("submit", async event => {
    event.preventDefault();

    const form = new FormData(event.target);
    const data = Object.fromEntries(form.entries());

    try {
        await api("/api/register", {
            method: "POST",
            body: JSON.stringify(data)
        });

        showMessage("Registration submitted. Check your email if confirmation is required.");
        event.target.reset();
    } catch (error) {
        showMessage(error.message);
    }
});

document.getElementById("login-form").addEventListener("submit", async event => {
    event.preventDefault();

    const form = new FormData(event.target);

    try {
        await api("/api/login", {
            method: "POST",
            body: JSON.stringify(Object.fromEntries(form.entries()))
        });

        await refreshCsrf();
        showMessage("");
        showDashboard();
    } catch (error) {
        showMessage(error.message);
    }
});

document.getElementById("logout-button").addEventListener("click", async () => {
    try {
        await api("/api/logout", { method: "POST" });
    } catch (error) {
        console.error(error);
    }

    csrfToken = "";
    showLogin();
});

async function loadDashboard() {
    try {
        const profile = await api("/api/profile");
        const student = Array.isArray(profile) ? profile[0] : profile;
        currentUserId = student.id;

        document.getElementById("welcome-message").textContent =
            `Welcome, ${student.full_name}!`;

        document.getElementById("profile-full-name").value = student.full_name || "";
        document.getElementById("profile-matric").value = student.matric_number || "";
        document.getElementById("profile-department").value = student.department || "";

        await Promise.all([loadDirectory(), loadPosts()]);
    } catch (error) {
        showLogin();
        showMessage("Please log in again.");
    }
}


document.getElementById("profile-form").addEventListener("submit", async event => {
    event.preventDefault();

    const full_name = document.getElementById("profile-full-name").value.trim();
    const department = document.getElementById("profile-department").value.trim();
    const profileMessage = document.getElementById("profile-message");

    if (!full_name || !department) {
        profileMessage.textContent = "Name and department are required.";
        return;
    }

    try {
        await api("/api/profile", {
            method: "PATCH",
            body: JSON.stringify({ full_name, department })
        });

        document.getElementById("welcome-message").textContent =
            `Welcome, ${full_name}!`;

        profileMessage.textContent = "Profile updated successfully.";
        await loadDirectory();
    } catch (error) {
        profileMessage.textContent = error.message;
    }
});

async function loadDirectory() {
    const search = document.getElementById("student-search").value;
    const department = document.getElementById("department-filter").value;

    const params = new URLSearchParams({ search, department });

    try {
        const students = await api(`/api/directory?${params}`);
        const container = document.getElementById("directory-list");
        container.replaceChildren();

        students.forEach(student => {
            const item = document.createElement("div");
            item.className = "student-item";

            const name = document.createElement("strong");
            name.textContent = student.full_name;

            const dept = document.createElement("p");
            dept.textContent = student.department;

            item.append(name, dept);
            container.append(item);
        });
    } catch (error) {
        console.error(error);
    }
}

document.getElementById("student-search").addEventListener("input", loadDirectory);
document.getElementById("department-filter").addEventListener("input", loadDirectory);

async function loadPosts() {
    try {
        const posts = await api("/api/posts");
        const container = document.getElementById("posts-list");
        container.replaceChildren();

        posts.forEach(post => {
            const item = document.createElement("div");
            item.className = "post-item";

            const content = document.createElement("p");
            content.textContent = post.content;

            const date = document.createElement("small");
            date.textContent = new Date(post.created_at).toLocaleString();

            item.append(content, date);

            if (post.student_id === currentUserId) {
                const deleteButton = document.createElement("button");
                deleteButton.textContent = "Delete post";
                deleteButton.className = "secondary";

                deleteButton.addEventListener("click", async () => {
                    if (!confirm("Delete your post?")) return;

                    try {
                        await api(`/api/posts/${post.id}`, {
                            method: "DELETE"
                        });
                        await loadPosts();
                    } catch (error) {
                        alert(error.message);
                    }
                });

                item.append(deleteButton);
            }

            container.append(item);
        });
    } catch (error) {
        console.error(error);
    }
}

document.getElementById("post-form").addEventListener("submit", async event => {
    event.preventDefault();

    const content = document.getElementById("post-content").value.trim();

    try {
        await api("/api/posts", {
            method: "POST",
            body: JSON.stringify({ content })
        });

        event.target.reset();
        await loadPosts();
    } catch (error) {
        alert(error.message);
    }
});

refreshCsrf().catch(error => console.error("CSRF setup failed:", error));
showLogin();
