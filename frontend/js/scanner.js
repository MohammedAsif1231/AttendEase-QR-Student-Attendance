const scanMessage = document.getElementById("scanMessage");

const BACKEND_URL = window.location.hostname === "127.0.0.1" ||
                    window.location.hostname === "localhost"
    ? "http://127.0.0.1:8000"
    : "https://attendease-backend-65j9.onrender.com";

const API_URL = BACKEND_URL + "/api/";

let isProcessing = false;

if (document.getElementById("reader")) {

    const scanner = new Html5QrcodeScanner(
        "reader",
        {
            fps: 10,
            qrbox: {
                width: 250,
                height: 250
            }
        }
    );

    async function getCSRFToken() {

        const response = await fetch(
            API_URL + "accounts/csrf/",
            {
                method: "GET",
                credentials: "include"
            }
        );

        if (!response.ok) {
            throw new Error("Unable to get security token.");
        }

        const data = await response.json();

        return data.csrfToken;
    }

    async function onScanSuccess(decodedText) {

        if (isProcessing) {
            return;
        }

        isProcessing = true;

        scanMessage.style.color = "blue";
        scanMessage.innerText = "Verifying QR Code...";

        try {

            const formData = new FormData();

            formData.append("token", decodedText.trim());

            const csrfToken = await getCSRFToken();

            const response = await fetch(
                API_URL + "attendance/mark-attendance/",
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

            if (response.status === 401) {

                scanMessage.style.color = "red";
                scanMessage.innerText =
                    "Please login first.";

                await scanner.clear();

                setTimeout(() => {
                    window.location.href =
                        "../accounts/student_login.html";
                }, 1500);

                return;
            }

            if (!response.ok || !result.success) {

                scanMessage.style.color = "red";
                scanMessage.innerText =
                    result.message || "Attendance could not be marked.";

                await scanner.clear();

                return;
            }

            scanMessage.style.color = "green";

            scanMessage.innerHTML = `
                <strong>Attendance Marked Successfully!</strong>
                <br><br>
                Student: ${escapeHTML(result.student_name)}
                <br>
                Class: ${escapeHTML(result.class_section)}
                <br>
                Time: ${new Date(result.marked_at).toLocaleTimeString()}
            `;

            await scanner.clear();

        } catch (error) {

            scanMessage.style.color = "red";
            scanMessage.innerText =
                error.message || "Something went wrong.";

            console.error(error);

            isProcessing = false;
        }
    }

    function escapeHTML(value) {

        const element = document.createElement("div");
        element.textContent = value || "";

        return element.innerHTML;
    }

    function onScanFailure(error) {
        // Normal scanning attempts.
    }

    scanner.render(onScanSuccess, onScanFailure);
}
