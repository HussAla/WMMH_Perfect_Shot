(function () {
  const WS_BASE = `wss://${window.location.hostname || "localhost"}:6767`;
  const CUE_ROUTE = "/cue";
  const POWER_ROUTE = "/power";
  const SHOOT_ROUTE = "/shoot";
  const PAGE_ROUTE = "/page";
  const RECONNECT_DELAY_MS = 1200;
  const CUE_SEND_INTERVAL_MS = 35;
  const POWER_SEND_INTERVAL_MS = 35;

  const pages = Array.from(document.querySelectorAll("[data-page]"));
  const pageButtons = Array.from(
    document.querySelectorAll("[data-page-target]"),
  );
  const statusNodes = Array.from(
    document.querySelectorAll("[data-connection-status]"),
  );
  const angleLabel = document.querySelector("[data-angle-label]");
  const gyroButton = document.querySelector("[data-gyro-button]");
  const powerWidget = document.querySelector("[data-power-widget]");
  const powerHandle = document.querySelector("[data-power-handle]");
  const powerLabel = document.querySelector("[data-power-label]");

  const channels = new Map();
  let currentPage = "main";
  let currentAngle = 0;
  let currentPower = 0;
  let lastCueSentAt = 0;
  let lastPowerSentAt = 0;
  let activePowerPointerId = null;
  let gyroStarted = false;
  let lastGyroAngle = null;
  let gyroZeroAlpha = null;

  // needed some math functions and i didnt want to pull math libraries in just for this lol
  function clamp(value, min, max) {
    return Math.min(Math.max(value, min), max);
  }

  function roundFloat(value, digits) {
    const scale = 10 ** digits;
    return Math.round(value * scale) / scale;
  }

  function setStatus(text, state) {
    statusNodes.forEach((node) => {
      node.textContent = text;
      node.classList.toggle("is-connected", state === "connected");
      node.classList.toggle("is-offline", state === "offline");
    });
  }

  function openChannel(route, onMessage) {
    const existing = channels.get(route);
    if (
      existing &&
      (existing.socket.readyState === WebSocket.OPEN ||
        existing.socket.readyState === WebSocket.CONNECTING)
    ) {
      if (onMessage) {
        existing.subscribers.add(onMessage);
      }
      return existing;
    }

    const channel = {
      route,
      queue: [],
      reconnectTimer: null,
      socket: null,
      subscribers: new Set(onMessage ? [onMessage] : []),
    };

    function connect() {
      const socket = new WebSocket(`${WS_BASE}${route}`);
      channel.socket = socket;
      setStatus("Connecting", "pending");

      socket.addEventListener("open", () => {
        setStatus("Connected", "connected");
        while (
          channel.queue.length > 0 &&
          socket.readyState === WebSocket.OPEN
        ) {
          socket.send(channel.queue.shift());
        }
      });

      socket.addEventListener("close", () => {
        setStatus("Offline", "offline");
        channel.reconnectTimer = window.setTimeout(connect, RECONNECT_DELAY_MS);
      });

      socket.addEventListener("error", () => {
        setStatus("Offline", "offline");
      });

      socket.addEventListener("message", (event) => {
        // handles messages comming from the server.py
        channel.subscribers.forEach((subscriber) => subscriber(event));
      });
    }

    connect();
    channels.set(route, channel);
    return channel;
  }

  function send(route, payload) {
    const channel = openChannel(route);
    const message = JSON.stringify(payload);

    if (channel.socket && channel.socket.readyState === WebSocket.OPEN) {
      channel.socket.send(message);
      return true;
    }

    channel.queue = channel.queue.slice(-8);
    channel.queue.push(message);
    return false;
  }

  function sendCue(angle, force) {
    const now = performance.now();
    if (!force && now - lastCueSentAt < CUE_SEND_INTERVAL_MS) {
      return;
    }

    lastCueSentAt = now;
    send(CUE_ROUTE, { angle: roundFloat(angle, 3) });
  }

  function sendShoot(power) {
    send(SHOOT_ROUTE, { power: roundFloat(clamp(power, 0, 1), 3) });
  }

  function sendPower(power, force) {
    const now = performance.now();
    if (!force && now - lastPowerSentAt < POWER_SEND_INTERVAL_MS) {
      return;
    }

    lastPowerSentAt = now;
    send(POWER_ROUTE, { power: roundFloat(clamp(power, 0, 1), 3) });
  }

  function goTo(pageName) {
    // fires every change of page
    if (pageName !== "main" && pageName !== "controller") {
      return;
    }

    currentPage = pageName;
    pages.forEach((page) => {
      page.classList.toggle("is-active", page.dataset.page === pageName);
    });
    window.location.hash = pageName === "main" ? "" : pageName;

    if (pageName === "controller") {
      requestGyro();
    }
  }

  function setAngle(angle, force) {
    currentAngle = normalizeAngle(angle);
    angleLabel.textContent = `${Math.round(currentAngle)} deg`;
    sendCue(currentAngle, force);
  }

  function normalizeAngle(angle) {
    return ((((angle + 180) % 360) + 360) % 360) - 180;
  }

  function angleFromDeviceOrientation(event) {
    const alpha = Number(event.alpha);
    if (!Number.isFinite(alpha)) {
      return null;
    }

    if (gyroZeroAlpha === null) {
      gyroZeroAlpha = alpha;
    }

    return alpha - gyroZeroAlpha;
  }

  function handleDeviceOrientation(event) {
    const angle = angleFromDeviceOrientation(event);
    if (angle === null) {
      return;
    }

    const cueAngle = normalizeAngle(angle);
    if (lastGyroAngle !== null && Math.abs(cueAngle - lastGyroAngle) < 0.5) {
      return;
    }

    lastGyroAngle = cueAngle;
    setAngle(cueAngle, false);
  }

  async function requestGyro() {
    if (gyroStarted || !("DeviceOrientationEvent" in window)) {
      return;
    }

    const permissionRequester = DeviceOrientationEvent.requestPermission;
    if (typeof permissionRequester === "function") {
      try {
        const permission = await permissionRequester.call(
          DeviceOrientationEvent,
        );
        if (permission !== "granted") {
          return;
        }
      } catch {
        return;
      }
    }

    window.addEventListener("deviceorientation", handleDeviceOrientation, true);
    gyroStarted = true;
    gyroButton?.classList.add("is-ready");
  }

  function setPower(power, force) {
    currentPower = clamp(power, 0, 1);
    powerLabel.textContent = `${Math.round(currentPower * 100)}%`;

    const left = 18;
    const right = 80;
    const xPercent = left + (right - left) * currentPower;
    powerHandle.style.left = `${xPercent}%`;
    sendPower(currentPower, force);
  }

  function updatePowerFromPoint(clientX) {
    const rect = powerWidget.getBoundingClientRect();
    const left = rect.left + rect.width * 0.18;
    const right = rect.left + rect.width * 0.8;
    setPower(clamp((clientX - left) / (right - left), 0, 1));
  }

  function finishPowerGesture(clientX) {
    if (Number.isFinite(clientX)) {
      updatePowerFromPoint(clientX);
    }

    sendShoot(currentPower);
    activePowerPointerId = null;
    powerWidget.classList.remove("is-dragging");
    setPower(0, true);
  }

  function cancelPowerGesture() {
    activePowerPointerId = null;
    powerWidget.classList.remove("is-dragging");
    setPower(0, true);
  }

  function bindPowerEvents() {
    powerWidget.addEventListener("pointerdown", (event) => {
      activePowerPointerId = event.pointerId;
      if (typeof powerWidget.setPointerCapture === "function") {
        powerWidget.setPointerCapture(event.pointerId);
      }
      powerWidget.classList.add("is-dragging");
      updatePowerFromPoint(event.clientX);
    });

    window.addEventListener("pointermove", (event) => {
      if (event.pointerId !== activePowerPointerId) {
        return;
      }

      updatePowerFromPoint(event.clientX);
    });

    window.addEventListener("pointerup", (event) => {
      if (event.pointerId !== activePowerPointerId) {
        return;
      }

      finishPowerGesture(event.clientX);
    });

    window.addEventListener("pointercancel", (event) => {
      if (event.pointerId === activePowerPointerId) {
        cancelPowerGesture();
      }
    });
  }

  function bindEvents() {
    pageButtons.forEach((button) => {
      button.addEventListener("click", () => goTo(button.dataset.pageTarget));
    });
    gyroButton?.addEventListener("click", requestGyro);

    bindPowerEvents();

    window.addEventListener("hashchange", () => {
      const hashPage = window.location.hash.replace("#", "");
      if (hashPage === "controller" || hashPage === "main") {
        goTo(hashPage);
      }
    });

    window.addEventListener("message", (event) => {
      const data = event.data || {};
      if (
        data.type === "ipad-client:page" &&
        (data.page === "main" || data.page === "controller")
      ) {
        goTo(data.page);
      }
    });
  }

  function bindPageSocket() {
    openChannel(PAGE_ROUTE, (event) => {
      try {
        const data = JSON.parse(event.data);
        const page = data.page || data.target || data.name;

        if (data.type === "page" || data.action === "page" || page) {
          goTo(page);
        }
      } catch {
        if (event.data === "main" || event.data === "controller") {
          goTo(event.data);
        }
      }
    });
  }

  function init() {
    bindEvents();
    openChannel(CUE_ROUTE);
    openChannel(POWER_ROUTE);
    openChannel(SHOOT_ROUTE);
    bindPageSocket();
    setAngle(0, false);
    setPower(0, true);

    const initialPage = window.location.hash.replace("#", "");
    goTo(initialPage === "controller" ? "controller" : "main");

    window.iPadClient = {
      goTo,
      showPage: goTo,
      resetGyro: () => {
        gyroZeroAlpha = null;
        lastGyroAngle = null;
        setAngle(0, true);
      },
      setAngle: (angle) => setAngle(Number(angle), true),
      shoot: (power) => sendShoot(Number(power)),
      getState: () => ({
        page: currentPage,
        angle: currentAngle,
        power: currentPower,
      }),
    };
  }

  init();
})();
