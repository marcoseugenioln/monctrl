export async function getSensors() {
    const response = await fetch('/sensor/status');
    if (!response.ok) {
        throw new Error("Failed to fetch sensors");
    }
    return await response.json();
}

export async function getEffectors() {
    const response = await fetch('/effector/status');
    if (!response.ok) {
        throw new Error("Failed to fetch effectors");
    }
    return await response.json();
}