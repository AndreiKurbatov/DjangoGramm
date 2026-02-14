document.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-like-btn]");
    if (!btn) return;

    const root = btn.closest("[data-like-root]");
    const form = btn.closest("[data-like-form]");
    if (!root || !form) return;

    e.preventDefault();
    root.classList.add("is-animating");

    setTimeout(() => {
        form.submit();
    }, 120);
});
