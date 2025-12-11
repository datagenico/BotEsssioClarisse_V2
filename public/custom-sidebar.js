// Custom Side Actions Injection
console.log("Loading custom side actions...");

function mountSideActions() {
    // Check if it already exists
    if (document.getElementById('custom-side-actions')) return;

    // Create container
    const container = document.createElement('div');
    container.id = 'custom-side-actions';
    
    // Icons (Feather Icons style - clean, professional, outline)
    const calendarIcon = `<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="action-icon"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg>`;
    
    const checkIcon = `<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="action-icon"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg>`;

    // Expanded Content
    const expandedContent = `
        <div class="side-action-title" align="center">¿Que deseas hacer?</div>
        <a href="https://api.esssentia.com/widget/booking/40jUTsF29HZduZ4WKKIJ" target="_blank" class="side-action-btn primary">
            ${calendarIcon}
            Agendar Mini Sesión
        </a>
        <a href="https://landing.esssentia.com/confirmation-page-226388" target="_blank" class="side-action-btn secondary">
            ${checkIcon}
            Confirmar Inscripción
        </a>
    `;

    container.innerHTML = expandedContent;

    // Append to body
    document.body.appendChild(container);
    
    // Create responsive toggle button (icon only) if needed, but CSS handles hover expand.
    // We will inject the bolt icon via CSS background or just rely on CSS ::after if content matches, 
    // but user wanted NO emojis. CSS content string cannot be SVG easily.
    // Better to insert the icon in HTML and hide/show via CSS.
    
    const toggleIcon = document.createElement('div');
    toggleIcon.className = 'mobile-toggle-icon';
    toggleIcon.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon></svg>`;
    container.appendChild(toggleIcon);
}

// Attempt to mount immediately and on mutations
mountSideActions();

// Observer to ensure it stays mounted if app re-renders root
const observer = new MutationObserver(() => {
    mountSideActions();
});

observer.observe(document.body, { childList: true, subtree: true });
