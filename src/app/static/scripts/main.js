import { AutoUpdater } from "./updater.js";
import { togglePopupMenu } from "./ui.js";
import { initUI } from "./ui.js";

window.addEventListener("load", () => {

    initUI();

    const systems = document.getElementsByClassName("system-container");

    if (systems.length > 0) {
        togglePopupMenu(systems[0].id);
    }

    const updater = new AutoUpdater(3000);
    updater.start();

});