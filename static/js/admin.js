let csrfToken = "";
let students = [];

const container = document.getElementById("admin-students");
const message = document.getElementById("admin-message");

async function api(url, options = {}) {
    const headers = {
        "Content-Type": "application/json",
        ...(options.headers || {})
    };

    if (csrfToken && options.method && options.method !== "GET") {
        headers["X-CSRFToken"] = csrfToken;
    }

    const response = await fetch(url, {
        ...options,
        headers,
        credentials: "same-origin"
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(data.error || "Request failed.");
    }

    return data;
}

async function initialize() {
    try {
        const csrf = await api("/api/csrf");
        csrfToken = csrf.csrf_token;
        await loadStudents();
    } catch (error) {
        message.textContent = error.message;
    }
}

async function loadStudents() {
    try {
        students = await api("/api/admin/students");
        document.getElementById("student-count").textContent =
            students.filter(s => s.role === "student").length;

        renderStudents();
    } catch (error) {
        message.textContent = error.message;
    }
}

function renderStudents() {
    const query = document.getElementById("admin-search")
        .value.trim().toLowerCase();

    container.replaceChildren();

    const filtered = students.filter(student =>
        [
            student.full_name,
            student.matric_number,
            student.department
        ].some(value => (value || "").toLowerCase().includes(query))
    );

    if (!filtered.length) {
        container.textContent = "No matching students found.";
        return;
    }

    filtered.forEach(student => {
        const card = document.createElement("div");
        card.className = "student-item";

        const name = document.createElement("strong");
        name.textContent = student.full_name;

        const details = document.createElement("p");
        details.textContent =
            `${student.matric_number} • ${student.department}`;

        const status = document.createElement("p");
        status.textContent = student.is_suspended
            ? "Suspended"
            : "Active";

        card.append(name, details, status);

        if (student.role === "student" && !student.is_suspended) {
            const button = document.createElement("button");
            button.textContent = "Suspend student";
            button.className = "secondary";

            button.addEventListener("click", () =>
                suspendStudent(student.id)
            );

            card.append(button);
        }

        container.append(card);
    });
}

async function suspendStudent(id) {
    if (!confirm("Suspend this student account?")) return;

    try {
        await api(`/api/admin/students/${id}/suspend`, {
            method: "POST",
            body: JSON.stringify({})
        });

        message.textContent = "Student suspended successfully.";
        await loadStudents();
    } catch (error) {
        message.textContent = error.message;
    }
}

document.getElementById("admin-search")
    .addEventListener("input", renderStudents);

document.getElementById("admin-logout")
    .addEventListener("click", async () => {
        try {
            await api("/api/logout", { method: "POST" });
        } finally {
            window.location.href = "/";
        }
    });

initialize();
