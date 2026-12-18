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
