let allData = [];  // store all records globally
let chartInstance = null; // keep track of chart so we can update it

document.addEventListener("DOMContentLoaded", () => {
    fetch("http://127.0.0.1:8000/prices?limit=50")
        .then(response => response.json())
        .then(data => {
            if (data.data && data.data.length > 0) {
                allData = data.data;  // save for search/filter

                // ✅ Populate state dropdown
                populateStates(allData);

                renderTableAndChart(allData);
            } else {
                showNoData();
            }
        })
        .catch(error => {
            console.error("Error fetching prices:", error);
            showError();
        });

    // 🔍 Search bar functionality
    const searchBar = document.getElementById("searchBar");
    if (searchBar) {
        searchBar.addEventListener("input", () => {
            applyFilters();
        });
    }

    // 🌍 State filter functionality
    const stateFilter = document.getElementById("stateFilter");
    if (stateFilter) {
        stateFilter.addEventListener("change", () => {
            applyFilters();
        });
    }
});

// ✅ Populate unique states in dropdown
function populateStates(data) {
    const stateFilter = document.getElementById("stateFilter");
    if (!stateFilter) return;

    const states = [...new Set(data.map(item => item.state))].sort();

    stateFilter.innerHTML = `<option value="all">All States</option>`;
    states.forEach(state => {
        const option = document.createElement("option");
        option.value = state;
        option.textContent = state;
        stateFilter.appendChild(option);
    });
}

// ✅ Combined filters (search + state)
function applyFilters() {
    const searchTerm = document.getElementById("searchBar")?.value.toLowerCase() || "";
    const selectedState = document.getElementById("stateFilter")?.value || "all";

    let filtered = allData.filter(item =>
        item.commodity.toLowerCase().includes(searchTerm)
    );

    if (selectedState !== "all") {
        filtered = filtered.filter(item => item.state === selectedState);
    }

    renderTableAndChart(filtered);
}

function renderTableAndChart(data) {
    const tableBody = document.querySelector("#priceTable tbody");
    tableBody.innerHTML = "";

    const labels = [];
    const prices = [];

    data.forEach((item, index) => {
        const row = document.createElement("tr");

        const price = parseInt(item.modal_price) || 0;
        prices.push(price);
        labels.push(item.commodity + " (" + item.market + ")");

        let trend = "→";
        if (index > 0) {
            if (price > prices[index - 1]) trend = "↑";
            else if (price < prices[index - 1]) trend = "↓";
        }

        row.innerHTML = `
            <td>${item.commodity}</td>
            <td>${item.market}</td>
            <td>${item.state}</td>
            <td>₹${item.min_price}</td>
            <td>₹${item.max_price}</td>
            <td>₹${item.modal_price}</td>
            <td>${trend}</td>
            <td>${item.date}</td>
        `;

        tableBody.appendChild(row);
    });

    // Destroy old chart before creating a new one
    const ctx = document.getElementById("priceChart").getContext("2d");
    if (chartInstance) chartInstance.destroy();

    chartInstance = new Chart(ctx, {
        type: "line",
        data: {
            labels: labels,
            datasets: [{
                label: "Modal Price (₹/quintal)",
                data: prices,
                borderColor: "green",
                backgroundColor: "rgba(0,128,0,0.1)",
                tension: 0.3,
                fill: true,
                pointRadius: 4,
                pointHoverRadius: 6
            }]
        },
        options: {
            responsive: false, // fixed size (scrollbar used in CSS)
            maintainAspectRatio: false,
            plugins: {
                legend: { position: "top" }
            },
            scales: {
                y: {
                    beginAtZero: false,
                    title: { display: true, text: "₹ per quintal" }
                },
                x: {
                    title: { display: true, text: "Commodity / Market" },
                    ticks: { autoSkip: false }
                }
            }
        }
    });
}

function showNoData() {
    const tableBody = document.querySelector("#priceTable tbody");
    const row = document.createElement("tr");
    row.innerHTML = `<td colspan="8">No data available</td>`;
    tableBody.appendChild(row);
}

function showError() {
    const tableBody = document.querySelector("#priceTable tbody");
    const row = document.createElement("tr");
    row.innerHTML = `<td colspan="8">Error loading data</td>`;
    tableBody.appendChild(row);
}
