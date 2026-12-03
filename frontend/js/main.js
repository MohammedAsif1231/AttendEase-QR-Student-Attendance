// =====================================
// DJANGO BACKEND CONFIGURATION
// =====================================

const BACKEND_URL = window.location.hostname === "127.0.0.1" ||
                    window.location.hostname === "localhost"
    ? "http://127.0.0.1:8000"
    : "https://attendease-backend-asif.onrender.com";

const API_URL = BACKEND_URL + "/api/accounts/";


// =====================================
// GET CSRF TOKEN
// =====================================

async function getCSRFToken() {

    const response = await fetch(API_URL + "csrf/", {
        method: "GET",
        credentials: "include"
    });

    if (!response.ok) {
        throw new Error("Unable to get CSRF token.");
    }

    const data = await response.json();

    return data.csrfToken;
}


// =====================================
// STUDENT REGISTRATION
// =====================================

const registerForm = document.getElementById("registerForm");

if (registerForm) {

    registerForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const name = document.getElementById("name").value.trim();
        const roll = document.getElementById("roll").value.trim();
        const email = document.getElementById("email").value.trim().toLowerCase();
        const phone = document.getElementById("phone").value.trim();
        const course = document.getElementById("course").value.trim();
        const password = document.getElementById("password").value;
        const confirmPassword = document.getElementById("confirmPassword").value;

        const message = document.getElementById("message");

        if (password !== confirmPassword) {
            message.style.color = "red";
            message.innerText = "Passwords do not match!";
            return;
        }

        const formData = new FormData();

        formData.append("name", name);
        formData.append("roll", roll);
        formData.append("email", email);
        formData.append("phone", phone);
        formData.append("course", course);
        formData.append("password", password);

        try {

            message.innerText = "Registering...";

            const csrfToken = await getCSRFToken();

            const response = await fetch(
                API_URL + "student/register/",
                {
                    method: "POST",
                    credentials: "include",
                    headers: {
                        "X-CSRFToken": csrfToken
                    },
                    body: formData
                }
            );

            const result = await response.json();

            if (result.success) {
                message.style.color = "green";
                message.innerText = result.message;
                registerForm.reset();
            } else {
                message.style.color = "red";
                message.innerText = result.message;
            }

        } catch (error) {

            message.style.color = "red";
            message.innerText = "Backend connection failed!";

            console.error(error);

        }

    });

}


// =====================================
// STUDENT LOGIN
// =====================================

const loginForm = document.getElementById("loginForm");

if (loginForm) {

    loginForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const email = document.getElementById("email").value.trim().toLowerCase();
        const password = document.getElementById("password").value;

        const message = document.getElementById("loginMessage");

        const formData = new FormData();

        formData.append("email", email);
        formData.append("password", password);

        try {

            message.innerText = "Logging in...";

            const csrfToken = await getCSRFToken();

            const response = await fetch(
                API_URL + "student/login/",
                {
                    method: "POST",
                    credentials: "include",
                    headers: {
                        "X-CSRFToken": csrfToken
                    },
                    body: formData
                }
            );

            const result = await response.json();

            if (result.success) {

                localStorage.setItem(
                    "loggedInStudent",
                    JSON.stringify(result.student)
                );

                window.location.href = "../student/dashboard.html";

            } else {

                message.style.color = "red";
                message.innerText = result.message;

            }

        } catch (error) {

            message.style.color = "red";
            message.innerText = "Backend connection failed!";

            console.error(error);

        }

    });

}


// =====================================
// TEACHER REGISTRATION
// =====================================

const teacherRegisterForm = document.getElementById("teacherRegisterForm");

if (teacherRegisterForm) {

    teacherRegisterForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const name = document.getElementById("teacherName").value.trim();
        const email = document.getElementById("teacherEmail").value.trim().toLowerCase();
        const password = document.getElementById("teacherPassword").value;
        const confirmPassword = document.getElementById("confirmPassword").value;

        const message = document.getElementById("teacherRegisterMessage");

        if (password !== confirmPassword) {
            message.style.color = "red";
            message.innerText = "Passwords do not match!";
            return;
        }

        const formData = new FormData();

        formData.append("name", name);
        formData.append("email", email);
        formData.append("password", password);

        try {

            message.innerText = "Registering...";

            const csrfToken = await getCSRFToken();

            const response = await fetch(
                API_URL + "teacher/register/",
                {
                    method: "POST",
                    credentials: "include",
                    headers: {
                        "X-CSRFToken": csrfToken
                    },
                    body: formData
                }
            );

            const result = await response.json();

            if (result.success) {
                message.style.color = "green";
                message.innerText = result.message;
                teacherRegisterForm.reset();
            } else {
                message.style.color = "red";
                message.innerText = result.message;
            }

        } catch (error) {

            message.style.color = "red";
            message.innerText = "Backend connection failed!";

            console.error(error);

        }

    });

}


// =====================================
// TEACHER LOGIN
// =====================================

const teacherLoginForm = document.getElementById("teacherLoginForm");

if (teacherLoginForm) {

    teacherLoginForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const name = document.getElementById("teacherName").value.trim();
        const password = document.getElementById("teacherPassword").value;

        const message = document.getElementById("teacherMessage");

        const formData = new FormData();

        formData.append("name", name);
        formData.append("password", password);

        try {

            message.innerText = "Logging in...";

            const csrfToken = await getCSRFToken();

            const response = await fetch(
                API_URL + "teacher/login/",
                {
                    method: "POST",
                    credentials: "include",
                    headers: {
                        "X-CSRFToken": csrfToken
                    },
                    body: formData
                }
            );

            const result = await response.json();

            if (result.success) {

                localStorage.setItem(
                    "loggedInTeacher",
                    JSON.stringify(result.teacher)
                );

                window.location.href = "../teacher/dashboard.html";

            } else {

                message.style.color = "red";
                message.innerText = result.message;

            }

        } catch (error) {

            message.style.color = "red";
            message.innerText = "Backend connection failed!";

            console.error(error);

        }

    });

}
