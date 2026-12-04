"use strict";
for (const form of document.querySelectorAll("[data-search]")) {
    const input = form.querySelector("input");
    const results = form.querySelector("[data-results]");
    let timer, controller;
    const close = () => { results.hidden = true; results.replaceChildren(); };
    input.addEventListener("input", () => {
        clearTimeout(timer);
        controller?.abort();
        close();
        const q = input.value.trim();
        if (q.length < 2) return;
        timer = setTimeout(async () => {
            controller = new AbortController();
            try {
                const response = await fetch(form.dataset.url + "?" + new URLSearchParams({q}), {signal: controller.signal});
                if (!response.ok) return;
                const data = await response.json();
                if (input.value.trim() !== q) return;
                for (const item of data.results) {
                    const link = document.createElement("a");
                    link.href = item.url;
                    link.textContent = item.title;
                    results.append(link);
                }
                results.hidden = !results.childElementCount;
            } catch (e) { if (e.name !== "AbortError") close(); }
        }, 250);
    });
    form.addEventListener("keydown", e => { if (e.key === "Escape") {clearTimeout(timer); controller?.abort(); close();} });
    document.addEventListener("click", e => { if (!form.contains(e.target)) {clearTimeout(timer); controller?.abort(); close();} });
}
const filter = document.querySelector("[data-filters]");
if (filter) {
    let pending;
    filter.addEventListener("submit", async event => {
        if (window.htmx) return;
        event.preventDefault();
        pending?.abort();
        pending = new AbortController();
        const url = new URL(location.href);
        url.search = new URLSearchParams(new FormData(filter)).toString();
        const current = document.querySelector("#listing-results");
        current.setAttribute("aria-busy", "true");
        try {
            const response = await fetch(url, {signal: pending.signal, headers: {"HX-Request":"true"}});
            if (!response.ok) throw new Error();
            const next = new DOMParser().parseFromString(await response.text(), "text/html");
            const results = next.querySelector("#listing-results");
            if (!results) throw new Error();
            current.replaceWith(results);
            history.pushState(null, "", url);
        } catch (e) { if (e.name !== "AbortError") location.assign(url); }
        finally { current.removeAttribute("aria-busy"); }
    });
    filter.addEventListener("change", event => {
        if (event.target.matches("select, input[type=checkbox]")) filter.requestSubmit();
    });
    window.addEventListener("popstate", () => location.reload());
}
const initializedGalleries = new WeakSet();
function initializeGallery(root) {
    if (initializedGalleries.has(root)) return;
    initializedGalleries.add(root);
    const scope = root.closest(".detail-layout") || root;
    const main = root.querySelector("#main-photo");
    const zoom = root.querySelector("dialog");
    const links = [...root.querySelectorAll("[data-gallery]")];
    const controls = [...root.querySelectorAll("[data-gallery-controls]")];
    let index = Math.max(0, links.findIndex(link => link.getAttribute("aria-current") === "true"));
    const digits = n => String(n).replace(/[0-9]/g, d => "۰۱۲۳۴۵۶۷۸۹"[Number(d)]);
    function select(indexToShow) {
        if (!main || !links.length) return;
        index = (indexToShow + links.length) % links.length;
        const link = links[index];
        main.src = link.href;
        main.alt = link.querySelector("img").alt;
        main.closest("a").href = link.href;
        links.forEach((item, i) => {
            if (i === index) item.setAttribute("aria-current", "true");
            else item.removeAttribute("aria-current");
        });
        zoom.querySelector("img").src = main.src;
        zoom.querySelector("img").alt = main.alt;
        controls.forEach(control => {
            control.hidden = links.length < 2;
            control.querySelector("[data-gallery-counter]").textContent = digits(index + 1) + " از " + digits(links.length);
        });
    }
    if (main && links.length) {
        select(index);
        root.addEventListener("click", event => {
            const thumb = event.target.closest("[data-gallery]");
            const step = event.target.closest("[data-gallery-step]");
            if (thumb) { event.preventDefault(); select(links.indexOf(thumb)); }
            if (step) select(index + Number(step.dataset.galleryStep));
        });
        root.addEventListener("keydown", event => {
            if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
            event.preventDefault();
            select(index + (event.key === "ArrowLeft" ? 1 : -1));
            if (event.target.closest("[data-gallery]")) links[index].focus();
        });
        const opener = main.closest("a");
        let start = null;
        let swiped = false;
        const touches = new Set();
        opener.addEventListener("pointerdown", event => {
            if (event.pointerType !== "touch") return;
            touches.add(event.pointerId);
            if (!event.isPrimary || touches.size > 1) { start = null; return; }
            start = [event.clientX, event.clientY, event.pointerId];
            swiped = false;
        });
        opener.addEventListener("pointercancel", event => { touches.delete(event.pointerId); start = null; });
        opener.addEventListener("pointerup", event => {
            touches.delete(event.pointerId);
            if (!start || start[2] !== event.pointerId || touches.size) { start = null; return; }
            const dx = event.clientX - start[0], dy = event.clientY - start[1];
            start = null;
            if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.4) {
                select(index + (dx < 0 ? 1 : -1)); swiped = true;
            }
        });
        opener.addEventListener("click", event => {
            if (swiped) { event.preventDefault(); swiped = false; return; }
            if (!zoom.showModal) return;
            event.preventDefault();
            zoom.showModal();
            zoom.querySelector("[data-close-zoom]").focus();
        });
        zoom.querySelector("[data-close-zoom]").addEventListener("click", () => zoom.close());
        zoom.addEventListener("close", () => opener.focus());
    }
    const variant = scope.querySelector("#variant");
    const quantity = scope.querySelector("#quantity");
    const purchase = scope.querySelector("[data-detail-purchase]");
    if (!variant || !quantity || !purchase) return;
    const submit = purchase.querySelector("button");
    const purchaseQuantity = purchase.elements.quantity;
    const steps = [...scope.querySelectorAll("[data-step]")];
    scope.querySelector("[data-enhanced-quantity]").hidden = false;
    purchaseQuantity.hidden = true;
    scope.querySelectorAll("[data-enhancement-fallback]").forEach(el => el.hidden = true);
    let resolved = purchase.elements.variant.value, revision = 0;
    let controller;
    function sync() {
        purchase.elements.variant.value = resolved;
        purchaseQuantity.value = quantity.value;
        purchaseQuantity.max = quantity.max;
        steps.forEach(button => button.disabled = quantity.disabled);
        submit.disabled = !resolved || quantity.disabled;
    }
    variant.addEventListener("change", async () => {
        const current = ++revision;
        controller?.abort();
        controller = new AbortController();
        resolved = "";
        quantity.disabled = true;
        const price = scope.querySelector("#detail-price");
        const stock = scope.querySelector("#detail-stock");
        const sku = scope.querySelector("#detail-sku");
        price.textContent = "در حال بررسی…";
        stock.textContent = "در حال بررسی مدل";
        sku.textContent = "";
        sync();
        try {
            const response = await fetch(variant.dataset.selectionUrl + "?" + new URLSearchParams({variant: variant.value}), {signal: controller.signal});
            if (!response.ok) throw new Error();
            const item = await response.json();
            if (current !== revision || String(item.id) !== variant.value) return;
            price.replaceChildren();
            if (item.original_text !== item.price_text) {
                const old = document.createElement("del");
                old.textContent = item.original_text;
                price.append(old, " ");
            }
            price.append(item.price_text + " تومان");
            stock.textContent = item.stock ? "موجود" : "ناموجود برای خرید";
            sku.textContent = item.sku;
            resolved = String(item.id);
            quantity.disabled = !item.stock;
            quantity.max = item.stock;
            quantity.value = "1";
            const url = item.preview || item.image;
            const target = links.findIndex(link => link.getAttribute("href") === url);
            if (target >= 0) select(target);
        } catch (error) {
            if (current !== revision) return;
            price.textContent = "مدل در دسترس نیست";
            stock.textContent = "انتخاب مدل را دوباره بررسی کنید.";
        }
        sync();
    });
    const clamp = value => String(Math.max(1, Math.min(Number(quantity.max), Math.floor(Number(value) || 1))));
    quantity.addEventListener("change", () => { quantity.value = clamp(quantity.value); sync(); });
    quantity.addEventListener("input", sync);
    steps.forEach(button => button.addEventListener("click", () => {
        if (!quantity.disabled) quantity.value = clamp(Number(quantity.value) + Number(button.dataset.step));
        sync();
    }));
    sync();
}
function initializeGalleries() {
    document.querySelectorAll("[data-product-gallery]").forEach(initializeGallery);
}
initializeGalleries();
document.addEventListener("htmx:afterSwap", initializeGalleries);

const filterPanel = document.querySelector(".filter-panel");
if (filterPanel) {
    const mobile = matchMedia("(max-width: 767px)");
    const syncPanel = () => { filterPanel.open = !mobile.matches; };
    syncPanel();
    mobile.addEventListener("change", syncPanel);
}
const menuBreakpoint = matchMedia("(max-width: 1100px)");
function resetMenuCategories(menu) {
    const categories = menu.querySelector(".menu-categories");
    if (categories) categories.open = !menuBreakpoint.matches;
}
for (const menu of document.querySelectorAll(".category-menu")) {
    resetMenuCategories(menu);
    menu.addEventListener("toggle", () => { if (!menu.open) resetMenuCategories(menu); });
    menuBreakpoint.addEventListener("change", () => { menu.open = false; resetMenuCategories(menu); });
}
document.addEventListener("keydown", event => {
    if (event.key !== "Escape" || document.querySelector("dialog[open]")) return;
    const menu = document.querySelector(".category-menu[open]");
    if (menu) { menu.open = false; menu.querySelector("summary").focus(); }
});
document.addEventListener("click", event => {
    const menu = document.querySelector(".category-menu[open]");
    if (menu && (!menu.contains(event.target) || event.target.closest("a"))) menu.open = false;
});
document.addEventListener("htmx:afterSwap", () => {
    const menu = document.querySelector(".category-menu[open]");
    if (menu) menu.open = false;
});


// Serialize all automatic mutations in this document. A newer absolute quantity
// is queued, not aborted, because a submitted transaction may already commit.
const quantityQueue = new Map();
let quantityBusy = false;
let quantityTimer;
const asciiDigits = value => String(value).replace(/[۰-۹٠-٩]/g, d => {
    const n = "۰۱۲۳۴۵۶۷۸۹".indexOf(d);
    return n >= 0 ? n : "٠١٢٣٤٥٦٧٨٩".indexOf(d);
});
const faDigits = value => String(value).replace(/[0-9]/g, d => "۰۱۲۳۴۵۶۷۸۹"[Number(d)]);
function enhanceCart() {
    document.querySelectorAll("[data-auto-quantity] [data-enhancement-fallback]").forEach(el => el.hidden = true);
}
function enqueue(form, delay = 0) {
    const input = form.elements.quantity;
    const number = asciiDigits(input.value);
    const status = form.querySelector("[data-quantity-status]");
    if (!/^\d+$/.test(number) || Number(number) < 1 || Number(number) > Number(input.dataset.max)) {
        quantityQueue.delete(form.elements.variant.value);
        status.textContent = "تعداد واردشده معتبر نیست.";
        return;
    }
    status.textContent = "";
    quantityQueue.set(form.elements.variant.value, number);
    clearTimeout(quantityTimer);
    quantityTimer = setTimeout(drainQuantities, delay);
}
async function drainQuantities() {
    if (quantityBusy) return;
    quantityBusy = true;
    try {
        while (quantityQueue.size) {
            const [id, value] = quantityQueue.entries().next().value;
            quantityQueue.delete(id);
            const form = [...document.querySelectorAll("[data-auto-quantity]")].find(f => f.elements.variant.value === id);
            if (!form) continue;
            const data = new FormData(form);
            data.set("quantity", value);
            data.set("automatic", "1");
            form.setAttribute("aria-busy", "true");
            const response = await fetch(form.action, {method:"POST", body:data, credentials:"same-origin"});
            if (!response.ok) throw new Error();
            const next = new DOMParser().parseFromString(await response.text(), "text/html");
            const main = next.querySelector("#main");
            if (!main || !main.querySelector(".shopping-page")) throw new Error();
            const active = document.activeElement;
            const focusedForm = active?.closest("[data-auto-quantity]");
            const focusId = focusedForm?.elements.variant.value;
            const focusStep = active?.dataset.shoppingStep;
            document.querySelector("#main").replaceWith(main);
            for (const key of ["desktop-cart-count","mobile-cart-count","desktop-favorite-count","mobile-favorite-count"]) {
                const replacement = next.getElementById(key);
                if (replacement) document.getElementById(key)?.replaceWith(replacement);
            }
            for (const f of document.querySelectorAll("[data-auto-quantity]")) {
                const pending = quantityQueue.get(f.elements.variant.value);
                if (pending !== undefined) f.elements.quantity.value = faDigits(pending);
                if (f.elements.variant.value === focusId) {
                    const target = focusStep ? [...f.querySelectorAll("[data-shopping-step]")].find(b => b.dataset.shoppingStep === focusStep) : f.elements.quantity;
                    target?.focus({preventScroll:true});
                }
            }
            window.htmx?.process(main);
            enhanceCart();
            document.dispatchEvent(new CustomEvent("htmx:afterSwap"));
        }
    } catch {
        quantityQueue.clear();
        for (const form of document.querySelectorAll("[data-auto-quantity]")) {
            form.removeAttribute("aria-busy");
            form.elements.quantity.value = faDigits(form.elements.quantity.dataset.current);
            form.querySelector("[data-quantity-status]").textContent = "ارتباط برقرار نشد؛ صفحه را تازه کنید و دوباره تلاش کنید.";
        }
    } finally { quantityBusy = false; }
}
document.addEventListener("click", event => {
    const button = event.target.closest("[data-shopping-step]");
    if (!button) return;
    const form = button.closest("[data-auto-quantity]");
    if (!form) return;
    const input = form.elements.quantity;
    const value = Number(asciiDigits(input.value)) || Number(input.dataset.current);
    input.value = faDigits(Math.max(1, Math.min(Number(input.dataset.max), value + Number(button.dataset.shoppingStep))));
    enqueue(form);
});
document.addEventListener("input", event => {
    const form = event.target.closest("[data-auto-quantity]");
    if (form && event.target === form.elements.quantity) enqueue(form, 400);
});
document.addEventListener("submit", event => {
    const form = event.target;
    if (form.matches("[data-auto-quantity]")) { event.preventDefault(); enqueue(form); }
    else if (quantityBusy || quantityQueue.size) {
        event.preventDefault();
        const status = document.querySelector("[data-quantity-status]");
        if (status) status.textContent = "لطفاً تا پایان به‌روزرسانی تعداد صبر کنید.";
    }
});
document.addEventListener("htmx:afterSwap", enhanceCart);
enhanceCart();

// HTMX may handle a form before the bubbling submit listener runs.
// Guard transport itself while an absolute quantity mutation is outstanding.
document.addEventListener("htmx:beforeRequest", event => {
    if (!event.detail.elt?.closest(".shopping-page")) return;
    if (quantityBusy || quantityQueue.size) {
        event.preventDefault();
        const status = document.querySelector("[data-quantity-status]");
        if (status) status.textContent = "لطفاً تا پایان به‌روزرسانی تعداد صبر کنید.";
    }
});
for (const name of ["htmx:sendError", "htmx:responseError", "htmx:timeout"]) {
    document.addEventListener(name, event => {
        const page = event.detail.elt?.closest(".shopping-page");
        if (!page) return;
        let status = page.querySelector("[data-shopping-transport-error]");
        if (!status) {
            status = document.createElement("p");
            status.dataset.shoppingTransportError = "";
            status.className = "shopping-warning";
            status.setAttribute("role", "alert");
            page.prepend(status);
        }
        status.textContent = "ارتباط برقرار نشد؛ صفحه را تازه کنید و دوباره تلاش کنید.";
    });
}
