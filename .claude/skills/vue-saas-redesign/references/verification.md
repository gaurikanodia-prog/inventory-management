# Verifying states that need setup (locale, modals, drawer)

`scripts/screenshot.sh` loads a URL and captures it, with no clicks and no localStorage. Some checks in step 7 need more than that: a non-default locale, an open modal, the mobile drawer open. If a browser automation tool such as Playwright MCP is available, use it. Otherwise, use a **temporary same-origin helper page**, which works with nothing but headless Chrome.

## Temporary helper page

Put a file in the app's dev-server root (for Vite, the `client/` folder next to `index.html`, or `public/`) so it's served from the **same origin** as the app. Same origin is what lets it set the app's localStorage and reach into the iframe's DOM.

```html
<!-- client/__shot.html : TEMPORARY, delete after verifying -->
<!doctype html>
<html><body style="margin:0">
<iframe id="f" style="border:0;width:100vw;height:100vh"></iframe>
<script>
  const p = new URLSearchParams(location.search)
  // 1. State that must exist before the app boots (e.g. locale, sidebar state)
  if (p.get('locale')) localStorage.setItem('app-locale', p.get('locale'))   // use the app's real key
  if (p.get('collapsed')) localStorage.setItem('sidebar-collapsed', p.get('collapsed'))
  const f = document.getElementById('f')
  // Phone widths: screenshot.sh adds ?w=390; centre an iframe of exactly that width
  if (p.get('w')) Object.assign(f.style, { width: p.get('w') + 'px', display: 'block', margin: '0 auto' })
  f.src = p.get('path') || '/'
  f.onload = () => setTimeout(() => {
    const doc = f.contentDocument
    // 2. Freeze transitions, so drawers and modals aren't captured mid-animation
    const s = doc.createElement('style')
    s.textContent = '*,*::before,*::after{transition:none!important;animation:none!important}'
    doc.head.appendChild(s)
    // 3. Optional click, e.g. ?click=.menu-button  or  ?click=.profile-trigger
    if (p.get('click')) doc.querySelector(p.get('click'))?.click()
  }, 3000)
</script>
</body></html>
```

Then capture it with the normal script, which also handles phone widths (for `__shot.html` URLs below 500px it passes `w=` to the helper rather than nesting it in a second iframe, which would stop the click from working):

```bash
bash scripts/screenshot.sh "http://localhost:3100/__shot.html?path=/inventory&locale=ja" inventory-ja.png 1440 900 6000
bash scripts/screenshot.sh "http://localhost:3100/__shot.html?path=/&click=.menu-button" home-mobile-drawer.png 390 844 6000
```

Find the app's locale storage key and the selectors for its menu and modal triggers in step 1; don't guess them.

**Delete the helper page when you're done,** and confirm `git status` doesn't list it. It must never be committed.

## Things screenshots won't tell you

- **Keyboard focus order:** headless capture can't Tab. Check the markup instead: a real `<button>` and `<a>` for every control, nothing focusable hidden off-canvas while the drawer is closed (use `visibility: hidden` or `inert` on the closed drawer), and `:focus-visible` styles present. Say in the report that this was checked by reading the code, not by hand.
- **Hover states:** the same applies. Confirm they exist in the CSS.
