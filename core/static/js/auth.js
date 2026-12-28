// Show/hide password. The buttons stay hidden if JavaScript is unavailable.
document.querySelectorAll('[data-toggle]').forEach((button) => {
    const input = document.getElementById(button.dataset.toggle);
    button.hidden = false;
    button.addEventListener('click', () => {
        const show = input.type === 'password';
        input.type = show ? 'text' : 'password';
        button.textContent = show ? 'Hide' : 'Show';
        button.setAttribute('aria-pressed', String(show));
    });
});
