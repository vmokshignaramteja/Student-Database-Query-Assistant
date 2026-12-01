
document.addEventListener("DOMContentLoaded", function () {

    // Fill the query assistant input using example buttons.
    document.querySelectorAll(".example-query").forEach(function (button) {
        button.addEventListener("click", function () {
            const input = document.getElementById("question");

            if (input) {
                input.value = button.dataset.query || "";
                input.focus();
            }
        });
    });

    // Automatically remove success messages after 5 seconds.
    document.querySelectorAll(".flash:not(.error)").forEach(function (message) {
        window.setTimeout(function () {
            message.remove();
        }, 5000);
    });

});
