"use strict";
globalThis.gettext ??= message => message;
globalThis.interpolate ??= (message, values) => message.replace(/%\(([^)]+)\)s/g, (_, key) => values[key]);
for (const form of document.querySelectorAll("[data-search]")) {
    const input = form.querySelector("input");
    const results = form.querySelector("[data-results]");
    let timer, controller;
    function close() {
        clearTimeout(timer);
        controller?.abort();
        results.hidden = true;
        results.replaceChildren();
    }
    function status(message) {
        const text = document.createElement("p");
        text.textContent = message;
        results.replaceChildren(text);
        results.hidden = false;
    }
    const historyKey = "awim.recent-searches";
    function searches() {
        try {
            const saved = JSON.parse(localStorage.getItem(historyKey) || "[]");
            return Array.isArray(saved) ? saved.filter(item => typeof item.query === "string"
                && item.query.length <= 120 && Date.now() - item.time < 30 * 86400000).slice(0, 6) : [];
        } catch { return []; }
    }
    function saveSearches(items) {
        try { localStorage.setItem(historyKey, JSON.stringify(items)); } catch {}
    }
    function showHistory() {
        if (input.value.trim()) return;
        const items = searches();
        if (!items.length) { close(); return; }
        status(gettext("Recent searches"));
        for (const [index, item] of items.entries()) {
            const row = document.createElement("div");
            const link = document.createElement("a");
            const url = new URL(form.action);
            url.searchParams.set("q", item.query);
            link.href = url.href;
            link.textContent = item.query;
            const remove = document.createElement("button");
            remove.type = "button";
            remove.textContent = gettext("Remove");
            remove.setAttribute("aria-label", interpolate(gettext("Remove search %(query)s"), {query: item.query}, true));
            remove.addEventListener("click", () => {
                saveSearches(items.filter((_, position) => position !== index));
                input.focus();
                showHistory();
            });
            row.append(link, remove);
            results.append(row);
        }
        const clear = document.createElement("button");
        clear.type = "button";
        clear.textContent = gettext("Clear history");
        clear.addEventListener("click", () => {
            saveSearches([]);
            input.focus();
            close();
        });
        results.append(clear);
    }
    form.addEventListener("submit", () => {
        const query = input.value.trim().slice(0, 120);
        if (!query) return;
        saveSearches([{query, time: Date.now()}, ...searches().filter(item => item.query !== query)].slice(0, 6));
    });
    input.addEventListener("focus", showHistory);
    input.addEventListener("input", () => {
        close();
        const q = input.value.trim();
        if (!q) { showHistory(); return; }
        if (q.length < 2) return;
        timer = setTimeout(async () => {
            const request = new AbortController();
            controller = request;
            status(gettext("Searching…"));
            try {
                const response = await fetch(form.dataset.url + "?" + new URLSearchParams({q}), {signal: request.signal});
                if (!response.ok) throw new Error();
                const data = await response.json();
                if (request.signal.aborted || input.value.trim() !== q) return;
                results.replaceChildren();
                if (!data.results.length) status(gettext("No products found."));
                for (const item of data.results) {
                    const link = document.createElement("a");
                    link.href = item.url;
                    if (item.image) {
                        const image = document.createElement("img");
                        image.src = item.image;
                        image.alt = "";
                        image.width = image.height = 36;
                        link.append(image);
                    }
                    const detail = item.price ? interpolate(gettext("%(price)s Toman"), {price: item.price}, true) : item.available ? gettext("In stock") : gettext("Unavailable for purchase");
                    link.append(item.title + " · " + item.department + " · " + detail);
                    results.append(link);
                }
                const seeAll = document.createElement("a");
                const url = new URL(form.action);
                url.searchParams.set("q", q);
                seeAll.href = url.href;
                seeAll.textContent = gettext("See all results");
                results.append(seeAll);
                results.hidden = false;
            } catch {
                if (!request.signal.aborted) status(gettext("Suggestions are unavailable. Submit your search."));
            }
        }, 250);
    });
    form.addEventListener("keydown", event => {
        if (event.key === "Escape") {
            if (!results.hidden) input.focus();
            close();
        }
        if (results.hidden || !["ArrowDown", "ArrowUp"].includes(event.key)) return;
        const links = [...results.querySelectorAll("a")];
        if (!links.length) return;
        event.preventDefault();
        const index = links.indexOf(document.activeElement);
        const next = index < 0 ? (event.key === "ArrowDown" ? 0 : links.length - 1)
            : (index + (event.key === "ArrowDown" ? 1 : -1) + links.length) % links.length;
        links[next].focus();
    });
    document.addEventListener("click", event => { if (!form.contains(event.target)) close(); });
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
    const digits = n => document.documentElement?.lang === "en" ? String(n) : String(n).replace(/[0-9]/g, d => "۰۱۲۳۴۵۶۷۸۹"[Number(d)]);
    function select(indexToShow) {
        if (!main || !links.length) return;
        index = (indexToShow + links.length) % links.length;
        const link = links[index];
        main.src = link.dataset.detail || link.href;
        main.alt = link.querySelector("img").alt;
        main.closest("a").href = link.href;
        links.forEach((item, i) => {
            if (i === index) item.setAttribute("aria-current", "true");
            else item.removeAttribute("aria-current");
        });
        zoom.querySelector("img").src = link.href;
        zoom.querySelector("img").alt = main.alt;
        controls.forEach(control => {
            control.hidden = links.length < 2;
            control.querySelector("[data-gallery-counter]").textContent = interpolate(gettext("%(current)s of %(total)s"), {current: digits(index + 1), total: digits(links.length)}, true);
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
    const mobile = document.querySelector("[data-mobile-purchase]");
    const mobileAdd = mobile?.querySelector("[data-mobile-add]");
    const mobileChoose = mobile?.querySelector("[data-mobile-choose]");
    const price = scope.querySelector("#detail-price");
    const stock = scope.querySelector("#detail-stock");
    const sku = scope.querySelector("#detail-sku");
    let resolved = purchase.elements.variant.value, revision = 0;
    let controller;
    function sync() {
        purchase.elements.variant.value = resolved;
        purchaseQuantity.value = quantity.value;
        purchaseQuantity.max = quantity.max;
        steps.forEach(button => button.disabled = quantity.disabled);
        submit.disabled = !resolved || quantity.disabled || purchase.dataset.submitting === "true";
        if (mobile) {
            mobile.querySelector("[data-mobile-price]").textContent = price.textContent.trim();
            const label = resolved && variant.selectedOptions?.[0]?.textContent.trim();
            mobile.querySelector("[data-mobile-stock]").textContent =
                [label, stock.textContent.trim()].filter(Boolean).join(" · ");
            if (mobileAdd) {
                mobileAdd.hidden = !resolved || quantity.disabled;
                mobileAdd.disabled = submit.disabled;
                mobileChoose.hidden = !mobileAdd.hidden;
            }
        }
    }
    variant.addEventListener("change", async () => {
        const current = ++revision;
        controller?.abort();
        controller = new AbortController();
        resolved = "";
        quantity.disabled = true;
        price.textContent = gettext("Checking…");
        stock.textContent = gettext("Checking variant");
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
            price.append(interpolate(gettext("%(price)s Toman"), {price: item.price_text}, true));
            stock.textContent = item.stock ? gettext("In stock") : gettext("Unavailable for purchase now");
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
            price.textContent = gettext("Variant unavailable");
            stock.textContent = gettext("Check your variant selection again.");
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
    purchase.addEventListener("purchase:submitting", sync);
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
const menuBreakpoint = matchMedia("(max-width: 1439px)");
const headerBreakpoints = [
    menuBreakpoint,
    matchMedia("(max-width: 1100px)"),
    matchMedia("(max-width: 839px)"),
    matchMedia("(max-width: 575px)"),
];
function resetMenuCategories(menu) {
    const categories = menu.querySelector(".menu-categories");
    if (categories) categories.open = !menuBreakpoint.matches;
}
for (const menu of document.querySelectorAll(".category-menu")) {
    const header = menu.closest(".site-nav");
    const summary = menu.querySelector("summary");
    let lastFocused = null;
    document.addEventListener("focusin", event => {
        if (event.target !== document.body) {
            lastFocused = header.contains(event.target) ? event.target : null;
        }
    });
    document.addEventListener("pointerdown", event => {
        if (!header.contains(event.target)) lastFocused = null;
    });
    resetMenuCategories(menu);
    menu.addEventListener("toggle", () => { if (!menu.open) resetMenuCategories(menu); });
    const layout = () => headerBreakpoints.map(breakpoint => breakpoint.matches).join(",");
    let currentLayout = layout();
    function syncMenuLayout() {
        const nextLayout = layout();
        if (nextLayout === currentLayout) return;
        currentLayout = nextLayout;
        const focused = document.activeElement === document.body
            ? lastFocused : document.activeElement;
        const restore = focused && header.contains(focused) &&
            (menu.contains(focused) || focused.getClientRects().length === 0);
        menu.open = false;
        resetMenuCategories(menu);
        if (restore) summary.focus({preventScroll: true});
    }
    // A native summary activation can precede queued media-query change events.
    // Reconcile before the default toggle so a late event cannot close the new menu.
    summary.addEventListener("click", syncMenuLayout);
    for (const breakpoint of headerBreakpoints) {
        breakpoint.addEventListener("change", syncMenuLayout);
    }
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
const faDigits = value => document.documentElement?.lang === "en" ? String(value) : String(value).replace(/[0-9]/g, d => "۰۱۲۳۴۵۶۷۸۹"[Number(d)]);
function enhanceCart() {
    document.querySelectorAll("[data-auto-quantity]").forEach(form => {
        form.querySelectorAll("[data-enhancement-fallback]").forEach(el => el.hidden = true);
        form.querySelectorAll("[data-shopping-step]").forEach(button => button.disabled = false);
        form.dataset.cartReady = "true";
    });
}
function enqueue(form, delay = 0) {
    const input = form.elements.quantity;
    const number = asciiDigits(input.value);
    const status = form.querySelector("[data-quantity-status]");
    if (!/^\d+$/.test(number) || Number(number) < 1 || Number(number) > Number(input.dataset.max)) {
        quantityQueue.delete(form.elements.variant.value);
        status.textContent = gettext("The entered quantity is invalid.");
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
            enhanceCart();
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
            document.dispatchEvent(new CustomEvent("htmx:afterSwap"));
        }
    } catch {
        quantityQueue.clear();
        for (const form of document.querySelectorAll("[data-auto-quantity]")) {
            form.removeAttribute("aria-busy");
            form.elements.quantity.value = faDigits(form.elements.quantity.dataset.current);
            form.querySelector("[data-quantity-status]").textContent = gettext("Connection failed. Refresh the page and try again.");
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
        if (status) status.textContent = gettext("Please wait until the quantity update finishes.");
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
        if (status) status.textContent = gettext("Please wait until the quantity update finishes.");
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
        status.textContent = gettext("Connection failed. Refresh the page and try again.");
    });
}

// Use the original purchase form for both desktop and mobile submissions.
document.addEventListener("submit", event => {
    const form = event.target;
    if (!form.matches("[data-single-purchase]") || event.defaultPrevented) return;
    if (form.dataset.submitting === "true") {
        event.preventDefault();
        return;
    }
    form.dataset.submitting = "true";
    const button = form.querySelector('button[type="submit"]');
    if (button && !button.disabled) {
        button.disabled = true;
        button.dataset.purchaseLocked = "";
    }
    form.dispatchEvent(new Event("purchase:submitting"));
});
window.addEventListener("pageshow", () => {
    for (const form of document.querySelectorAll("[data-single-purchase][data-submitting]")) {
        delete form.dataset.submitting;
        for (const button of form.querySelectorAll("[data-purchase-locked]")) {
            button.disabled = false;
            delete button.dataset.purchaseLocked;
        }
        form.dispatchEvent(new Event("purchase:submitting"));
    }
});

// Links retain their ordinary destinations when dialogs or fetch are unavailable.
if (typeof HTMLDialogElement !== "undefined" && HTMLDialogElement.prototype.showModal) {
    const panel = document.createElement("dialog");
    panel.className = "store-panel";
    panel.setAttribute("aria-label", gettext("Store quick view"));
    const dismiss = document.createElement("button");
    dismiss.type = "button";
    dismiss.textContent = gettext("Close");
    const content = document.createElement("div");
    content.setAttribute("aria-live", "polite");
    panel.append(dismiss, content);
    document.body.append(panel);
    let request, opener, mutating = false;
    const fragmentFrom = html => new DOMParser().parseFromString(html, "text/html").body;
    function replacePanel(fragment) {
        content.replaceChildren(...fragment.childNodes);
    }
    function syncCartCount(fragment) {
        const count = fragment.querySelector("[data-mini-cart-count]")?.textContent;
        if (count === undefined) return;
        for (const id of ["desktop-cart-count", "mobile-cart-count"]) {
            const counter = document.getElementById(id);
            if (counter) counter.textContent = count;
        }
    }
    panel.addEventListener("change", event => {
        if (event.target.matches("[data-quick-variant] select") && event.target.value) {
            event.target.form.requestSubmit();
        }
    });
    panel.addEventListener("click", event => {
        const step = event.target.closest("[data-mini-step]");
        if (!step || mutating) return;
        const form = step.form;
        const input = form.elements.quantity;
        const value = Number(input.value);
        const next = Math.max(Number(input.min), Math.min(Number(input.max), value + Number(step.dataset.miniStep)));
        if (next !== value) {
            input.value = next;
            form.requestSubmit();
        }
    });
    panel.addEventListener("submit", async event => {
        const form = event.target;
        const changingVariant = form.matches("[data-quick-variant]");
        if (!changingVariant && !form.matches("[data-mini-cart-mutation]")) {
            if (form.matches("[data-single-purchase]") && content.getAttribute("aria-busy") === "true") {
                event.preventDefault();
            }
            return;
        }
        event.preventDefault();
        if (mutating) return;
        const data = new FormData(form);
        const url = new URL(form.action);
        let options;
        let signal;
        const active = document.activeElement;
        if (changingVariant) {
            request?.abort();
            request = new AbortController();
            signal = request.signal;
            url.search = new URLSearchParams(data).toString();
            options = {headers: {"HX-Request": "true"}, signal};
        } else {
            mutating = true;
            options = {method: "POST", headers: {"X-AWIM-Mini-Cart": "1"}, body: data};
        }
        const controls = [...content.querySelectorAll(changingVariant
            ? "button:not(:disabled), button[data-variant-busy]"
            : "button:not(:disabled), input:not(:disabled)")];
        for (const control of controls) {
            control.disabled = true;
            if (changingVariant) control.dataset.variantBusy = "";
        }
        content.setAttribute("aria-busy", "true");
        try {
            const response = await fetch(url, options);
            if (response.redirected || (!response.ok && response.status !== 422)) throw new Error();
            const fragment = fragmentFrom(await response.text());
            if (signal?.aborted) return;
            if (!changingVariant) syncCartCount(fragment);
            if (panel.open) {
                replacePanel(fragment);
                if (changingVariant) content.querySelector("[data-quick-variant] select")?.focus();
                else dismiss.focus();
            }
        } catch {
            if (signal?.aborted) return;
            const error = document.createElement("p");
            error.setAttribute("role", "alert");
            error.textContent = changingVariant ? gettext("Could not load the variant.") : gettext("The update result is uncertain. Reopen your cart.");
            content.querySelector("[data-panel-error]")?.remove();
            error.dataset.panelError = "";
            content.prepend(error);
            // Do not retry an uncertain cart write.
            if (changingVariant && active?.isConnected) active.focus();
            if (!changingVariant) return;
        } finally {
            if (!changingVariant) mutating = false;
            if (!signal?.aborted) {
                content.removeAttribute("aria-busy");
                if (changingVariant) for (const control of controls) {
                    delete control.dataset.variantBusy;
                    control.disabled = false;
                }
            }
        }
    });
    dismiss.addEventListener("click", () => panel.close());
    panel.addEventListener("close", () => {
        request?.abort();
        opener?.focus();
    });
    document.addEventListener("click", async event => {
        const link = event.target.closest("a[data-store-panel], a[data-store-panel-url]");
        if (!link || event.defaultPrevented || event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        if (mutating) return;
        request?.abort();
        request = new AbortController();
        const signal = request.signal;
        opener = link;
        content.removeAttribute("aria-busy");
        content.textContent = gettext("Loading…");
        if (!panel.open) panel.showModal();
        dismiss.focus();
        try {
            const response = await fetch(link.dataset.storePanelUrl || link.href, {
                headers: {"HX-Request": "true"}, signal,
            });
            if (!response.ok) throw new Error();
            const fragment = new DOMParser().parseFromString(await response.text(), "text/html");
            if (!signal.aborted) content.replaceChildren(...fragment.body.childNodes);
        } catch {
            if (signal.aborted) return;
            const fallback = document.createElement("a");
            fallback.href = link.href;
            fallback.textContent = gettext("Open page");
            content.replaceChildren(gettext("Loading failed. "), fallback);
        }
    });
}

const recent = document.querySelector("[data-recent-products]");
if (recent) {
    const key = "awim.recent-products";
    const controller = new AbortController();
    try {
        const saved = JSON.parse(localStorage.getItem(key) || "[]");
        const slugs = Array.isArray(saved) ? saved.filter(slug => typeof slug === "string" && /^[a-z0-9-]{1,120}$/.test(slug)).slice(0, 8) : [];
        const current = recent.dataset.slug;
        localStorage.setItem(key, JSON.stringify([...new Set([current, ...slugs])].slice(0, 8)));
        const query = new URLSearchParams(slugs.filter(slug => slug !== current).map(slug => ["product", slug]));
        if (query.size) {
            fetch(recent.dataset.url + "?" + query, {signal: controller.signal})
                .then(response => response.ok ? response.json() : null)
                .then(data => {
                    if (controller.signal.aborted || !data?.results.length) return;
                    const list = recent.querySelector("ul");
                    for (const product of data.results) {
                        const li = document.createElement("li");
                        const a = document.createElement("a");
                        a.href = product.url;
                        a.textContent = product.title;
                        li.append(a);
                        list.append(li);
                    }
                    recent.hidden = false;
                }).catch(() => {});
        }
        recent.querySelector("[data-clear-recent]").addEventListener("click", () => {
            controller.abort();
            try { localStorage.removeItem(key); } catch {}
            recent.hidden = true;
        });
    } catch { /* Storage can be disabled. */ }
}

const comparisonForm = document.querySelector("#compare-products");
const comparisonKey = "awim.comparison";
function comparedSlugs() {
    try {
        const saved = JSON.parse(sessionStorage.getItem(comparisonKey) || "[]");
        if (Array.isArray(saved)) return saved.filter(slug => typeof slug === "string").slice(0, 4);
    } catch {}
    return [];
}
function saveComparison(slugs) {
    try { sessionStorage.setItem(comparisonKey, JSON.stringify(slugs)); } catch {}
}
if (comparisonForm) {
    const field = 'input[form="compare-products"][name="product"]';
    const status = document.createElement("span");
    status.setAttribute("role", "status");
    comparisonForm.append(status);
    let selected = comparedSlugs();
    function syncComparison() {
        document.querySelectorAll(field).forEach(input => { input.checked = selected.includes(input.value); });
        status.textContent = selected.length ? interpolate(gettext("%(count)s products selected"), {count: faDigits(selected.length)}, true) : "";
    }
    syncComparison();
    document.addEventListener("htmx:afterSwap", syncComparison);
    document.addEventListener("change", event => {
        if (!event.target.matches(field)) return;
        const input = event.target;
        if (input.checked && selected.length >= 4) {
            input.checked = false;
            status.textContent = gettext("You can select up to four products.");
            return;
        }
        selected = input.checked ? [...new Set([...selected, input.value])]
            : selected.filter(slug => slug !== input.value);
        saveComparison(selected);
        syncComparison();
    });
    comparisonForm.addEventListener("submit", event => {
        event.preventDefault();
        const url = new URL(comparisonForm.action);
        selected.forEach(slug => url.searchParams.append("product", slug));
        location.assign(url);
    });
}
document.addEventListener("click", event => {
    const open = event.target.closest("a[data-open-comparison]");
    if (open && !event.defaultPrevented && !event.button && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey) {
        const slugs = comparedSlugs();
        if (slugs.length) {
            event.preventDefault();
            const url = new URL(open.href);
            slugs.forEach(slug => url.searchParams.append("product", slug));
            location.assign(url);
        }
    }
    const remove = event.target.closest("[data-remove-comparison]");
    if (remove) saveComparison(comparedSlugs().filter(slug => slug !== remove.dataset.removeComparison));
    if (event.target.closest("[data-clear-comparison]")) saveComparison([]);
});

const share = document.querySelector("[data-share-product]");
if (share && (navigator.share || navigator.clipboard?.writeText)) {
    share.hidden = false;
    share.addEventListener("click", async () => {
        const url = document.querySelector('link[rel="canonical"]')?.href
            || new URL(location.pathname, location.origin).href;
        const status = document.querySelector("[data-share-status]");
        try {
            if (navigator.share) await navigator.share({title: document.title, url});
            else {
                await navigator.clipboard.writeText(url);
                status.textContent = gettext("Product link copied.");
            }
        } catch (error) {
            if (error.name !== "AbortError") status.textContent = gettext("Sharing failed.");
        }
    });
}
