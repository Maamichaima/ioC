import { showTab, initTabs } from "./tabs.js";
import { openFile } from "./files.js";
import { refreshAll } from "./refresh.js";
import { connect } from "./live.js";
import { initAsk } from "./ask.js";


// Wire up the page and start the dashboard.
initTabs(openFile);
initAsk()

showTab(location.hash === "#files" ? "files" : "overview", openFile);
refreshAll();
connect();

