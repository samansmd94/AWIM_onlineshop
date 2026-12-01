const persianNumber = new Intl.NumberFormat("fa-IR");
for (const counter of document.querySelectorAll("[data-otp-seconds]")) {
  const end = Date.now() + Number(counter.dataset.otpSeconds) * 1000;
  function update() {
    const remaining = Math.max(0, Math.ceil((end - Date.now()) / 1000));
    counter.textContent = persianNumber.format(remaining) + " ثانیه";
    if (remaining > 0) window.setTimeout(update, 1000);
  }
  update();
}
