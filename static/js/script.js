"use strict";

document.addEventListener("DOMContentLoaded", function () {
    const menuButton = document.getElementById("menu-button");
    const sidebar = document.getElementById("sidebar");

    if (menuButton && sidebar) {
        menuButton.addEventListener("click", function () {
            const isOpen = sidebar.classList.toggle("open");
            menuButton.setAttribute("aria-expanded", String(isOpen));
        });
    }

    document.querySelectorAll(".delete-form").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            if (!window.confirm("Delete this student permanently?")) {
                event.preventDefault();
            }
        });
    });

    const clearButton = document.getElementById("clear-form");
    if (clearButton) {
        clearButton.addEventListener("click", function () {
            const form = document.getElementById("student-form");
            if (form) {
                form.reset();
            }
        });
    }
});
