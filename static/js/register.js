const form = document.getElementById("registerForm");

if (form) {
    form.addEventListener("submit", function(event) {
        const password = document.getElementById("password").value;
        const confirmPassword = document.getElementById("confirmPassword").value;
        const message = document.getElementById("message");

        if (password !== confirmPassword) {
            event.preventDefault();
            message.style.color = "red";
            message.textContent = "Passwords do not match!";
            return;
        }
    });
}