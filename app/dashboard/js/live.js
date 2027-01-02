import { $ } from "./dom.js";
import { addActivity } from "./activity.js";
import { refreshAll, scheduleRefresh } from "./refresh.js";

function setLive(on) {
  $("#live").classList.toggle("on", on);
  $("#live-text").textContent = on ? "Live" : "Offline";
}

export function connect() {
  // EventSource reconnects automatically if the connection is interrupted.
  const eventSource = new EventSource("/events");

  eventSource.onopen = () => {
    setLive(true);
    refreshAll();
  };

  eventSource.onmessage = (event) => {
    const activityEvent = JSON.parse(event.data);
    addActivity(activityEvent);
    scheduleRefresh(activityEvent);
  };

  eventSource.onerror = () => {
    setLive(false);
  };
}
