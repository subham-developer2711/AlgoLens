let uploadedFile = null;

window.addEventListener("DOMContentLoaded", () => {

    const fileInput = document.getElementById("fileInput");

    fileInput.addEventListener("change", function (e) {
        uploadedFile = e.target.files[0];

        console.log("File selected:", uploadedFile);

        document.getElementById("fileName").innerText =
            uploadedFile ? uploadedFile.name : "No file selected";
    });

});

let categoryChart, timeChart, scoreChart;

function generateStats() {

    if (!uploadedFile) {
        alert("Upload file first");
        return;
    }

    let formData = new FormData();
    formData.append("file", uploadedFile);

    fetch("/upload", {
        method: "POST",
        body: formData
    })
    .then(async res => {
    const text = await res.text();
    try {
        return JSON.parse(text);
    } catch (e) {
        console.log("RAW RESPONSE:", text);
        throw new Error("Invalid JSON from backend");
    }
})
    .then(data => {

        console.log("BACKEND DATA:", data);

        document.getElementById("dashboard").classList.remove("hidden");

        document.getElementById("dominant").innerText = data.dominant_category || "N/A";
        document.getElementById("doom").innerText = data.doom_score || 0;
        document.getElementById("productivity").innerText = data.productivity_score || 0;
        document.getElementById("suggestion").innerText = data.recommendation || "N/A";

        renderCharts(data);
    })
    .catch(err => {
        console.log("Frontend error:", err);
        alert("Backend failed. Check console.");
    });
}


// ---------------------------
// SAFE CHART RENDERING
// ---------------------------
function renderCharts(data) {

    // SAFE EXTRACT (never undefined)
    const categoryData = (data && data.category_distribution) ? data.category_distribution : {};
    const timeData = (data && data.time_distribution) ? data.time_distribution : {};

    // destroy safely
    if (window.categoryChart && typeof window.categoryChart.destroy === "function") {
        window.categoryChart.destroy();
    }

    if (window.timeChart && typeof window.timeChart.destroy === "function") {
        window.timeChart.destroy();
    }

    if (window.scoreChart && typeof window.scoreChart.destroy === "function") {
        window.scoreChart.destroy();
    }

    // CATEGORY CHART
    window.categoryChart = new Chart(document.getElementById("categoryChart"), {
        type: "pie",
        data: {
            labels: Object.keys(categoryData),
            datasets: [{
                data: Object.values(categoryData)
            }]
        }
    });

    // TIME CHART
    window.timeChart = new Chart(document.getElementById("timeChart"), {
        type: "bar",
        data: {
            labels: Object.keys(timeData),
            datasets: [{
                label: "Usage(in mins)",
                data: Object.values(timeData)
            }]
        }
    });

    // SCORE CHART
    window.scoreChart = new Chart(document.getElementById("scoreChart"), {
        type: "bar",
        data: {
            labels: ["Productivity", "Doom"],
            datasets: [{
                label: "Productivity vs Doom",
                data: [
                    data.productivity_score || 0,
                    data.doom_score || 0
                ]
            }]
        }
    });
}

function downloadReport() {

    const dashboard = document.getElementById("dashboard");

    html2canvas(dashboard).then(canvas => {

        // convert dashboard to image
        const imgData = canvas.toDataURL("image/png");

        // download image
        const a = document.createElement("a");
        a.href = imgData;
        a.download = "algolens-dashboard.png";
        a.click();

        // ALSO save JSON data (optional but nice)
        const data = {
            dominant: document.getElementById("dominant").innerText,
            productivity: document.getElementById("productivity").innerText,
            doom: document.getElementById("doom").innerText,
            suggestion: document.getElementById("suggestion").innerText
        };

        const blob = new Blob([JSON.stringify(data, null, 2)], {
            type: "application/json"
        });

        const url = URL.createObjectURL(blob);

        const b = document.createElement("a");
        b.href = url;
        b.download = "algolens-data.json";
        b.click();

        URL.revokeObjectURL(url);
    });
}