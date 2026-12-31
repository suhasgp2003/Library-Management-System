(() => {
    const themeButton = document.querySelector('#theme-toggle');
    const updateThemeButton = () => {
        const dark = document.documentElement.classList.contains('dark');
        themeButton?.setAttribute('aria-pressed', String(dark));
        themeButton?.setAttribute('aria-label', `Switch to ${dark ? 'light' : 'dark'} mode`);
        themeButton?.setAttribute('title', `Switch to ${dark ? 'light' : 'dark'} mode`);
    };
    updateThemeButton();
    themeButton?.addEventListener('click', () => {
        const dark = document.documentElement.classList.toggle('dark');
        try { localStorage.setItem('reading-room-theme', dark ? 'dark' : 'light'); } catch (_) { /* This page still supports toggling. */ }
        updateThemeButton();
    });
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', event => {
        let saved;
        try { saved = localStorage.getItem('reading-room-theme'); } catch (_) { /* No saved preference. */ }
        if (!saved) { document.documentElement.classList.toggle('dark', event.matches); updateThemeButton(); }
    });
    const accountMenu = document.querySelector('[data-account-menu]');
    const sidebarNavigation = document.querySelector('[data-sidebar-navigation]');
    const desktopNavigation = window.matchMedia('(min-width: 1024px)');
    const syncNavigation = () => { if (sidebarNavigation) sidebarNavigation.open = desktopNavigation.matches; };
    syncNavigation();
    desktopNavigation.addEventListener('change', syncNavigation);
    document.addEventListener('click', event => {
        if (accountMenu?.open && !accountMenu.contains(event.target)) accountMenu.open = false;
        if (!desktopNavigation.matches && sidebarNavigation?.open && !event.target.closest('.sidebar')) sidebarNavigation.open = false;
    });
    document.addEventListener('keydown', event => {
        if (event.key === 'Escape' && accountMenu?.open) {
            accountMenu.open = false;
            accountMenu.querySelector('summary').focus();
            event.preventDefault();
        } else if (event.key === 'Escape' && !desktopNavigation.matches && sidebarNavigation?.open) {
            sidebarNavigation.open = false;
            sidebarNavigation.querySelector('summary').focus();
            event.preventDefault();
        }
    });
    document.querySelectorAll('[data-cover]').forEach(image => {
        const showCover = () => { if (image.naturalWidth > 1) image.classList.add('is-loaded'); };
        image.addEventListener('load', showCover);
        image.addEventListener('error', () => image.remove());
        if (image.complete) showCover();
    });
    const isbnLookup = document.querySelector('[data-isbn-lookup]');
    if (isbnLookup) {
        const button = isbnLookup.querySelector('button');
        const status = isbnLookup.querySelector('[role="status"]');
        const cover = isbnLookup.querySelector('img');
        const isbnInput = document.querySelector('#id_isbn_number');
        const filled = {};
        isbnLookup.hidden = false;
        cover.addEventListener('error', () => { cover.hidden = true; });
        const fetchDetails = async () => {
            if (button.disabled) return;
            button.disabled = true;
            cover.hidden = true;
            status.textContent = 'Looking up this ISBN…';
            try {
                const response = await fetch(`${isbnLookup.dataset.isbnLookup}?isbn=${encodeURIComponent(isbnInput.value)}`, { headers: { Accept: 'application/json' } });
                if (response.redirected || !response.headers.get('content-type')?.includes('application/json')) throw new Error('unexpected response');
                const { book, error } = await response.json();
                if (error) { status.textContent = error; return; }
                let kept = false;
                ['title', 'author', 'publisher', 'published_date'].forEach(name => {
                    const input = document.querySelector(`#id_${name}`);
                    // Replace only blanks and earlier autofill, never the librarian's own text.
                    if (input.value && input.value !== filled[name]) { kept = kept || Boolean(book[name] && book[name] !== input.value); return; }
                    input.value = book[name];
                    filled[name] = book[name];
                });
                const notes = ['Details found. Check them before saving.'];
                if (!book.published_date && book.published_text) notes.push(`Open Library lists the publication date as “${book.published_text}”, so enter the full date.`);
                if (kept) notes.push('Fields you had already filled in were kept.');
                status.textContent = notes.join(' ');
                if (book.cover) { cover.src = book.cover; cover.alt = `Cover of ${book.title}`; cover.hidden = false; }
            } catch (_) {
                status.textContent = 'Could not look up this ISBN. Reload the page and try again, or enter the details yourself.';
            } finally {
                button.disabled = false;
            }
        };
        button.addEventListener('click', fetchDetails);
        // Enter (including from a barcode scanner) looks up the ISBN instead of saving.
        isbnInput.addEventListener('keydown', event => { if (event.key === 'Enter') { event.preventDefault(); fetchDetails(); } });
    }
    document.querySelector('#contact-form')?.addEventListener('submit', event => {
        event.preventDefault();
        const email = event.currentTarget.dataset.email;
        const form = new FormData(event.currentTarget);
        const body = `${form.get('body')}\n\nFrom: ${form.get('name')}\nReply to: ${form.get('email')}`;
        window.location.href = `mailto:${email}?subject=${encodeURIComponent('Library enquiry')}&body=${encodeURIComponent(body)}`;
        document.querySelector('#contact-status').textContent = `Email draft requested. If no email app opens, contact ${email} directly.`;
    });
})();
