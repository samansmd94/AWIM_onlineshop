(() => {
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const supportsScenes = CSS.supports("selector(:has(input:checked))");

  for (const showcase of document.querySelectorAll("[data-awim-scenes]")) {
    if (!supportsScenes) continue;
    const choices = Array.from(showcase.querySelectorAll('input[name="awim-scene"]'));
    const stage = showcase.querySelector(".awim-scene-stage");
    const steps = showcase.querySelector("[data-scene-steps]");
    const status = showcase.querySelector("[data-scene-status]");
    let active = choices.findIndex((choice) => choice.checked);

    function show(index, announce) {
      if (index === active) return;
      const previous = document.getElementById(choices[active].getAttribute("aria-controls"));
      stage.querySelector(".awim-scene-exit")?.remove();
      if (!reducedMotion.matches) {
        const outgoing = previous.querySelector(".awim-scene-visual").cloneNode(true);
        outgoing.classList.add("awim-scene-exit", "scene-" + choices[active].value);
        stage.append(outgoing);
        window.setTimeout(() => outgoing.remove(), 750);
      }
      active = index;
      choices[index].checked = true;
      if (announce) status.textContent = choices[index].labels[0].textContent.trim();
    }

    choices.forEach((choice, index) => {
      choice.addEventListener("change", () => { if (choice.checked) show(index, false); });
    });
    for (const button of steps.querySelectorAll("[data-scene-step]")) {
      button.addEventListener("click", () => {
        const index = (active + Number(button.dataset.sceneStep) + choices.length) % choices.length;
        show(index, true);
      });
    }
    steps.hidden = false;
    let frame = 0;
    const renderDepth = () => {
      frame = 0;
      const bounds = stage.getBoundingClientRect();
      const progress = reducedMotion.matches ? 0 : Math.min(1, Math.max(0, -bounds.top / bounds.height));
      stage.style.setProperty("--awim-background-depth", progress * 62 + "px");
      stage.style.setProperty("--awim-product-depth", progress * -104 + "px");
    };
    const queueDepth = () => { if (!frame) frame = requestAnimationFrame(renderDepth); };
    window.addEventListener("scroll", queueDepth, { passive: true });
    reducedMotion.addEventListener("change", queueDepth);
    queueDepth();
  }

  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        entry.target.classList.add("awim-revealed");
        observer.unobserve(entry.target);
      }
    }, { threshold: 0.12 });
    for (const section of document.querySelectorAll("[data-awim-reveal]")) observer.observe(section);
  }
})();
