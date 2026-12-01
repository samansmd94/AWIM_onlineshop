for (const trigger of document.querySelectorAll("[data-confirm-open]")) {
  const dialog = document.getElementById(trigger.dataset.confirmOpen);
  if (!dialog || typeof dialog.showModal !== "function") continue;

  trigger.addEventListener("click", (event) => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (!dialog.open) dialog.showModal();
  });
  dialog.querySelector("[data-confirm-cancel]").addEventListener("click", () => dialog.close());
  dialog.addEventListener("close", () => trigger.focus());
}

for (const form of document.querySelectorAll("[data-confirm-form]")) {
  const button = form.querySelector('[type="submit"]');
  form.addEventListener("submit", (event) => {
    if (button.disabled) event.preventDefault();
    button.disabled = true;
  });
  window.addEventListener("pageshow", () => { button.disabled = false; });
}

for (const toast of document.querySelectorAll("[data-toast]")) {
  const close = toast.querySelector("[data-toast-close]");
  close.hidden = false;
  close.addEventListener("click", () => {
    document.getElementById("main").focus();
    toast.remove();
  });
  if (toast.dataset.toast === "success") {
    const dismiss = () => {
      if (toast.matches(":hover, :focus-within") || document.hidden) {
        window.setTimeout(dismiss, 2000);
      } else {
        toast.remove();
      }
    };
    window.setTimeout(dismiss, 8000);
  }
}
