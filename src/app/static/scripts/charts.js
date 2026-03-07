import { togglePopupMenu } from "./ui.js";

export const sensorCharts = {};

export function createSensorChart(sensorId, sensorData, containerId) {

    const container = document.getElementById(containerId);
    if (!container) return;

    let canvas = document.getElementById(`sensor-chart-${sensorId}`);

    if (!canvas) {
        canvas = document.createElement("canvas");
        canvas.id = `sensor-chart-${sensorId}`;
        canvas.style.width = "100%";
        canvas.style.height = "200px";
        container.appendChild(canvas);
    }

    const timestamps = [];
    const values = [];

    sensorData.forEach(point => {
        const value = parseFloat(point[0]);
        const timestamp = new Date(point[1]);

        if (!isNaN(value) && !isNaN(timestamp.getTime())) {
            timestamps.push(timestamp);
            values.push(value);
        }
    });

    if (sensorCharts[sensorId]) {
        sensorCharts[sensorId].destroy();
    }

    const ctx = canvas.getContext("2d");

    sensorCharts[sensorId] = new Chart(ctx, {
        type: "line",
        data: {
            datasets: [{
                label: `Sensor ${sensorId}`,
                data: timestamps.map((t, i) => ({
                    x: t,
                    y: values[i]
                })),
                borderColor: "rgb(75,192,192)",
                tension: 0.3,
                pointRadius: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    type: "time",
                    title: {
                        display: true,
                        text: "Time"
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: "Value"
                    }
                }
            }
        }
    });
}

export function showSensorChartModal(sensorId, sensorName, sensorData) {
    const modal = document.createElement('div');
    modal.style.position = 'fixed';
    modal.style.top = '0';
    modal.style.left = '0';
    modal.style.width = '100%';
    modal.style.height = '100%';
    modal.style.backgroundColor = 'rgba(0,0,0,0.8)';
    modal.style.display = 'flex';
    modal.style.justifyContent = 'center';
    modal.style.alignItems = 'center';
    modal.style.zIndex = '1000';

    createSensorChart(sensorId, sensorData, `modal-chart-container-${sensorId}`);

    // Depois, abrir o modal
    togglePopupMenu('sensor-chart-container-' + sensorId);
}

document.addEventListener("DOMContentLoaded", function () {

    if (!window.sensorData || !window.sensorMap) {
        console.warn("Dados de sensores não encontrados.");
        return;
    }

    console.log("Dados dos sensores carregados:", window.sensorData);

    for (const [systemId, sensors] of Object.entries(window.sensorMap)) {

        sensors.forEach(sensor => {

            const sensorId = sensor[0];

            if (
                window.sensorData[systemId] &&
                window.sensorData[systemId][sensorId]
            ) {

                try {

                    createSensorChart(
                        sensorId,
                        window.sensorData[systemId][sensorId],
                        `chart-container-${sensorId}`
                    );

                    console.log(`Gráfico inicializado para sensor ${sensorId}`);

                } catch (error) {

                    console.error(
                        `Erro ao criar gráfico para sensor ${sensorId}:`,
                        error
                    );
                }
            }
        });
    }
});

window.showSensorChart = function (sensorId, sensorName) {

    try {

        let systemId = null;

        for (const [sysId, sensors] of Object.entries(window.sensorMap)) {

            if (sensors.some(sensor => sensor[0] === sensorId)) {
                systemId = sysId;
                break;
            }

        }

        if (
            systemId &&
            window.sensorData[systemId] &&
            window.sensorData[systemId][sensorId]
        ) {

            showSensorChartModal(
                sensorId,
                sensorName,
                window.sensorData[systemId][sensorId]
            );

        } else {

            console.error("Dados do sensor não encontrados:", sensorId);
            alert("Dados do sensor não disponíveis para visualização.");

        }

    } catch (error) {

        console.error("Erro ao mostrar gráfico:", error);
        alert("Erro ao carregar gráfico.");

    }

};