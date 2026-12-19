globalThis.gettext ??= message => message;
(() => {
  const preference = matchMedia("(prefers-reduced-motion: reduce)");
  const root = document.documentElement;
  const clamp = (value) => Math.min(1, Math.max(0, value));
  const ease = (value) => value * value * (3 - 2 * value);
  let frame = 0;
  let scenes = [];
  let measured = false;
  let resizeObserver;
  let historySwitcher;

  function prepare() {
    scenes = [...document.querySelectorAll("[data-motion-scene]")].map((element) => ({
      element,
      type: element.dataset.motionScene,
      poses: [...element.querySelectorAll("[data-experience-at]")].map((picture) => ({
        picture,
        image: picture.querySelector("img"),
        start: Number(picture.dataset.experienceAt),
      })),
    }));
    root.classList.toggle("awim-interactive", !preference.matches);
    if (preference.matches) {
      root.style.removeProperty("--logo-open");
      for (const { element, poses } of scenes) {
        element.style.removeProperty("--progress");
        element.style.removeProperty("--discovery");
        for (const { picture } of poses) picture.removeAttribute("style");
      }
    }
    resizeObserver?.disconnect();
    if (typeof ResizeObserver === "function") {
      resizeObserver ??= new ResizeObserver(refresh);
      const header = document.querySelector(".glass-header");
      if (header) resizeObserver.observe(header);
      for (const { element } of scenes) {
        if (element.dataset.motionScene !== "tile") resizeObserver.observe(element);
      }
    }
    refresh();
  }

  function refresh() {
    measured = false;
    for (const scene of scenes) scene.progress = undefined;
    schedule();
  }

  function schedule() {
    if (!frame) frame = requestAnimationFrame(render);
  }

  function renderStory(scene, progress) {
    const poses = scene.poses.filter(({ image }) => image.complete && image.naturalWidth);
    const next = poses.findIndex(({ start }) => start > progress);
    const previousPose = poses[next < 0 ? poses.length - 1 : Math.max(0, next - 1)];
    const nextPose = next > 0 ? poses[next] : undefined;
    const blend = nextPose ? ease(clamp((progress - nextPose.start + .12) / .12)) : 0;

    for (const pose of scene.poses) {
      const opacity = pose === previousPose ? 1 - blend : pose === nextPose ? blend : 0;
      pose.picture.style.setProperty("--pose-opacity", opacity);
    }
    scene.element.style.setProperty("--discovery", ease(clamp((progress - .64) / .36)));
  }

  function render() {
    frame = 0;
    const top = window.scrollY;
    if (!measured) {
      const header = document.querySelector(".glass-header");
      const headerHeight = header?.getBoundingClientRect().height ?? 0;
      root.style.setProperty("--motion-header", `${headerHeight}px`);
      const viewport = window.innerHeight;
      for (const scene of scenes) {
        const bounds = scene.element.getBoundingClientRect();
        const inset = Number.parseFloat(getComputedStyle(scene.element.firstElementChild).top);
        scene.start = top + bounds.top - (scene.type === "tile" ? viewport : (
          Number.isFinite(inset) ? inset : headerHeight
        ));
        scene.length = Math.max(1, scene.type === "tile"
          ? viewport + bounds.height
          : bounds.height - scene.element.firstElementChild.offsetHeight);
      }
      measured = true;
    }
    if (preference.matches) return;
    root.style.setProperty("--logo-open", ease(clamp(top / 360)));
    for (const scene of scenes) {
      const progress = clamp((top - scene.start) / scene.length);
      if (progress === scene.progress) continue;
      scene.progress = progress;
      scene.element.style.setProperty("--progress", progress);
      if (scene.type === "story") renderStory(scene, progress);
    }
  }

  function setupSwitcher(switcher) {
    if (!switcher || switcher.dataset.ready) return;
    switcher.dataset.ready = "true";
    const content = switcher.querySelector("[data-hero-content]");
    const status = switcher.querySelector("[data-hero-status]");
    const choices = [...switcher.querySelectorAll("[data-hero-choice]")];
    const templates = new Map([...switcher.querySelectorAll("[data-hero-template]")]
      .map((template) => [template.dataset.heroTemplate, template]));
    const keys = choices.map((link) => link.dataset.heroChoice);
    let active = "brand";
    let requested = active;
    let version = 0;
    let transition;
    switcher.querySelector(".awim-hero-steps").hidden = false;

    function resetPosition() {
      const header = document.querySelector(".glass-header");
      const top = window.scrollY + switcher.getBoundingClientRect().top -
        (header?.getBoundingClientRect().height ?? 0);
      window.scrollTo({ top: Math.max(0, top), behavior: "instant" });
    }

    async function select(key, updateHistory, reset) {
      if (!templates.has(key)) return;
      const selection = ++version;
      requested = key;
      transition?.cancel();
      if (key === active) {
        content.removeAttribute("aria-busy");
        status.textContent = "";
        if (reset) resetPosition();
        return;
      }
      content.setAttribute("aria-busy", "true");
      const incoming = templates.get(key).content.cloneNode(true);
      try {
        const essential = [...incoming.querySelectorAll("img:not([fetchpriority=low])")];
        await Promise.all(essential.map((image) => {
          const preload = new Image();
          if (image.srcset) {
            preload.sizes = image.sizes;
            preload.srcset = image.srcset;
          }
          const source = image.parentElement.querySelector("source");
          if (source && matchMedia(source.media).matches) preload.src = source.srcset;
          else preload.src = image.src;
          return preload.decode();
        }));
      } catch {
        if (selection !== version || !switcher.isConnected) return;
        content.removeAttribute("aria-busy");
        requested = active;
        status.textContent = gettext("Images for this department could not be loaded. Use the department link to browse.");
        if (!status.querySelector("a")) {
          const fallback = choices[keys.indexOf(key)].cloneNode(true);
          status.append(" ", fallback);
        }
        status.classList.remove("sr-only");
        return;
      }
      if (selection !== version || !switcher.isConnected) return;
      const focusedLink = content.contains(document.activeElement);
      content.replaceChildren(incoming);
      active = key;
      const current = choices[keys.indexOf(key)];
      for (const choice of choices) {
        if (choice === current) choice.setAttribute("aria-current", "true");
        else choice.removeAttribute("aria-current");
      }
      if (focusedLink) current.focus({ preventScroll: true });
      if (updateHistory) {
        const url = new URL(location.href);
        url.hash = key === "brand" ? "" : `scene-${key}`;
        if (url.href !== location.href) history.pushState(null, "", url);
      }
      content.removeAttribute("aria-busy");
      status.classList.add("sr-only");
      status.textContent = current.textContent.trim();
      prepare();
      if (reset) resetPosition();
      if (!preference.matches && typeof content.animate === "function") {
        transition = content.animate(
          [{ opacity: .85 }, { opacity: 1 }],
          { duration: 150, easing: "ease-out" },
        );
      }
    }

    switcher.addEventListener("click", (event) => {
      const choice = event.target.closest("[data-hero-choice]");
      if (choice && choices.includes(choice) && event.button === 0 &&
          !event.altKey && !event.ctrlKey && !event.metaKey && !event.shiftKey) {
        event.preventDefault();
        select(choice.dataset.heroChoice, true, true);
      }
      const step = event.target.closest("[data-hero-step]");
      if (!step) return;
      const index = (keys.indexOf(requested) + Number(step.dataset.heroStep) + keys.length) % keys.length;
      select(keys[index], true, true);
    });

    function syncHistory() {
      if (!switcher.isConnected) return;
      const hash = location.hash;
      if (hash.startsWith("#scene-")) select(hash.slice(7), false, true);
      else if (!hash) select("brand", false, false);
    }

    historySwitcher = syncHistory;

    syncHistory();
  }

  function initialize() {
    setupSwitcher(document.querySelector("[data-hero-switcher]"));
    prepare();
  }

  addEventListener("scroll", schedule, { passive: true });
  addEventListener("resize", refresh, { passive: true });
  addEventListener("pageshow", refresh);
  addEventListener("popstate", () => historySwitcher?.());
  preference.addEventListener("change", prepare);
  document.fonts?.ready.then(refresh);
  document.addEventListener("htmx:afterSettle", initialize);
  document.addEventListener("htmx:historyRestore", initialize);
  document.addEventListener("load", (event) => {
    if (event.target instanceof HTMLImageElement && event.target.closest("[data-experience-at]")) {
      refresh();
    }
  }, true);
  initialize();
})();
