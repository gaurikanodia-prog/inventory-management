---
name: vue-saas-redesign
description: Redesign a Vue 3 application's UI into a modern, professional SaaS-style interface, replacing a top navigation bar with a collapsible vertical sidebar on the left, introducing a consistent spacing, color and type system via design tokens, and polishing shared elements (cards, tables, buttons, badges, forms, empty/loading states) so every page inherits the new look. Use this skill whenever someone wants to modernize, restyle, "make professional", "make it look like a real SaaS product", move the nav to a sidebar, add a left nav/side menu, fix inconsistent spacing, or otherwise overhaul the look and layout of a Vue / Vite / Vue Router app, even if they don't say "SaaS" or "redesign". Not for adding features, changing data or API logic, or React/Svelte apps.
---

# Vue 3 SaaS Redesign

Turn a Vue 3 app into a modern SaaS-style product, similar in feel to Linear, Vercel or Stripe's dashboards: a left sidebar for navigation, a slim top bar, generous and consistent spacing, a restrained palette, and crisp shared components.

The point of this skill is **leverage**. Most Vue apps repeat a handful of shared building blocks (page header, card, stat tile, table, badge, button) across every view. If you redesign the *shell* and the *shared styles*, every page improves at once without touching page logic. That keeps the change large in visual impact but small in risk.

## What a run changes, and what it doesn't

**Changes**
- The app shell: top nav becomes a left sidebar with a top bar inside the content area
- A design-token layer (CSS custom properties) for spacing, color, radius, type, shadow and layout
- Global and shared component styles, re-expressed in tokens
- Obvious one-off spacing inconsistencies in views (stray pixel values that fight the system)

**Doesn't change**
- Data fetching, API calls, stores, routes' paths, component logic or props
- Page-specific layouts beyond spacing fixes (no rearranging a page's sections)
- The project's dependencies: don't add Tailwind, a UI kit or an icon library unless the app already uses one

If the user asks for more (for example, "also redesign the dashboard page"), do that as a separate, explicit step after the shell is done.

## Workflow

### 1. Survey the app before designing anything

Read before you write. You need to know:

- **Entry and router:** `src/main.(js|ts)` and any `router/` file. List every route, its path and the label shown in the current nav.
- **Current shell:** usually `App.vue`. Find the nav markup, what else lives in the header (logo, user/profile menu, language switcher, global filters, search), and the `<router-view>`.
- **Global styles:** non-scoped `<style>` in `App.vue`, `src/style.css`, `src/assets/*.css`, `main.css`. Note existing colors, fonts and the class names that views rely on.
- **Shared class vocabulary:** grep the views for the classes they use most (`class="card"`, `stat-card`, `badge`, `page-header`, `table-container`, ...). These are your leverage points: restyle them globally; don't rename them.
- **Styling approach:** check `package.json`. Tailwind means you express tokens in `tailwind.config` and utilities. A UI library (Vuetify, Element Plus, PrimeVue, Quasar, Naive UI) means you use its layout primitives (for example `v-navigation-drawer`, `el-aside`) and theme API instead of fighting it with CSS. Plain CSS means follow this skill as written.
- **Component style:** `<script setup>` vs `setup()` vs the Options API, JS vs TS. Match whatever the app already uses.
- **Project rules:** read `CLAUDE.md`, `README`, any design-system notes. **The project's design rules beat this skill's defaults:** if the project says "slate palette, no emojis", that's the palette and there are no emojis. Tooling instructions in those files (use a particular subagent, MCP server or test runner) apply only if those tools actually exist in your environment. If they don't, carry on and mention it in the report.
- **Existing overlays:** find the z-index of modals, dropdowns and toasts, and note which header widgets open dropdowns, and in which direction. You need both for step 4.
- **Dense content:** note KPI grids (`grid-template-columns: repeat(auto-fit, minmax(...))`), large currency values and wide tables. The sidebar takes about 250px of width from every page, and these are what break first.
- **i18n:** if nav labels go through `t()` or `$t()`, keep using those keys. Any new visible text needs keys in *every* locale file.

Write a short survey note for yourself (routes, shell parts, global style files, top shared classes, constraints) before moving on.

### 2. Capture "before" screenshots

If "before" screenshots already exist (the user or an earlier run took them), reuse them. Otherwise, if the dev server can run, screenshot each route at 1440 wide plus one at 390 wide, so you and the user can compare later. `scripts/screenshot.sh` wraps headless Chrome and handles phone widths correctly:

```bash
bash <skill-dir>/scripts/screenshot.sh http://localhost:3000/ before-home.png 1440 900
bash <skill-dir>/scripts/screenshot.sh http://localhost:3000/ before-home-mobile.png 390 844
```

If Chrome isn't available, skip this step and say so in your report. Don't install anything to get screenshots.

### 3. Establish design tokens

Create a single tokens file (for example `src/styles/tokens.css`) and import it once from the entry file or the root component. Start from `references/tokens.css`, which is a complete, sensible default, then **adapt it to the app's existing brand**: keep its primary color, its neutral family (slate, gray, zinc) and its font if one is set. The goal is "this app, but grown up", not a different product.

Tokens give consistency for free. Once spacing comes from a 4px scale and colors from named roles, pages stop drifting. Use roles (`--color-text-muted`, `--color-border`), not raw hues, in component styles, so a later theme or dark mode is a one-file change.

### 4. Build the shell

Use `references/AppShell.example.vue` as the reference implementation. Adapt it rather than copying it blindly. Structure:

```
+----------+--------------------------------------+
| Brand    | Breadcrumb      . language . user    |  <- top bar
|          +--------------------------------------+
| Nav      | (global filter bar, if the app has    |
|  items   |  one, sits here, under the top bar)   |
|          +--------------------------------------+
|          |                                      |
|          |  <router-view />  (scrolls)          |
| -------- |                                      |
| Collapse |                                      |
+----------+--------------------------------------+
```

Guidelines, with the reasoning behind them:

- **Move existing components; don't rewrite them.** The profile menu, language switcher, filter bar and modals already work. Relocate them into the new slots and restyle their containers. Rewriting them risks breaking behavior you didn't read closely.
- **Widgets that open dropdowns go in the top bar, not the sidebar footer.** Most existing profile menus and language switchers drop *down* and to the right. The sidebar clips overflow, and its footer sits at the bottom of the screen, so a dropdown there gets cut off or opens off-screen. The sidebar footer is for things without popovers, like the collapse toggle or a version label. Put a dropdown widget in the sidebar only if you've confirmed it opens upward and can escape the sidebar's overflow.
- **Drive the nav from one array** of `{ path, labelKey or label, icon }` that is rendered in a loop. This prevents the inconsistent per-link markup that top navs often accumulate. Use the route paths that already exist.
- **Active state** comes from Vue Router: `router-link-active` / `router-link-exact-active`, or `useRoute()`. Treat `/` as exact-match only, otherwise "Home" lights up everywhere. Set `aria-current="page"` on the active link.
- **Icons:** use inline SVG (24px grid, 1.75 stroke, `currentColor`). `references/icons.md` has a small set of common nav icons. Pick ones that fit each route's meaning. Use no emoji, and add no icon package unless the app already has one.
- **Top bar shows a breadcrumb by default** (app or section name, then the current page, taken from the active nav item's label so it stays translated). Most views already render their own page heading, and a second big title in the top bar would duplicate it. Use a plain title instead only when the views have no headings of their own.
- **No hard-coded UI text.** The reference shell writes "Skip to content", "Collapse sidebar" and similar labels in English for readability. In an app with i18n, every one of those, including `aria-label` values, gets a key in every locale file. Also check for nav labels the old nav hard-coded (it happens) and give them keys too.
- **Responsive behavior:**
  - At 1024px and wider, a full sidebar (about 248px), collapsible to a 72px icon rail. Remember the user's choice in `localStorage`.
  - From 768px to 1023px, start as the icon rail.
  - Below 768px, the sidebar is hidden and becomes an off-canvas drawer opened by a menu button in the top bar, with a backdrop. It closes on backdrop click, on Escape and on route change.
- **Layering:** the sidebar z-index must stay *below* the app's modals and dropdowns. Check the existing modal z-index and set the sidebar beneath it.
- **Accessibility:** `<nav aria-label="Main">`, a real `<button>` for the collapse toggle with `aria-expanded`, visible `:focus-visible` rings, a "Skip to content" link, and labels or tooltips that remain on the icon rail via `title` or a visually hidden span.

### 5. Restyle shared building blocks

Rewrite the global definitions of the classes you found in step 1 using tokens. Typical set and target feel:

| Element | Target |
|---|---|
| Page | Content padding `--space-8` on desktop, `--space-4` on mobile; max width around 1440px; sections separated by `--space-6` |
| Page header | Title at `--text-2xl`, semibold, tight tracking; muted one-line description; optional actions aligned right |
| Card | Surface color, 1px `--color-border`, `--radius-lg`, `--shadow-xs` at most; header separated by a border, not a heavy background |
| Stat / KPI tile | Small muted uppercase label, large tabular-nums value, optional delta in a status color |
| Table | Header row at `--text-xs`, muted uppercase with letter spacing, on a subtle surface; rows with `--space-3` vertical padding; hairline row dividers; hover tint; numbers right-aligned with `tabular-nums` |
| Buttons | Primary (solid brand), secondary (bordered), ghost; 36px default height; clear disabled and focus states |
| Badges | Pill, `--text-xs`, tinted background with a darker text of the same hue; one per status color |
| Inputs and selects | 36px height, `--radius-md`, border, focus ring in the primary color |
| Loading, empty, error | Centered, muted, with consistent padding. Errors use the danger color on a tinted background, never raw red text |

Keep class names stable. If a view relies on `.stat-card.warning .stat-value`, that selector still has to work.

### 6. Spacing consistency pass

Skim each view's scoped styles for values that fight the system: margins like `17px`, mixed `rem` and `px` for the same purpose, cards that each set their own padding, and views that keep private copies of global styles (delete the copy so the page inherits the shared look). Replace these with tokens. Keep the pass mechanical: you're aligning to the scale, not redesigning the page. Leave anything you're unsure about and mention it in the report.

**Then re-check what the narrower content area broke.** The sidebar takes about 250px from every page, and the usual casualties are:
- **KPI and card grids** that now wrap awkwardly (for example 4 tiles then 1). Lower the `minmax()` minimum, or let the grid fit one more or one fewer column on purpose.
- **Large numbers** (currency totals) overflowing their tile. Use a slightly smaller value size, `tabular-nums`, and `min-width: 0` on grid children.
- **Table cells** that now break mid-token, such as SKUs or codes split at hyphens. Put `white-space: nowrap` on short identifier and number columns only. Applying it to every header makes wide tables worse.

### 7. Verify

Do all of these. A redesign that looks right on one page and breaks another is worse than no redesign.

1. **Build:** run the project's build command (for example `npm run build`). It must pass.
2. **Every route renders:** run the dev server and screenshot every route at 1440 wide. Also capture at least one page at 390 wide, with the mobile drawer closed and open.
3. **No logic changes:** review `git diff` for each `<script>` block. Expected script changes are limited to imports, new shell state (collapsed, drawer open) and the nav items array. Anything else needs a reason.
4. **Overlays:** open a modal and a header dropdown, and confirm each covers the sidebar and isn't clipped.
5. **i18n:** switch locale, if the app has more than one. Check that longer or CJK labels don't overflow the sidebar, and that the rail tooltips are translated.
6. **Keyboard:** Tab through the sidebar. Focus must be visible, and Enter must navigate.

Steps 4–6 need clicks or localStorage that a plain screenshot can't do. `references/verification.md` has a ready-made way to do them with only headless Chrome, plus how to report what can't be checked visually. Look at every screenshot you take before reporting. A screenshot you didn't look at verifies nothing.

### 8. Report

Tell the user, in plain language:
- What changed visually, with before and after screenshots if you took them
- The files added and changed (tokens, shell, global styles, and any views touched for spacing)
- Anything you deliberately left alone, and suggested next steps (for example "the Dashboard page would benefit from its own layout pass")

## Reference files

- `references/tokens.css`: default token set (spacing, color roles, type, radius, shadow, layout). Read it in step 3.
- `references/AppShell.example.vue`: a sidebar shell with collapse, rail, mobile drawer, active state and accessibility. Read it in step 4.
- `references/icons.md`: inline SVG nav icons. Read it in step 4.
- `references/verification.md`: how to capture locale, modal and drawer states, and how to report checks that can't be seen in a screenshot. Read it in step 7.
- `scripts/screenshot.sh`: headless Chrome screenshot helper, including phone widths, used in steps 2 and 7.
