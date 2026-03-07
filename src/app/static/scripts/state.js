export const AppState = {
    sensors: {},
    effectors: {}
};

export function updateSensors(newData) {
    AppState.sensors = newData;
}

export function updateEffectors(newData) {
    AppState.effectors = newData;
}