const {test} = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");

const source = fs.readFileSync("static/storefront/store.js", "utf8");

test("a purchase form submits once and is usable after history restoration", () => {
    const handlers = new Map();
    const windowHandlers = new Map();
    const add = (target, name, handler) => {
        if (!target.has(name)) target.set(name, []);
        target.get(name).push(handler);
    };
    const button = {disabled: false, dataset: {}};
    const states = [];
    const form = {
        dataset: {},
        matches: selector => selector === "[data-single-purchase]",
        querySelector: () => button,
        querySelectorAll: selector => selector === "[data-purchase-locked]" &&
            Object.hasOwn(button.dataset, "purchaseLocked") ? [button] : [],
        dispatchEvent: event => states.push([event.type, button.disabled]),
    };
    const document = {
        querySelector: () => null,
        querySelectorAll: selector => selector === "[data-single-purchase][data-submitting]" &&
            form.dataset.submitting ? [form] : [],
        addEventListener: (name, handler) => add(handlers, name, handler),
    };
    const window = {addEventListener: (name, handler) => add(windowHandlers, name, handler)};
    vm.runInNewContext(source, {
        document, window, Event,
        matchMedia: () => ({matches: false, addEventListener() {}}),
    });
    function submit() {
        const event = {
            target: form,
            defaultPrevented: false,
            preventDefault() { this.defaultPrevented = true; },
        };
        for (const handler of handlers.get("submit")) handler(event);
        return event;
    }
    assert.equal(submit().defaultPrevented, false);
    assert.equal(button.disabled, true);
    assert.equal(submit().defaultPrevented, true);
    assert.deepEqual(states, [["purchase:submitting", true]]);

    for (const handler of windowHandlers.get("pageshow")) handler();
    assert.equal(button.disabled, false);
    assert.equal(form.dataset.submitting, undefined);
    assert.deepEqual(states.at(-1), ["purchase:submitting", false]);
    assert.equal(submit().defaultPrevented, false);
});

test("late responsive events do not close a keyboard-reopened navigation menu", () => {
    const queries = new Map(), summaryHandlers = new Map();
    const categories = {open: false};
    const body = {};
    const document = {
        body,
        activeElement: body,
        querySelector: () => null,
        querySelectorAll: selector => selector === ".category-menu" ? [menu] : [],
        addEventListener() {},
    };
    const summary = {
        addEventListener: (name, handler) => summaryHandlers.set(name, handler),
        focus: () => { document.activeElement = summary; },
    };
    const language = {};
    const contains = element => element === summary || element === language;
    const menu = {
        open: false,
        contains,
        closest: () => ({contains}),
        querySelector: selector => selector === "summary" ? summary : categories,
        addEventListener() {},
    };
    let width = 390;
    const matchMedia = query => {
        const max = Number(query.match(/\d+/)[0]);
        const listeners = [];
        const media = {
            get matches() { return width <= max; },
            addEventListener: (name, handler) => listeners.push(handler),
            listeners, max,
        };
        queries.set(query, media);
        return media;
    };
    vm.runInNewContext(source, {
        document, window: {addEventListener() {}}, Event, matchMedia,
    });
    function resize(nextWidth) {
        const previous = width;
        width = nextWidth;
        return [...queries.values()]
            .filter(query => (previous <= query.max) !== query.matches)
            .flatMap(query => query.listeners);
    }
    function activateSummary() {
        summaryHandlers.get("click")?.();
        // Native Enter/Space activation dispatches click before the details toggle.
        menu.open = !menu.open;
    }
    summary.focus();
    activateSummary();
    assert.equal(menu.open, true);
    document.activeElement = language;
    resize(912).forEach(listener => listener());
    assert.equal(menu.open, false);
    assert.equal(document.activeElement, summary);

    const delayed = resize(390);
    activateSummary();
    assert.equal(menu.open, true);
    document.activeElement = language;
    delayed.forEach(listener => listener());
    assert.equal(menu.open, true);
    assert.equal(document.activeElement, language);

    // Multiple media-query notifications for one resize share the same layout.
    const queued = resize(1440);
    queued.shift()();
    assert.equal(menu.open, false);
    assert.equal(document.activeElement, summary);
    activateSummary();
    queued.forEach(listener => listener());
    assert.equal(menu.open, true);
    assert.equal(categories.open, true);
});
