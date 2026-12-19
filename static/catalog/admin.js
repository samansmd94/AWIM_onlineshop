globalThis.gettext ??= message => message;
globalThis.interpolate ??= (message, values) => message.replace(/%\(([^)]+)\)s/g, (_, key) => values[key]);
const pricingRows = new Map();
const pricingFields = ["sku", "price", "quantity", "low_stock_threshold", "current_price"];

function restorePricing() {
    for (const [row, entry] of pricingRows) {
        for (const [field, marker] of entry.fields) {
            marker.replaceWith(field);
        }
        entry.card.remove();
    }
    pricingRows.clear();
}

function syncPricing() {
    const group = document.getElementById("variants-group");
    const pricing = document.querySelector(".catalog-pricing");
    if (!group || !pricing) return;
    const rows = [...group.querySelectorAll(".inline-related:not(.empty-form)")];
    for (const row of rows) {
        const select = row.querySelector('select[name$="-selected_values"]');
        if (!select) continue;
        let entry = pricingRows.get(row);
        if (!entry) {
            const card = document.createElement("div");
            card.className = "catalog-price-card";
            const heading = document.createElement("h3");
            card.append(heading);
            const fields = [];
            for (const name of pricingFields) {
                const field = row.querySelector(".form-row.field-" + name);
                if (!field) continue;
                const marker = document.createComment("pricing field");
                field.replaceWith(marker);
                card.append(field);
                fields.push([field, marker]);
            }
            entry = {card, heading, fields};
            pricingRows.set(row, entry);
        }
        entry.heading.textContent = [...select.selectedOptions].map(option => option.textContent).join("، ") || gettext("New variant");
        pricing.append(entry.card);
    }
    const variable = rows.length > 0;
    for (const name of ["simple_price", "simple_stock", "simple_threshold"]) {
        const field = pricing.querySelector(".field-" + name);
        if (!field) continue;
        field.hidden = variable;
        field.querySelectorAll("input").forEach(input => { input.disabled = variable; });
    }
}

function configureProduct() {
    const group = document.getElementById("variants-group");
    const pricing = document.querySelector(".catalog-pricing");
    const publication = document.querySelector(".catalog-publication");
    const images = document.getElementById("images-group");
    const discounts = document.getElementById("discounts-group");
    if (!group || !pricing || !publication) return;
    pricing.before(group);
    const descriptive = document.querySelector(".catalog-descriptive");
    if (descriptive) {
        const heading = group.querySelector("h2");
        if (heading) heading.after(descriptive);
    }
    const add = group.querySelector(".add-row a");
    if (add) add.textContent = gettext("Add product variant");
    publication.before(...[images, discounts].filter(Boolean));
    // Restore controls before Django removes and renumbers a row.
    document.addEventListener("click", event => {
        if (event.target.closest("#variants-group .inline-deletelink")) restorePricing();
    }, true);
    syncPricing();
}

function enhanceOptions(root) {
    for (const select of root.querySelectorAll('select[name$="-selected_values"], select[name="descriptive_values"]')) {
        if (select.dataset.enhanced || select.name.includes("__prefix__")) continue;
        select.dataset.enhanced = "yes";
        if (select.disabled) {
            const label = document.createElement("p");
            label.textContent = [...select.selectedOptions].map(option => option.textContent).join("، ");
            select.before(label);
            select.hidden = true;
            continue;
        }
        const panel = document.createElement("div");
        panel.className = "catalog-option-picker";
        const attr = document.createElement("select");
        attr.setAttribute("aria-label", gettext("Select attribute"));
        const values = document.createElement("select");
        values.setAttribute("aria-label", gettext("Select value"));
        const button = document.createElement("button");
        button.type = "button";
        const descriptive = select.name === "descriptive_values";
        button.textContent = descriptive ? gettext("Add product attribute") : gettext("Add / replace");
        const groups = new Map();
        for (const option of select.options) {
            groups.set(option.dataset.attribute, option.textContent.split(" · ")[0]);
        }
        attr.add(new Option(gettext("Select attribute"), ""));
        for (const [id, label] of groups) attr.add(new Option(label, id));
        function filter() {
            values.replaceChildren();
            for (const option of select.options) {
                if (option.dataset.attribute === attr.value) {
                    values.add(new Option(option.textContent, option.value));
                }
            }
            button.disabled = values.options.length === 0;
        }
        attr.addEventListener("change", filter);
        button.addEventListener("click", () => {
            for (const option of select.options) {
                if (option.dataset.attribute === attr.value) option.selected = option.value === values.value;
            }
        });
        const current = document.createElement("ul");
        current.setAttribute("aria-label", descriptive ? gettext("Saved descriptive specifications") : gettext("Selected values"));
        if (descriptive) current.setAttribute("aria-live", "polite");
        function renderSelections() {
            current.replaceChildren();
            for (const option of select.selectedOptions) {
                const item = document.createElement("li");
                const remove = document.createElement("button");
                remove.type = "button";
                remove.textContent = interpolate(gettext("Remove %(value)s"), {value: option.textContent}, true);
                remove.addEventListener("click", () => {
                    option.selected = false;
                    renderSelections();
                    syncPricing();
                    attr.focus();
                });
                item.append(remove);
                current.append(item);
            }
        }
        button.addEventListener("click", () => { renderSelections(); syncPricing(); });
        select.addEventListener("change", renderSelections);
        panel.append(attr, values, button, current);
        renderSelections();
        select.before(panel);
        select.hidden = true;
        filter();
    }
}

document.addEventListener("change", event => {
    const input = event.target;
    if (!input.matches('input[type="file"][name^="images-"]')) return;
    const container = input.parentElement;
    const previous = container.querySelector("img[data-local-preview]");
    if (previous) {
        URL.revokeObjectURL(previous.src);
        previous.remove();
    }
    const file = input.files[0];
    if (!file || !["image/jpeg", "image/png", "image/webp"].includes(file.type)) return;
    const image = document.createElement("img");
    image.dataset.localPreview = "";
    image.width = 72;
    image.alt = gettext("Selected image preview");
    image.src = URL.createObjectURL(file);
    container.append(image);
});

document.addEventListener("DOMContentLoaded", () => {
    configureProduct();
    enhanceOptions(document);
    queueMicrotask(() => {
        const add = document.querySelector("#variants-group .add-row a");
        if (add) add.textContent = gettext("Add product variant");
    });
});
document.addEventListener("formset:added", event => {
    enhanceOptions(event.target);
    syncPricing();
});
document.addEventListener("formset:removed", () => queueMicrotask(syncPricing));
window.addEventListener("load", () => {
    const add = document.querySelector("#variants-group .add-row a");
    if (add) add.textContent = gettext("Add product variant");
});
