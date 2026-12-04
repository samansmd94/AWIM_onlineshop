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
const variantHandlers = new WeakMap();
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
    const variant = scope.querySelector("[data-variant]");
    const quantity = scope.querySelector("#quantity");
    const payload = scope.querySelector("#variant-data");
    if (!variant || !quantity || !payload) return;
    variantHandlers.get(variant)?.abort();
    const controller = new AbortController();
    variantHandlers.set(variant, controller);
    const options = {signal: controller.signal};
    const variants = JSON.parse(payload.textContent);
    const steps = [...scope.querySelectorAll("[data-step]")];
    const sync = () => steps.forEach(button => { button.disabled = quantity.disabled; });
    variant.addEventListener("change", () => {
        const item = variants.find(v => String(v.id) === variant.value);
        const price = scope.querySelector("#detail-price");
        const stock = scope.querySelector("#detail-stock");
        const sku = scope.querySelector("#detail-sku");
        if (!item) {
            price.textContent = "مدل را انتخاب کنید"; stock.textContent = "ابتدا مدل را انتخاب کنید";
            sku.textContent = ""; quantity.disabled = true; sync(); return;
        }
        price.replaceChildren();
        if (item.original_text !== item.price_text) {
            const old = document.createElement("del");
            old.textContent = item.original_text; price.append(old, " ");
        }
        price.append(item.price_text + " تومان");
        stock.textContent = item.stock ? "موجود" : "ناموجود برای خرید";
        sku.textContent = item.sku;
        quantity.disabled = !item.stock; quantity.max = item.stock; quantity.value = "1"; sync();
        const url = item.preview || item.image;
        const target = links.findIndex(link => link.getAttribute("href") === url);
        if (target >= 0) select(target);
    }, options);
    const clamp = value => String(Math.max(1, Math.min(Number(quantity.max), Math.floor(Number(value) || 1))));
    quantity.addEventListener("change", () => { quantity.value = clamp(quantity.value); }, options);
    steps.forEach(button => button.addEventListener("click", () => {
        if (!quantity.disabled) quantity.value = clamp(Number(quantity.value) + Number(button.dataset.step));
    }, options));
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
document.addEventListener("keydown", event => {
    if (event.key !== "Escape") return;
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
