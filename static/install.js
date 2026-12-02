(() => {
  const buttons = document.querySelectorAll('[data-install-app]');
  const guide = document.querySelector('#install-guide');
  const display = window.matchMedia('(display-mode: standalone)');
  let promptEvent;

  function updateButtons() {
    for (const button of buttons) button.hidden = display.matches || navigator.standalone === true;
  }

  window.addEventListener('beforeinstallprompt', event => {
    event.preventDefault();
    promptEvent = event;
  });
  window.addEventListener('appinstalled', () => {
    promptEvent = undefined;
    for (const button of buttons) button.hidden = true;
  });
  display.addEventListener('change', updateButtons);
  updateButtons();

  for (const button of buttons) button.addEventListener('click', async () => {
    if (promptEvent) {
      const event = promptEvent;
      promptEvent = undefined;
      try {
        await event.prompt();
        return;
      } catch {
        // The browser can expire an install prompt before it is used.
      }
    }
    const appleMobile = /iPhone|iPad|iPod/.test(navigator.userAgent)
      || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
    guide.querySelector('#install-instructions').textContent = appleMobile
      ? 'In Safari, tap Share, then Add to Home Screen. If shown, enable Open as Web App and tap Add.'
      : 'Open your browser menu and choose Install app or Add to Home screen. On desktop Safari, choose File → Add to Dock.';
    guide.showModal();
  });
})();
