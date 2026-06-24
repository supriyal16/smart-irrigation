document.addEventListener("DOMContentLoaded", () => {
    if (!window.CHART_DATA) {
        return;
    }

    const data = window.CHART_DATA;

    const green = "#22c55e";
    const greenSoft = "rgba(34, 197, 94, 0.3)";
    const blue = "#38bdf8";
    const blueSoft = "rgba(56, 189, 248, 0.3)";
    const violet = "#a855f7";
    const violetSoft = "rgba(168, 85, 247, 0.3)";

    const moistureCtx = document.getElementById("soilMoistureChart");
    if (moistureCtx) {
        const values = data.soil_moisture || [];
        if (values.length > 0) {
            const bins = 8;
            const minVal = Math.min(...values);
            const maxVal = Math.max(...values);
            const range = maxVal - minVal || 1;
            const binSize = range / bins;

            const counts = new Array(bins).fill(0);
            const labels = [];

            for (let i = 0; i < bins; i++) {
                const start = minVal + i * binSize;
                const end = start + binSize;
                labels.push(`${start.toFixed(1)} – ${end.toFixed(1)}`);
            }

            values.forEach((v) => {
                const index = Math.min(
                    bins - 1,
                    Math.floor((v - minVal) / binSize)
                );
                counts[index] += 1;
            });

            new Chart(moistureCtx, {
                type: "bar",
                data: {
                    labels,
                    datasets: [
                        {
                            label: "Count of Samples",
                            data: counts,
                            backgroundColor: greenSoft,
                            borderColor: green,
                            borderWidth: 1.5,
                            borderRadius: 6,
                        },
                    ],
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: { display: false },
                        title: {
                            display: false,
                        },
                    },
                    scales: {
                        x: {
                            ticks: { color: "#9ca3af" },
                            grid: { color: "rgba(55,65,81,0.4)" },
                        },
                        y: {
                            beginAtZero: true,
                            ticks: { color: "#9ca3af" },
                            grid: { color: "rgba(55,65,81,0.4)" },
                        },
                    },
                },
            });
        }
    }

    const tempCtx = document.getElementById("tempIrrigationChart");
    if (tempCtx) {
        new Chart(tempCtx, {
            type: "line",
            data: {
                labels: data.temp_labels || [],
                datasets: [
                    {
                        label: "Average Irrigation Requirement (0–1)",
                        data: data.temp_irrigation_rates || [],
                        borderColor: blue,
                        backgroundColor: blueSoft,
                        borderWidth: 2,
                        tension: 0.3,
                        fill: true,
                        pointRadius: 3,
                        pointHoverRadius: 5,
                    },
                ],
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { display: false },
                },
                scales: {
                    x: {
                        ticks: { color: "#9ca3af" },
                        grid: { color: "rgba(55,65,81,0.4)" },
                    },
                    y: {
                        beginAtZero: true,
                        max: 1,
                        ticks: { color: "#9ca3af" },
                        grid: { color: "rgba(55,65,81,0.4)" },
                    },
                },
            },
        });
    }

    const humCtx = document.getElementById("humidityIrrigationChart");
    if (humCtx) {
        new Chart(humCtx, {
            type: "line",
            data: {
                labels: data.hum_labels || [],
                datasets: [
                    {
                        label: "Average Irrigation Requirement (0–1)",
                        data: data.hum_irrigation_rates || [],
                        borderColor: violet,
                        backgroundColor: violetSoft,
                        borderWidth: 2,
                        tension: 0.3,
                        fill: true,
                        pointRadius: 3,
                        pointHoverRadius: 5,
                    },
                ],
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { display: false },
                },
                scales: {
                    x: {
                        ticks: { color: "#9ca3af" },
                        grid: { color: "rgba(55,65,81,0.4)" },
                    },
                    y: {
                        beginAtZero: true,
                        max: 1,
                        ticks: { color: "#9ca3af" },
                        grid: { color: "rgba(55,65,81,0.4)" },
                    },
                },
            },
        });
    }

    const corrCtx = document.getElementById("correlationHeatmap");
    if (corrCtx) {
        const labels = data.corr_labels || [];
        const matrix = data.corr_matrix || [];

        const flattened = matrix.flat();
        if (flattened.length === 0) {
            return;
        }

        function corrToColor(v) {
            const t = (v + 1) / 2;
            const r = Math.round(56 + (16 - 56) * t);
            const g = Math.round(189 + (185 - 189) * t);
            const b = Math.round(248 + (129 - 248) * t);
            return `rgba(${r}, ${g}, ${b}, 0.9)`;
        }

        const heatmapPlugin = {
            id: "heatmapBackground",
            beforeDatasetsDraw(chart) {
                const { ctx, chartArea: { left, top, width, height } } = chart;
                const xCount = labels.length;
                const yCount = labels.length;

                const cellWidth = width / xCount;
                const cellHeight = height / yCount;

                ctx.save();
                for (let i = 0; i < yCount; i++) {
                    for (let j = 0; j < xCount; j++) {
                        const v = matrix[i][j];
                        const x = left + j * cellWidth;
                        const y = top + i * cellHeight;
                        ctx.fillStyle = corrToColor(v);
                        ctx.fillRect(x, y, cellWidth, cellHeight);
                    }
                }
                ctx.restore();
            },
        };

        new Chart(corrCtx, {
            type: "scatter",
            data: {
                labels,
                datasets: [
                    {
                        label: "",
                        data: [],
                    },
                ],
            },
            options: {
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            title: (tooltipItems) => {
                                const item = tooltipItems[0];
                                const xIndex = item.parsed.x;
                                const yIndex = item.parsed.y;
                                if (
                                    xIndex >= 0 && xIndex < labels.length &&
                                    yIndex >= 0 && yIndex < labels.length
                                ) {
                                    return `${labels[yIndex]} vs ${labels[xIndex]}`;
                                }
                                return "";
                            },
                            label: () => "",
                        },
                    },
                },
                scales: {
                    x: {
                        type: "category",
                        labels,
                        ticks: { color: "#9ca3af" },
                        grid: { display: false },
                    },
                    y: {
                        type: "category",
                        labels,
                        ticks: { color: "#9ca3af" },
                        grid: { display: false },
                        reverse: true,
                    },
                },
            },
            plugins: [heatmapPlugin],
        });
    }
});

