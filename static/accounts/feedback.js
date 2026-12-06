const dialogTriggers = new WeakMap();
function initializeFeedback() {
for (const trigger of document.querySelectorAll("[data-confirm-open]")) {
  if (trigger.dataset.feedbackReady) continue;
  trigger.dataset.feedbackReady = "true";
  const dialog = document.getElementById(trigger.dataset.confirmOpen);
  if (!dialog || typeof dialog.showModal !== "function") continue;

  trigger.addEventListener("click", (event) => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (!dialog.open) {
      const menu = trigger.closest(".category-menu");
      const returnTarget = menu ? menu.querySelector("summary") : trigger;
      if (menu) { menu.open = false; menu.querySelector(".menu-categories").open = false; }
      dialogTriggers.set(dialog, returnTarget);
      dialog.showModal();
    }
  });
  if (!dialog.dataset.feedbackReady) {
    dialog.dataset.feedbackReady = "true";
    dialog.querySelector("[data-confirm-cancel]").addEventListener("click", () => dialog.close());
    dialog.addEventListener("close", () => dialogTriggers.get(dialog)?.focus());
  }
}

for (const form of document.querySelectorAll("[data-confirm-form]")) {
  if (form.dataset.feedbackReady) continue;
  form.dataset.feedbackReady = "true";
  const button = form.querySelector('[type="submit"]');
  form.addEventListener("submit", (event) => {
    if (button.disabled) event.preventDefault();
    button.disabled = true;
  });
  window.addEventListener("pageshow", () => { button.disabled = false; });
}

for (const toast of document.querySelectorAll("[data-toast]")) {
  if (toast.dataset.feedbackReady) continue;
  toast.dataset.feedbackReady = "true";
  const close = toast.querySelector("[data-toast-close]");
  close.hidden = false;
  const dismiss = () => {
    if (toast.contains(document.activeElement)) document.getElementById("main")?.focus();
    const list = toast.parentElement;
    toast.remove();
    if (list && !list.children.length) list.remove();
  };
  close.addEventListener("click", dismiss);
  window.setTimeout(dismiss, 3000);
}

}
initializeFeedback();
document.addEventListener("htmx:afterSwap", initializeFeedback);

// Server-rendered checkout validation: focus once on the first invalid field.
const invalidCheckout = document.querySelector("[data-checkout-invalid]");
if (invalidCheckout) {
  invalidCheckout.querySelector('[aria-invalid="true"]:not(:disabled)')?.focus();
}
