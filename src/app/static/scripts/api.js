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

export async function deleteSystem(systemId) {
    try {
        const response = await fetch(`/system/delete/${systemId}`, {
            method: "DELETE"
        });

        if (!response.ok) {
            throw new Error("Failed to delete system");
        }

        console.log("System deleted");

        // recarrega a página
        location.reload();

    } catch (error) {
        console.error("Error deleting system:", error);
        alert("Error deleting system");
    }
}