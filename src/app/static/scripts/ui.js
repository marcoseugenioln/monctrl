import { createSensorChart } from "./charts.js";
import { showSensorChartModal } from "./charts.js"; 
import { deleteSystem } from "./api.js"

export function renderSensorCharts(sensorId, historyData){

    createSensorChart(
        sensorId,
        historyData,
        `chart-container-${sensorId}`
    );

}

export function renderSensors(sensors) {

    for (const [id, data] of Object.entries(sensors)) {

        const valueElement = document.querySelector(
            `.sensor-value[data-sensor-id="${id}"]`
        );

        const timeElement = document.querySelector(
            `.datetime[data-sensor-id="${id}"]`
        );

        if (valueElement) {
            valueElement.textContent =
                data.value !== undefined ? data.value.toFixed(2) : "0.00";
        }

        if (timeElement && data.timestamp) {
            const date = new Date(data.timestamp);

            timeElement.textContent = date.toLocaleString();;
        }
    }
}

export function renderEffectors(effectors) {

    for (const [id, data] of Object.entries(effectors)) {

        const wrapper = document.querySelector(
            `.effector-status-wrapper[data-effector-id="${id}"]`
        );
        

        if (!wrapper) continue;

        const onElement = wrapper.querySelector(".effector-on");
        const offElement = wrapper.querySelector(".effector-off");

        if (data.power_on) {
            onElement.style.display = "block";
            offElement.style.display = "none";
        } else {
            onElement.style.display = "none";
            offElement.style.display = "block";
        }

        const timeElement = document.querySelector(
            `.datetime[data-effector-id="${id}"]`
        );

        if (timeElement && data.last_request) {
            const date = new Date(data.last_request);

            timeElement.textContent = date.toLocaleString();
        }
    }
}

export function togglePopupMenu(div_id) {
    const element = document.getElementById(div_id);
    const currentDisplay = window.getComputedStyle(element).display;

    if (currentDisplay === "none") {
        element.style.display = "block";
    } else {
        element.style.display = "none";
    }    
}

export function scheduleCheckboxChanged(effector_id) {
    const schedule_checkbox = document.getElementById('schedule-checkbox-' + effector_id);
    const bound_checkbox = document.getElementById('bound-checkbox-' + effector_id);
    const on_time_field = document.getElementById('on-time-' + effector_id);
    const off_time_field = document.getElementById('off-time-' + effector_id);

    if(schedule_checkbox.checked){
        bound_checkbox.checked = false;
        bound_checkbox.disabled = true;
        on_time_field.disabled = false;
        off_time_field.disabled = false;
    } else {
        bound_checkbox.disabled = false;
        on_time_field.disabled = true;
        off_time_field.disabled = true;
    }
}

export function boundCheckboxChanged(effector_id) {
    const schedule_checkbox = document.getElementById('schedule-checkbox-' + effector_id);
    const bound_checkbox = document.getElementById('bound-checkbox-' + effector_id);
    const sensor_id_field = document.getElementById('bounded-sensor-id-' + effector_id);
    const threshold_field = document.getElementById('threshold-' + effector_id);

    if(bound_checkbox.checked){
        schedule_checkbox.checked = false;
        schedule_checkbox.disabled = true;
        sensor_id_field.disabled = false;
        threshold_field.disabled = false;
    } else {
        schedule_checkbox.disabled = false;
        sensor_id_field.disabled = true;
        threshold_field.disabled = true;
    }
}

export function initUI() {

    document.addEventListener("click", (event) => {

        const button = event.target.closest("[data-action]");

        if (!button) return;

        const action = button.dataset.action;

        switch (action) {
            case "toggle":
                const target = button.dataset.target;
                togglePopupMenu(target);
                break;
        
            case "plot":
                const sensorId = button.dataset.sensorId;
                const sensorName = button.dataset.sensorName;
                const sensorData = JSON.parse(button.dataset.sensorData);
                showSensorChartModal(sensorId, sensorName, sensorData);
                break;

            case "bounded-checkbox-changed":
                boundCheckboxChanged(button.dataset.target);
                break;

            case "scheduled-checkbox-changed":
                scheduleCheckboxChanged(button.dataset.target);
                break;

            case "delete-system":
                deleteSystem(button.dataset.target);

            default:
                break;
        }
    });
}