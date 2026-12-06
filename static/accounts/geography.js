for (const form of document.querySelectorAll("[data-city-endpoint]")) {
  const province = form.elements.province;
  const city = form.elements.city;
  const status = form.querySelector("[data-city-status]");
  const recovery = form.querySelector("[data-city-recovery]");
  if (!province || !city || !status || !recovery || !window.fetch || !window.AbortController) continue;
  let pending;
  city.disabled = !province.value;

  province.addEventListener("change", async () => {
    pending?.abort();
    recovery.hidden = true;
    recovery.disabled = true;
    city.replaceChildren(new Option("ابتدا استان را انتخاب کنید", ""));
    city.disabled = true;
    status.textContent = "";
    if (!province.value) return;

    const controller = new AbortController();
    pending = controller;
    status.textContent = "در حال دریافت شهرها…";
    try {
      const url = form.dataset.cityEndpoint.replace("/0/cities/", "/" + province.value + "/cities/");
      const response = await fetch(url, { signal: controller.signal });
      if (!response.ok) throw new Error("City request failed");
      const { cities } = await response.json();
      if (controller.signal.aborted) return;
      city.replaceChildren(new Option("انتخاب شهر", ""));
      for (const entry of cities) city.add(new Option(entry.name, entry.id));
      status.textContent = cities.length ? "" : "شهری برای این استان ثبت نشده است.";
      city.disabled = !cities.length;
    } catch (error) {
      if (!controller.signal.aborted) {
        recovery.hidden = false;
        recovery.disabled = false;
        status.textContent = "دریافت شهرها ممکن نشد. دوباره تلاش کنید.";
      }
    }
  });
  recovery.hidden = true;
  recovery.disabled = true;
}
