globalThis.gettext ??= message => message;
globalThis.interpolate ??= (message, values) => message.replace(/%\(([^)]+)\)s/g, (_, key) => values[key]);
const persianNumber = new Intl.NumberFormat(document.documentElement.lang === "en" ? "en-US" : "fa-IR");
for (const counter of document.querySelectorAll("[data-otp-seconds]")) {
  const end = Date.now() + Number(counter.dataset.otpSeconds) * 1000;
  function update() {
    const remaining = Math.max(0, Math.ceil((end - Date.now()) / 1000));
    counter.textContent = interpolate(gettext("%(seconds)s seconds"), {seconds: persianNumber.format(remaining)}, true);
    if (remaining > 0) window.setTimeout(update, 1000);
  }
  update();
}
