<!--
  Reference SaaS app shell: left sidebar + top bar + scrolling content.
  Adapt, don't paste blindly:
    - Replace NAV_ITEMS with the app's real routes and label keys/labels.
    - Slot the app's EXISTING components (profile menu, language switcher,
      global filter bar) where the comments say; don't rewrite them.
    - Match the app's script style (<script setup> shown; convert to setup()
      or Options API if that's what the app uses).
    - Drop the useI18n import if the app has no i18n; use plain labels.
    - The English strings below ("Skip to content", "Collapse sidebar",
      aria-labels, ...) are placeholders for readability. In an i18n app, give
      every one a key in every locale file.
  Depends on the tokens in tokens.css.
-->
<template>
  <div
    class="shell"
    :class="{ 'is-collapsed': collapsed, 'is-drawer-open': drawerOpen }"
  >
    <a class="skip-link" href="#main-content">Skip to content</a>

    <!-- Mobile drawer backdrop -->
    <div v-if="drawerOpen" class="drawer-backdrop" @click="drawerOpen = false" />

    <aside class="sidebar" :aria-label="'Sidebar'">
      <div class="sidebar-brand">
        <div class="brand-mark" aria-hidden="true">{{ brandInitial }}</div>
        <div class="brand-text">
          <span class="brand-name">{{ brandName }}</span>
          <span class="brand-sub">{{ brandSubtitle }}</span>
        </div>
      </div>

      <nav class="sidebar-nav" aria-label="Main">
        <router-link
          v-for="item in NAV_ITEMS"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          :class="{ 'is-active': isActive(item.path) }"
          :aria-current="isActive(item.path) ? 'page' : undefined"
          :title="collapsed ? label(item) : undefined"
        >
          <span class="nav-icon" aria-hidden="true" v-html="item.icon" />
          <span class="nav-label">{{ label(item) }}</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <!-- Only popover-free controls here. Dropdown widgets (profile menu,
             language switcher) go in the top bar: the sidebar clips overflow. -->
        <button
          type="button"
          class="collapse-toggle"
          :aria-expanded="!collapsed"
          :aria-label="collapsed ? 'Expand sidebar' : 'Collapse sidebar'"
          @click="collapsed = !collapsed"
        >
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor"
               stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path :d="collapsed ? 'M9 6l6 6-6 6' : 'M15 6l-6 6 6 6'" />
          </svg>
        </button>
      </div>
    </aside>

    <div class="main-column">
      <header class="topbar">
        <button
          type="button"
          class="menu-button"
          aria-label="Open navigation"
          :aria-expanded="drawerOpen"
          @click="drawerOpen = true"
        >
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor"
               stroke-width="1.75" stroke-linecap="round" aria-hidden="true">
            <path d="M4 6h16M4 12h16M4 18h16" />
          </svg>
        </button>
        <!-- Breadcrumb, not a big title: views usually render their own heading -->
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <span class="breadcrumb-root">{{ brandName }}</span>
          <span class="breadcrumb-sep" aria-hidden="true">/</span>
          <span class="breadcrumb-current" aria-current="page">{{ currentTitle }}</span>
        </nav>
        <div class="topbar-actions">
          <!-- Existing <LanguageSwitcher />, <ProfileMenu />, search, notifications -->
        </div>
      </header>

      <!-- Existing global filter bar, if any, goes here -->

      <main id="main-content" class="content" tabindex="-1">
        <div class="content-inner">
          <router-view />
        </div>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'
// import { useI18n } from './composables/useI18n'   // if the app has i18n

const ICONS = {
  home: '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/></svg>'
  // ...see icons.md
}

// One source of truth for navigation. Use the app's existing paths.
const NAV_ITEMS = [
  { path: '/', label: 'Overview', icon: ICONS.home }
  // { path: '/orders', labelKey: 'nav.orders', icon: ICONS.orders },
]

const brandName = 'Acme'
const brandSubtitle = 'Operations'
const brandInitial = computed(() => brandName.charAt(0))

const route = useRoute()
// const { t } = useI18n()
const label = (item) => (item.labelKey ? /* t(item.labelKey) */ item.labelKey : item.label)

// "/" must match exactly, otherwise it would be active on every page
const isActive = (path) => (path === '/' ? route.path === '/' : route.path.startsWith(path))

const currentTitle = computed(() => {
  const item = NAV_ITEMS.find((i) => isActive(i.path))
  return item ? label(item) : ''
})

// Collapsed rail: remembered across visits; tablets start collapsed
const STORAGE_KEY = 'sidebar-collapsed'
const saved = localStorage.getItem(STORAGE_KEY)
const collapsed = ref(saved !== null ? saved === 'true' : window.innerWidth < 1024)
watch(collapsed, (v) => localStorage.setItem(STORAGE_KEY, String(v)))

// Mobile drawer: closes on navigation and Escape
const drawerOpen = ref(false)
watch(() => route.path, () => { drawerOpen.value = false })
const onKeydown = (e) => { if (e.key === 'Escape') drawerOpen.value = false }
onMounted(() => window.addEventListener('keydown', onKeydown))
onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown))
</script>

<style>
/* Global (not scoped) because the shell defines page-level layout. */
body {
  margin: 0;
  background: var(--color-bg);
  color: var(--color-text);
  font-family: var(--font-sans);
  font-size: var(--text-base);
  line-height: var(--leading-normal);
  -webkit-font-smoothing: antialiased;
}

.shell {
  display: grid;
  grid-template-columns: var(--sidebar-width) minmax(0, 1fr);
  min-height: 100vh;
  transition: grid-template-columns var(--duration-base) var(--ease-out);
}
.shell.is-collapsed { grid-template-columns: var(--sidebar-width-collapsed) minmax(0, 1fr); }

.skip-link {
  position: absolute; left: var(--space-2); top: -40px; z-index: 100;
  background: var(--color-surface); padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-md); box-shadow: var(--shadow-md);
}
.skip-link:focus { top: var(--space-2); }

/* ---- Sidebar ---- */
.sidebar {
  position: sticky; top: 0; height: 100vh; z-index: var(--z-sidebar);
  display: flex; flex-direction: column;
  background: var(--sidebar-bg); border-right: 1px solid var(--sidebar-border);
  overflow: hidden;
}
.sidebar-brand {
  display: flex; align-items: center; gap: var(--space-3);
  height: var(--topbar-height); padding: 0 var(--space-4);
  border-bottom: 1px solid var(--sidebar-border);
}
.brand-mark {
  flex: none; width: 32px; height: 32px; border-radius: var(--radius-md);
  display: grid; place-items: center;
  background: var(--sidebar-accent); color: #fff; font-weight: var(--weight-bold);
}
.brand-text { display: flex; flex-direction: column; min-width: 0; }
.brand-name { color: var(--sidebar-text-active); font-weight: var(--weight-semibold); font-size: var(--text-base); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.brand-sub { color: var(--sidebar-text-muted); font-size: var(--text-xs); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

.sidebar-nav { flex: 1; display: flex; flex-direction: column; gap: 2px; padding: var(--space-3); overflow-y: auto; }
.nav-item {
  display: flex; align-items: center; gap: var(--space-3);
  height: 36px; padding: 0 var(--space-3); border-radius: var(--radius-md);
  color: var(--sidebar-text); text-decoration: none; font-weight: var(--weight-medium);
  white-space: nowrap; position: relative;
  transition: background-color var(--duration-fast), color var(--duration-fast);
}
.nav-item:hover { background: var(--sidebar-item-hover); color: var(--sidebar-text-active); }
.nav-item.is-active { background: var(--sidebar-item-active); color: var(--sidebar-text-active); }
.nav-item.is-active::before {
  content: ""; position: absolute; left: calc(-1 * var(--space-3)); top: 8px; bottom: 8px;
  width: 3px; border-radius: 0 3px 3px 0; background: var(--sidebar-accent);
}
.nav-icon { flex: none; display: grid; place-items: center; width: 20px; height: 20px; }
.nav-label { overflow: hidden; text-overflow: ellipsis; }

.sidebar-footer {
  display: flex; flex-direction: column; gap: var(--space-2);
  padding: var(--space-3); border-top: 1px solid var(--sidebar-border);
}
.collapse-toggle {
  display: grid; place-items: center; height: 32px; border-radius: var(--radius-md);
  background: transparent; border: 0; color: var(--sidebar-text-muted); cursor: pointer;
}
.collapse-toggle:hover { background: var(--sidebar-item-hover); color: var(--sidebar-text-active); }

/* Collapsed rail: hide text, center icons */
.is-collapsed .brand-text,
.is-collapsed .nav-label { display: none; }
.is-collapsed .sidebar-brand { justify-content: center; padding: 0; }
.is-collapsed .nav-item { justify-content: center; padding: 0; }

/* ---- Main column ---- */
.main-column { display: flex; flex-direction: column; min-width: 0; }
.topbar {
  position: sticky; top: 0; z-index: var(--z-topbar);
  display: flex; align-items: center; gap: var(--space-3);
  height: var(--topbar-height); padding: 0 var(--space-8);
  background: color-mix(in srgb, var(--color-surface) 88%, transparent);
  backdrop-filter: saturate(180%) blur(8px);
  border-bottom: 1px solid var(--color-border);
}
.breadcrumb { display: flex; align-items: center; gap: var(--space-2); min-width: 0; font-size: var(--text-base); }
.breadcrumb-root { color: var(--color-text-muted); white-space: nowrap; }
.breadcrumb-sep { color: var(--color-text-subtle); }
.breadcrumb-current { color: var(--color-text); font-weight: var(--weight-semibold); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.topbar-actions { margin-left: auto; display: flex; align-items: center; gap: var(--space-2); }
.menu-button {
  display: none; place-items: center; width: 36px; height: 36px; margin-left: calc(-1 * var(--space-2));
  border: 0; background: transparent; border-radius: var(--radius-md); color: var(--color-text-secondary); cursor: pointer;
}
.menu-button:hover { background: var(--color-surface-hover); }

.content { flex: 1; outline: none; }
.content-inner { max-width: var(--content-max-width); margin: 0 auto; padding: var(--space-8); }

/* ---- Focus ---- */
.nav-item:focus-visible,
.collapse-toggle:focus-visible,
.menu-button:focus-visible {
  outline: 2px solid var(--sidebar-accent); outline-offset: 2px;
}

/* ---- Mobile: off-canvas drawer ---- */
@media (max-width: 767px) {
  .shell, .shell.is-collapsed { grid-template-columns: minmax(0, 1fr); }
  .sidebar {
    position: fixed; left: 0; top: 0; bottom: 0; width: var(--sidebar-width); z-index: var(--z-drawer);
    transform: translateX(-100%); transition: transform var(--duration-base) var(--ease-out);
  }
  .is-drawer-open .sidebar { transform: none; box-shadow: var(--shadow-lg); }
  /* The drawer always shows labels, even if the desktop rail was collapsed.
     Restore each element's ORIGINAL display value (brand-text is a flex column);
     `initial` would reset it to inline and break the two-line brand. */
  .is-collapsed .brand-text { display: flex; }
  .is-collapsed .nav-label { display: inline; }
  .breadcrumb-root, .breadcrumb-sep { display: none; }
  /* Keep the closed drawer out of the Tab order */
  .shell:not(.is-drawer-open) .sidebar { visibility: hidden; }
  .shell:not(.is-drawer-open) .sidebar { transition: transform var(--duration-base) var(--ease-out), visibility 0s var(--duration-base); }
  .is-collapsed .sidebar-brand { justify-content: flex-start; padding: 0 var(--space-4); }
  .is-collapsed .nav-item { justify-content: flex-start; padding: 0 var(--space-3); }
  .collapse-toggle { display: none; }
  .drawer-backdrop { position: fixed; inset: 0; z-index: var(--z-drawer-backdrop); background: rgba(15, 23, 42, 0.45); }
  .menu-button { display: grid; }
  .topbar { padding: 0 var(--space-4); }
  .content-inner { padding: var(--space-4); }
}
</style>
