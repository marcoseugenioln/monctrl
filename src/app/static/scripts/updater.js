import { getSensors, getEffectors } from "./api.js";
import { updateSensors, updateEffectors, AppState } from "./state.js";
import { renderSensors, renderEffectors } from "./ui.js";

export class AutoUpdater {

    constructor(interval = 3000) {
        this.interval = interval;
    }

    start() {
        this.loop();
    }

    async loop() {

        while (true) {

            try {

                const sensors = await getSensors();
                updateSensors(sensors);
                renderSensors(AppState.sensors);

                const effectors = await getEffectors();
                updateEffectors(effectors);
                renderEffectors(AppState.effectors);

            } catch (error) {

                console.error("Updater error:", error);

            }

            await new Promise(r => setTimeout(r, this.interval));
        }
    }
}