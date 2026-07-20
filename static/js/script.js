document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("predictionForm");
    const button = document.getElementById("predictButton");
    const inputs = form.querySelectorAll('input[type="number"]');
    const resultBox = document.querySelector(".result-box");

    const originalButtonText = button.textContent.trim();

    function showInputError(input, message) {
        input.classList.add("input-error");

        let errorElement = input.parentElement.querySelector(".field-error");

        if (!errorElement) {
            errorElement = document.createElement("small");
            errorElement.className = "field-error";
            input.parentElement.appendChild(errorElement);
        }

        errorElement.textContent = message;
    }

    function clearInputError(input) {
        input.classList.remove("input-error");

        const errorElement =
            input.parentElement.querySelector(".field-error");

        if (errorElement) {
            errorElement.remove();
        }
    }

    inputs.forEach((input) => {
        input.addEventListener("input", () => {
            clearInputError(input);

            const value = Number(input.value);

            if (input.value !== "" && value <= 0) {
                showInputError(
                    input,
                    "Please enter a value greater than zero."
                );
            }
        });
    });

    form.addEventListener("submit", (event) => {
        let formIsValid = true;

        inputs.forEach((input) => {
            clearInputError(input);

            const value = Number(input.value);

            if (input.value.trim() === "") {
                showInputError(
                    input,
                    "This field is required."
                );

                formIsValid = false;
            } else if (Number.isNaN(value)) {
                showInputError(
                    input,
                    "Please enter a valid number."
                );

                formIsValid = false;
            } else if (value <= 0) {
                showInputError(
                    input,
                    "Value must be greater than zero."
                );

                formIsValid = false;
            }
        });

        if (!formIsValid) {
            event.preventDefault();

            const firstInvalidInput =
                form.querySelector(".input-error");

            if (firstInvalidInput) {
                firstInvalidInput.focus();
            }

            return;
        }

        button.disabled = true;
        button.textContent = "Predicting...";
        button.classList.add("loading");
    });

    if (resultBox) {
        resultBox.scrollIntoView({
            behavior: "smooth",
            block: "center"
        });
    }

    window.addEventListener("pageshow", () => {
        button.disabled = false;
        button.textContent = originalButtonText;
        button.classList.remove("loading");
    });
});
/* ==============================
   DARK MODE
============================== */

const themeToggle = document.getElementById("themeToggle");

function updateThemeButton() {
    if (!themeToggle) {
        return;
    }

    if (document.body.classList.contains("dark-mode")) {
        themeToggle.textContent = "☀️ Light Mode";
    } else {
        themeToggle.textContent = "🌙 Dark Mode";
    }
}

const savedTheme = localStorage.getItem("irisTheme");

if (savedTheme === "dark") {
    document.body.classList.add("dark-mode");
}

updateThemeButton();

if (themeToggle) {
    themeToggle.addEventListener("click", function () {
        document.body.classList.toggle("dark-mode");

        if (document.body.classList.contains("dark-mode")) {
            localStorage.setItem("irisTheme", "dark");
        } else {
            localStorage.setItem("irisTheme", "light");
        }

        updateThemeButton();
    });
}