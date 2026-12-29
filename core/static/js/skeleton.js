// Shows a skeleton of the next page while the browser is waiting for the server.
(() => {
    const bar = (name = '') => `<span class="sk ${name}"></span>`;
    const card = (inner) => `<div class="sk-card">${inner}</div>`;
    const field = () => bar('sk-label') + bar('sk-field');
    const rows = (count) => Array.from({ length: count }, () =>
        `<div class="sk-row">${bar('sk-dot')}${bar()}${bar()}${bar()}</div>`).join('');

    const layouts = {
        dashboard: () => bar('sk-banner') + bar('sk-field') +
            `<div class="sk-grid">${card(bar('sk-label') + bar('sk-title')).repeat(3)}</div>` + card(rows(4)),
        list: () => `<div class="sk-row">${bar('sk-title')}<span style="flex:1"></span>${bar('sk-button')}</div>` +
            card(`<div class="sk-grid">${bar('sk-field').repeat(3)}</div>`) + card(rows(7)),
        form: () => bar('sk-title') + card(`<div class="sk-grid">${`<div>${field()}</div>`.repeat(4)}</div>` +
            bar('sk-label') + bar('sk-field') + bar('sk-button')),
        detail: () => bar('sk-title') +
            `<div class="sk-grid">${card(bar('sk-label') + bar() + bar('sk-short') + bar()).repeat(2)}</div>` +
            card(bar() + bar() + bar('sk-short')),
        auth: (path) => bar('sk-title') + bar('sk-short') +
            field().repeat(path.startsWith('/register') ? 4 : 2) + bar('sk-button'),
    };

    const layoutFor = (path) => {
        if (path === '/') return 'dashboard';
        if (/\/detail\/$/.test(path)) return 'detail';
        if (/(\/(add|new|edit|delete|approve)\/|\/upload-[a-z]+\/)$/.test(path)) return 'form';
        return 'list';
    };

    let timer;
    let giveUp;

    const hide = () => {
        clearTimeout(timer);
        clearTimeout(giveUp);
        document.querySelectorAll('.sk-screen').forEach((screen) => screen.remove());
        document.querySelectorAll('.sk-busy').forEach((host) => {
            host.classList.remove('sk-busy');
            host.removeAttribute('aria-busy');
        });
    };

    const show = (url) => {
        hide();
        // A short delay stops the skeleton flashing on pages that load at once.
        timer = setTimeout(() => {
            const path = new URL(url, location.href).pathname;
            const auth = document.querySelector('.auth-main');
            const host = auth || document.querySelector('.main-content > .container-fluid');
            if (!host) return;
            const screen = document.createElement('div');
            screen.className = 'sk-screen';
            const name = auth ? 'auth' : layoutFor(path);
            screen.innerHTML = '<span class="sk-status" role="status">Loading…</span>' +
                `<div class="sk-screen" aria-hidden="true">${layouts[name](path)}</div>`;
            host.classList.add('sk-busy');
            host.setAttribute('aria-busy', 'true');
            host.appendChild(screen);
            window.scrollTo(0, 0);
            giveUp = setTimeout(hide, 45000);
        }, 120);
    };
    window.showSkeleton = show;

    document.addEventListener('click', (event) => {
        const link = event.target.closest('a[href]');
        if (!link || event.defaultPrevented || event.button !== 0) return;
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        if ((link.target && link.target !== '_self') || link.hasAttribute('download')) return;
        const next = new URL(link.href, location.href);
        if (next.origin !== location.origin) return;
        // Jumping to a section of the same page loads nothing.
        if (link.getAttribute('href').startsWith('#')) return;
        show(next.href);
    });

    // Cancelled submits (confirm boxes, validation) arrive with defaultPrevented set.
    document.addEventListener('submit', (event) => {
        const form = event.target;
        if (event.defaultPrevented || (form.target && form.target !== '_self')) return;
        show(form.getAttribute('action') || location.href);
    });

    // Back/forward can restore a page with its skeleton still on it.
    window.addEventListener('pageshow', hide);
    document.addEventListener('keydown', (event) => { if (event.key === 'Escape') hide(); });

    // The login illustration gets its own placeholder until it has downloaded.
    document.querySelectorAll('.auth-art img').forEach((image) => {
        if (image.complete) return;
        image.classList.add('sk-image');
        const done = () => image.classList.remove('sk-image');
        image.addEventListener('load', done);
        image.addEventListener('error', done);
    });
})();
