"use strict";
globalThis.gettext ??= message => message;
(() => {
    const form = document.querySelector("[data-otp-auto]");
    if (!form || form.dataset.otpReady || !window.fetch) return;
    const input = form.elements.code;
    const fallback = form.querySelector("[data-otp-fallback]");
    const status = form.querySelector("[data-otp-status]");
    const retry = form.querySelector("[data-otp-retry]");
    if (!input || !fallback || !status || !retry) return;
    const normalize = value => value.replace(/[۰-۹٠-٩]/g, digit => {
        const index = "۰۱۲۳۴۵۶۷۸۹".indexOf(digit);
        return String(index >= 0 ? index : "٠١٢٣٤٥٦٧٨٩".indexOf(digit));
    });
    let busy = false, uncertain = false;
    const resend = document.querySelector('form[action$="/resend/"] button');
    const described = input.getAttribute("aria-describedby");
    input.setAttribute("aria-describedby", [described, status.id].filter(Boolean).join(" "));
    // Do not automatically repeat a rejected value rendered by the server.
    let previous = normalize(input.defaultValue);
    function message(text, error = false) {
        status.textContent = text;
        status.hidden = false;
        status.setAttribute("role", error ? "alert" : "status");
    }
    async function verify() {
        const code = normalize(input.value);
        if (busy || uncertain || !/^[0-9]{5}$/.test(code) || code === previous) return;
        previous = code;
        busy = true;
        input.readOnly = true;
        if (resend) resend.disabled = true;
        form.setAttribute("aria-busy", "true");
        message(gettext("Checking verification code..."));
        const data = new FormData(form);
        data.set("code", code);
        try {
            const response = await fetch(form.action, {
                method: "POST", body: data, credentials: "same-origin",
                headers: {"X-OTP-Enhancement": "1"}
            });
            if (!response.ok) throw new Error();
            if (response.headers.get("content-type")?.includes("application/json")) {
                const result = await response.json();
                if (!result.redirect || !result.redirect.startsWith("/") || result.redirect.startsWith("//")) throw new Error();
                uncertain = true;
                location.assign(result.redirect);
                return;
            }
            if (response.redirected) {
                uncertain = true;
                location.assign(response.url);
                return;
            }
            const next = new DOMParser().parseFromString(await response.text(), "text/html");
            const errors = [...next.querySelectorAll("[data-otp-auto] .account-error")];
            if (!errors.length) throw new Error();
            form.querySelectorAll(".account-error").forEach(error => error.remove());
            message(errors.map(error => error.textContent.trim()).join(" "), true);
            input.setAttribute("aria-invalid", "true");
            input.readOnly = false;
            input.focus();
            input.select();
        } catch {
            // A response can be lost after successful server-side consumption.
            // A safe GET reconciles the authenticated session/challenge; never replay automatically.
            uncertain = true;
            message(gettext("Connection failed. Check your sign-in status first."), true);
            retry.hidden = false;
            retry.focus();
        } finally {
            busy = false;
            form.removeAttribute("aria-busy");
            if (!uncertain) {
                input.readOnly = false;
                if (resend) resend.disabled = false;
            }
        }
    }
    input.addEventListener("input", verify);
    input.addEventListener("change", verify);
    form.addEventListener("submit", event => { event.preventDefault(); verify(); });
    form.dataset.otpReady = "true";
    fallback.hidden = true;
    // Input or autofill may precede this deferred script on a slow connection.
    verify();
})();
