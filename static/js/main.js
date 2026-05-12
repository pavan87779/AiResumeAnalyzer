console.log("AI Resume Analyzer Loaded");

document.addEventListener("DOMContentLoaded", function () {

    const progressBars = document.querySelectorAll(".progress-bar");

    progressBars.forEach(function(bar) {

        const width = bar.getAttribute("data-width");

        if (width) {

            bar.style.width = width + "%";

        }

    });

});