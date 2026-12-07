
(function () {
    "use strict";

    const LOCAL_HOSTS = ["localhost", "127.0.0.1"];
    const isLocal = LOCAL_HOSTS.includes(window.location.hostname);

    const params = new URLSearchParams(window.location.search);

    let apiBase = "https://scampause-api.onrender.com";
    let useMock = false;

    // Local development settings
    if (isLocal) {
        apiBase = "http://127.0.0.1:5000";

        const requestedApi = params.get("api");

        if (requestedApi) {
            try {
                const url = new URL(requestedApi);

                if (
                    LOCAL_HOSTS.includes(url.hostname) &&
                    ["http:", "https:"].includes(url.protocol)
                ) {
                    apiBase = url.origin;
                }
            } catch (error) {
                console.warn("Invalid local API URL.");
            }
        }

        // Local development uses mock mode by default.
        // Add ?mock=0 to connect to the real local Flask API.
        useMock = params.get("mock") !== "0";
    }

    window.SCAMPAUSE_API_BASE_URL = apiBase;
    window.SCAMPAUSE_USE_MOCK = useMock;

    console.log("ScamPause API:", apiBase);
    console.log("Mock mode:", useMock);
})();
