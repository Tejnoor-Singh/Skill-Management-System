const API_BASE_URL = "http://127.0.0.1:5000/api";
const TOKEN_KEY = "authToken";

async function apiCall(endpoint, method = "GET", data = null) {
    const token = localStorage.getItem(TOKEN_KEY);

    const headers = { "Content-Type": "application/json" };

    if (token) headers["Authorization"] = "Bearer " + token;

    const options = { method, headers };
    if (data) options.body = JSON.stringify(data);

    const res = await fetch(API_BASE_URL + endpoint, options);

    if (!res.ok) throw new Error(res.status);

    return await res.json();
}


// LOGIN
const loginForm = document.getElementById("loginForm");

if (loginForm) {
    loginForm.addEventListener("submit", async (e) => {
        e.preventDefault();

        const data = {
            email: document.getElementById("email").value,
            password: document.getElementById("password").value
        };

        try {
            const res = await apiCall("/auth/login", "POST", data);
            localStorage.setItem(TOKEN_KEY, res.token);

            window.location.href = "/dashboard";

        } catch {
            alert("Login failed");
        }
    });
}


// REGISTER
const registerForm = document.getElementById("registerForm");

if (registerForm) {
    registerForm.addEventListener("submit", async (e) => {
        e.preventDefault();

        const data = {
            name: document.getElementById("fullname").value,
            email: document.getElementById("email").value,
            password: document.getElementById("password").value
        };

        try {
            await apiCall("/auth/register", "POST", data);
            alert("Account created!");
            window.location.href = "/login";
        } catch {
            alert("Signup failed");
        }
    });
}


// POST SKILL
const postSkillForm = document.getElementById("postSkillForm");

if (postSkillForm) {

    postSkillForm.addEventListener("submit", async (e) => {
        e.preventDefault();

        const skill = {
            skillName: document.getElementById("skillName").value,
            category: document.getElementById("category").value,
            proficiency: document.getElementById("proficiency").value,
            description: document.getElementById("description").value,
            experience: Number(document.getElementById("experience").value),
            availability: document.getElementById("availability").value,
            location: document.getElementById("location").value
        };

        try {
            await apiCall("/skills", "POST", skill);
            alert("Skill posted!");
            window.location.href = "/my-skills";

        } catch {
            alert("Failed to add skill");
        }
    });
}
