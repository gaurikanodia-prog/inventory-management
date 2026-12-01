<template>
  <div
    class="app shell"
    :class="{ 'is-collapsed': collapsed, 'is-drawer-open': drawerOpen }"
  >
    <a class="skip-link" href="#main-content">{{ t('shell.skipToContent') }}</a>

    <div v-if="drawerOpen" class="drawer-backdrop" @click="drawerOpen = false" />

    <aside id="app-sidebar" class="sidebar">
      <div class="sidebar-brand">
        <div class="brand-mark" aria-hidden="true">{{ brandInitial }}</div>
        <div class="brand-text">
          <span class="brand-name">{{ t('nav.companyName') }}</span>
          <span class="brand-sub">{{ t('nav.subtitle') }}</span>
        </div>
      </div>

      <nav class="sidebar-nav" :aria-label="t('shell.mainNavigation')">
        <router-link
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          :class="{ 'is-active': isActive(item.path) }"
          :aria-current="isActive(item.path) ? 'page' : undefined"
          :title="collapsed ? t(item.labelKey) : undefined"
        >
          <span class="nav-icon" aria-hidden="true" v-html="item.icon" />
          <span class="nav-label">{{ t(item.labelKey) }}</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <button
          type="button"
          class="collapse-toggle"
          :aria-expanded="!collapsed"
          aria-controls="app-sidebar"
          :aria-label="collapsed ? t('shell.expandSidebar') : t('shell.collapseSidebar')"
          :title="collapsed ? t('shell.expandSidebar') : t('shell.collapseSidebar')"
          @click="collapsed = !collapsed"
        >
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor"
               stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <rect x="3" y="4" width="18" height="16" rx="2" />
            <path d="M9 4v16" />
            <path :d="collapsed ? 'M13 10l2 2-2 2' : 'M16 10l-2 2 2 2'" />
          </svg>
          <span class="collapse-label">{{ t('shell.collapseSidebar') }}</span>
        </button>
      </div>
    </aside>

    <div class="main-column">
      <header class="topbar">
        <button
          type="button"
          class="menu-button"
          :aria-label="t('shell.openNavigation')"
          :aria-expanded="drawerOpen"
          aria-controls="app-sidebar"
          @click="drawerOpen = true"
        >
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor"
               stroke-width="1.75" stroke-linecap="round" aria-hidden="true">
            <path d="M4 6h16M4 12h16M4 18h16" />
          </svg>
        </button>

        <nav class="breadcrumb" :aria-label="t('shell.breadcrumb')">
          <span class="breadcrumb-root">{{ t('nav.companyName') }}</span>
          <svg class="breadcrumb-sep" viewBox="0 0 24 24" width="14" height="14" fill="none"
               stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true">
            <path d="M9 6l6 6-6 6" />
          </svg>
          <span class="breadcrumb-current" aria-current="page">{{ currentTitle }}</span>
        </nav>

        <div class="topbar-actions">
          <LanguageSwitcher />
          <ProfileMenu
            @show-profile-details="showProfileDetails = true"
            @show-tasks="showTasks = true"
          />
        </div>
      </header>

      <FilterBar />

      <main id="main-content" class="main-content" tabindex="-1">
        <div class="content-inner">
          <router-view />
        </div>
      </main>
    </div>

    <ProfileDetailsModal
      :is-open="showProfileDetails"
      @close="showProfileDetails = false"
    />

    <TasksModal
      :is-open="showTasks"
      :tasks="tasks"
      @close="showTasks = false"
      @add-task="addTask"
      @delete-task="deleteTask"
      @toggle-task="toggleTask"
    />
  </div>
</template>

<script>
import { ref, onMounted, onBeforeUnmount, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api } from './api'
import { useAuth } from './composables/useAuth'
import { useI18n } from './composables/useI18n'
import FilterBar from './components/FilterBar.vue'
import ProfileMenu from './components/ProfileMenu.vue'
import ProfileDetailsModal from './components/ProfileDetailsModal.vue'
import TasksModal from './components/TasksModal.vue'
import LanguageSwitcher from './components/LanguageSwitcher.vue'

// Inline nav icons: 24px grid, 1.75 stroke, currentColor (static strings, safe for v-html)
const svg = (paths) =>
  `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">${paths}</svg>`

const ICONS = {
  home: svg('<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/>'),
  box: svg('<path d="M21 8 12 3 3 8v8l9 5 9-5z"/><path d="m3 8 9 5 9-5"/><path d="M12 13v8"/>'),
  clipboard: svg('<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V3h6v1"/><path d="M9 10h6M9 14h6M9 18h3"/>'),
  wallet: svg('<rect x="3" y="6" width="18" height="14" rx="2"/><path d="M3 10h18"/><path d="M16 15h2"/><path d="M6 6V5a2 2 0 0 1 2-2h9"/>'),
  trending: svg('<path d="M3 17 9 11l4 4 8-8"/><path d="M15 7h6v6"/>'),
  truck: svg('<path d="M3 6h11v10H3z"/><path d="M14 10h4l3 3v3h-7"/><circle cx="7" cy="18" r="2"/><circle cx="17" cy="18" r="2"/>'),
  barChart: svg('<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>')
}

// Single source of truth for navigation (existing route paths, existing i18n keys)
const NAV_ITEMS = [
  { path: '/', labelKey: 'nav.overview', icon: ICONS.home },
  { path: '/inventory', labelKey: 'nav.inventory', icon: ICONS.box },
  { path: '/orders', labelKey: 'nav.orders', icon: ICONS.clipboard },
  { path: '/spending', labelKey: 'nav.finance', icon: ICONS.wallet },
  { path: '/demand', labelKey: 'nav.demandForecast', icon: ICONS.trending },
  { path: '/restocking', labelKey: 'nav.restocking', icon: ICONS.truck },
  { path: '/reports', labelKey: 'nav.reports', icon: ICONS.barChart }
]

const COLLAPSE_KEY = 'sidebar-collapsed'
const readCollapsed = () => {
  try {
    const saved = localStorage.getItem(COLLAPSE_KEY)
    if (saved !== null) return saved === 'true'
  } catch (e) { /* storage unavailable */ }
  return window.innerWidth < 1024
}

export default {
  name: 'App',
  components: {
    FilterBar,
    ProfileMenu,
    ProfileDetailsModal,
    TasksModal,
    LanguageSwitcher
  },
  setup() {
    const { currentUser } = useAuth()
    const { t } = useI18n()
    const route = useRoute()

    // ---- Shell state ----
    // "/" must match exactly, otherwise Overview is active on every page
    const isActive = (path) => (path === '/' ? route.path === '/' : route.path.startsWith(path))
    const currentTitle = computed(() => {
      const item = NAV_ITEMS.find((i) => isActive(i.path))
      return item ? t(item.labelKey) : ''
    })
    const brandInitial = computed(() => t('nav.companyName').charAt(0))

    const collapsed = ref(readCollapsed())
    watch(collapsed, (v) => {
      try { localStorage.setItem(COLLAPSE_KEY, String(v)) } catch (e) { /* ignore */ }
    })

    const drawerOpen = ref(false)
    watch(() => route.path, () => { drawerOpen.value = false })
    const onKeydown = (e) => { if (e.key === 'Escape') drawerOpen.value = false }
    onMounted(() => window.addEventListener('keydown', onKeydown))
    onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown))

    const showProfileDetails = ref(false)
    const showTasks = ref(false)
    const apiTasks = ref([])

    // Merge mock tasks from currentUser with API tasks
    const tasks = computed(() => {
      return [...currentUser.value.tasks, ...apiTasks.value]
    })

    const loadTasks = async () => {
      try {
        apiTasks.value = await api.getTasks()
      } catch (err) {
        console.error('Failed to load tasks:', err)
      }
    }

    const addTask = async (taskData) => {
      try {
        const newTask = await api.createTask(taskData)
        // Add new task to the beginning of the array
        apiTasks.value.unshift(newTask)
      } catch (err) {
        console.error('Failed to add task:', err)
      }
    }

    const deleteTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const isMockTask = currentUser.value.tasks.some(t => t.id === taskId)

        if (isMockTask) {
          // Remove from mock tasks
          const index = currentUser.value.tasks.findIndex(t => t.id === taskId)
          if (index !== -1) {
            currentUser.value.tasks.splice(index, 1)
          }
        } else {
          // Remove from API tasks
          await api.deleteTask(taskId)
          apiTasks.value = apiTasks.value.filter(t => t.id !== taskId)
        }
      } catch (err) {
        console.error('Failed to delete task:', err)
      }
    }

    const toggleTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const mockTask = currentUser.value.tasks.find(t => t.id === taskId)

        if (mockTask) {
          // Toggle mock task status
          mockTask.status = mockTask.status === 'pending' ? 'completed' : 'pending'
        } else {
          // Toggle API task
          const updatedTask = await api.toggleTask(taskId)
          const index = apiTasks.value.findIndex(t => t.id === taskId)
          if (index !== -1) {
            apiTasks.value[index] = updatedTask
          }
        }
      } catch (err) {
        console.error('Failed to toggle task:', err)
      }
    }

    onMounted(loadTasks)

    return {
      t,
      navItems: NAV_ITEMS,
      isActive,
      currentTitle,
      brandInitial,
      collapsed,
      drawerOpen,
      showProfileDetails,
      showTasks,
      tasks,
      addTask,
      deleteTask,
      toggleTask
    }
  }
}
</script>


<style>
/* ==========================================================================
   Base
   ========================================================================== */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: var(--font-sans);
  font-size: var(--text-base);
  line-height: var(--leading-normal);
  background: var(--color-bg);
  color: var(--color-text);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

button,
input,
select,
textarea {
  font-family: inherit;
}

:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 2px;
}

/* ==========================================================================
   App shell: sidebar + top bar + scrolling content
   ========================================================================== */
.shell {
  display: grid;
  grid-template-columns: var(--sidebar-width) minmax(0, 1fr);
  min-height: 100vh;
  transition: grid-template-columns var(--duration-base) var(--ease-out);
}

.shell.is-collapsed {
  grid-template-columns: var(--sidebar-width-collapsed) minmax(0, 1fr);
}

.skip-link {
  position: absolute;
  left: var(--space-2);
  top: -48px;
  z-index: 100;
  padding: var(--space-2) var(--space-3);
  background: var(--color-surface);
  color: var(--color-primary);
  font-weight: var(--weight-medium);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-md);
  text-decoration: none;
}

.skip-link:focus {
  top: var(--space-2);
}

/* ---- Sidebar ---- */
.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  z-index: var(--z-sidebar);
  display: flex;
  flex-direction: column;
  background: var(--sidebar-bg);
  border-right: 1px solid var(--sidebar-border);
  overflow: hidden;
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: var(--topbar-height);
  padding: 0 var(--space-3) 0 var(--space-4);
  border-bottom: 1px solid var(--sidebar-border);
  flex: none;
}

.brand-mark {
  flex: none;
  width: 32px;
  height: 32px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-md);
  background: var(--sidebar-accent);
  color: #ffffff;
  font-weight: var(--weight-bold);
  font-size: var(--text-md);
}

.brand-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
  line-height: var(--leading-tight);
}

.brand-name {
  color: var(--sidebar-text-active);
  font-weight: var(--weight-semibold);
  font-size: var(--text-base);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.brand-sub {
  margin-top: 2px;
  color: var(--sidebar-text-muted);
  font-size: var(--text-xs);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-nav {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: var(--space-3);
  overflow-y: auto;
}

.nav-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: 36px;
  padding: 0 var(--space-3);
  border-radius: var(--radius-md);
  color: var(--sidebar-text);
  font-size: var(--text-base);
  font-weight: var(--weight-medium);
  text-decoration: none;
  white-space: nowrap;
  transition: background-color var(--duration-fast), color var(--duration-fast);
}

.nav-item:hover {
  background: var(--sidebar-item-hover);
  color: var(--sidebar-text-active);
}

.nav-item.is-active {
  background: var(--sidebar-item-active);
  color: var(--sidebar-text-active);
}

.nav-item.is-active::before {
  content: '';
  position: absolute;
  left: calc(-1 * var(--space-3));
  top: 8px;
  bottom: 8px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--sidebar-accent);
}

.nav-icon {
  flex: none;
  display: grid;
  place-items: center;
  width: 20px;
  height: 20px;
  color: var(--sidebar-text-muted);
  transition: color var(--duration-fast);
}

.nav-item:hover .nav-icon,
.nav-item.is-active .nav-icon {
  color: var(--sidebar-text-active);
}

.nav-label {
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-footer {
  flex: none;
  padding: var(--space-3);
  border-top: 1px solid var(--sidebar-border);
}

.collapse-toggle {
  width: 100%;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: 36px;
  padding: 0 var(--space-3);
  border: 0;
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--sidebar-text-muted);
  font-size: var(--text-sm);
  font-weight: var(--weight-medium);
  cursor: pointer;
  white-space: nowrap;
  transition: background-color var(--duration-fast), color var(--duration-fast);
}

.collapse-toggle svg {
  flex: none;
  margin: 0 1px;
}

.collapse-toggle:hover {
  background: var(--sidebar-item-hover);
  color: var(--sidebar-text-active);
}

.nav-item:focus-visible,
.collapse-toggle:focus-visible {
  outline: 2px solid var(--sidebar-accent);
  outline-offset: -2px;
}

/* Collapsed rail: icons only */
.is-collapsed .brand-text,
.is-collapsed .nav-label,
.is-collapsed .collapse-label {
  display: none;
}

.is-collapsed .sidebar-brand {
  justify-content: center;
  padding: 0;
}

.is-collapsed .nav-item,
.is-collapsed .collapse-toggle {
  justify-content: center;
  padding: 0;
}

/* ---- Main column ---- */
.main-column {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.topbar {
  position: sticky;
  top: 0;
  z-index: var(--z-topbar);
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: var(--topbar-height);
  padding: 0 var(--space-8);
  background: var(--color-surface);
  border-bottom: 1px solid var(--color-border);
}

.menu-button {
  display: none;
  place-items: center;
  width: 36px;
  height: 36px;
  margin-left: calc(-1 * var(--space-2));
  border: 0;
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--color-text-secondary);
  cursor: pointer;
}

.menu-button:hover {
  background: var(--color-surface-hover);
  color: var(--color-text);
}

.breadcrumb {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  min-width: 0;
  font-size: var(--text-base);
}

.breadcrumb-root {
  color: var(--color-text-muted);
  white-space: nowrap;
}

.breadcrumb-sep {
  flex: none;
  color: var(--color-text-subtle);
}

.breadcrumb-current {
  color: var(--color-text);
  font-weight: var(--weight-semibold);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.topbar-actions {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.main-content {
  flex: 1;
  outline: none;
}

.content-inner {
  max-width: var(--content-max-width);
  margin: 0 auto;
  padding: var(--space-8);
}

/* ---- Tablet: start as rail (handled in script); tighten padding ---- */
@media (max-width: 1023px) {
  .topbar {
    padding: 0 var(--space-6);
  }

  .content-inner {
    padding: var(--space-6);
  }
}

/* ---- Mobile: off-canvas drawer ---- */
@media (max-width: 767px) {
  .shell,
  .shell.is-collapsed {
    grid-template-columns: minmax(0, 1fr);
  }

  .sidebar {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;
    width: var(--sidebar-width);
    z-index: var(--z-drawer);
    transform: translateX(-100%);
    /* Hide the closed drawer from Tab/screen readers; visibility flips after the slide-out */
    visibility: hidden;
    transition: transform var(--duration-base) var(--ease-out),
      visibility 0s linear var(--duration-base);
  }

  .is-drawer-open .sidebar {
    visibility: visible;
    transition: transform var(--duration-base) var(--ease-out);
    transform: none;
    box-shadow: var(--shadow-lg);
  }

  /* The drawer always shows labels, even if the desktop rail was collapsed */
  .is-collapsed .brand-text {
    display: flex;
  }

  .is-collapsed .nav-label {
    display: inline;
  }

  .is-collapsed .sidebar-brand {
    justify-content: flex-start;
    padding: 0 var(--space-4);
  }

  .is-collapsed .nav-item {
    justify-content: flex-start;
    padding: 0 var(--space-3);
  }

  .sidebar-footer {
    display: none;
  }

  .drawer-backdrop {
    position: fixed;
    inset: 0;
    z-index: var(--z-drawer-backdrop);
    background: rgba(15, 23, 42, 0.45);
  }

  .menu-button {
    display: grid;
  }

  .topbar {
    padding: 0 var(--space-4);
  }

  .breadcrumb-root,
  .breadcrumb-sep {
    display: none;
  }

  .content-inner {
    padding: var(--space-4);
  }
}

/* ==========================================================================
   Shared building blocks (class names are used across views; keep them stable)
   ========================================================================== */

/* ---- Page header ---- */
.page-header {
  margin-bottom: var(--space-6);
}

.page-header h2 {
  font-size: var(--text-2xl);
  font-weight: var(--weight-semibold);
  line-height: var(--leading-tight);
  letter-spacing: var(--tracking-tight);
  color: var(--color-text);
  margin-bottom: var(--space-1);
}

.page-header p {
  color: var(--color-text-muted);
  font-size: var(--text-base);
}

/* ---- Stat / KPI tiles ---- */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: var(--space-4);
  margin-bottom: var(--space-6);
}

.stat-card {
  background: var(--color-surface);
  padding: var(--space-5);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xs);
  transition: border-color var(--duration-fast), box-shadow var(--duration-fast);
}

.stat-card:hover {
  border-color: var(--color-border-strong);
  box-shadow: var(--shadow-sm);
}

.stat-label {
  color: var(--color-text-muted);
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  text-transform: uppercase;
  letter-spacing: var(--tracking-wide);
  margin-bottom: var(--space-2);
}

.stat-value {
  font-size: var(--text-3xl);
  font-weight: var(--weight-semibold);
  line-height: var(--leading-tight);
  letter-spacing: var(--tracking-tight);
  color: var(--color-text);
  font-variant-numeric: tabular-nums;
}

.stat-card.warning .stat-value {
  color: var(--color-warning);
}

.stat-card.success .stat-value {
  color: var(--color-success);
}

.stat-card.danger .stat-value {
  color: var(--color-danger);
}

.stat-card.info .stat-value {
  color: var(--color-info);
}

/* ---- Card ---- */
.card {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xs);
  padding: var(--space-5);
  margin-bottom: var(--space-6);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-4);
  margin-bottom: var(--space-4);
  padding-bottom: var(--space-4);
  border-bottom: 1px solid var(--color-border);
}

.card-title {
  font-size: var(--text-md);
  font-weight: var(--weight-semibold);
  letter-spacing: var(--tracking-tight);
  color: var(--color-text);
}

/* ---- Table ---- */
.table-container {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-variant-numeric: tabular-nums;
}

thead {
  background: var(--color-surface-muted);
  border-top: 1px solid var(--color-border);
  border-bottom: 1px solid var(--color-border);
}

th {
  text-align: left;
  padding: var(--space-2) var(--space-3);
  font-weight: var(--weight-semibold);
  color: var(--color-text-muted);
  font-size: var(--text-xs);
  text-transform: uppercase;
  letter-spacing: var(--tracking-wide);
}

td {
  padding: var(--space-3);
  border-top: 1px solid var(--color-border);
  color: var(--color-text-secondary);
  font-size: var(--text-base);
}

tbody tr:first-child td {
  border-top: 0;
}

tbody tr {
  transition: background-color var(--duration-fast) ease;
}

tbody tr:hover {
  background: var(--color-surface-muted);
}

td strong {
  color: var(--color-text);
  font-weight: var(--weight-semibold);
  white-space: nowrap;
}

/* ---- Badges ---- */
.badge {
  display: inline-flex;
  align-items: center;
  padding: 2px var(--space-2);
  border-radius: var(--radius-full);
  border: 1px solid transparent;
  font-size: var(--text-xs);
  font-weight: var(--weight-medium);
  line-height: 18px;
  white-space: nowrap;
}

.badge.success,
.badge.increasing {
  background: var(--color-success-soft);
  border-color: var(--color-success-border);
  color: var(--color-success);
}

.badge.warning,
.badge.medium {
  background: var(--color-warning-soft);
  border-color: var(--color-warning-border);
  color: var(--color-warning);
}

.badge.danger,
.badge.decreasing,
.badge.high {
  background: var(--color-danger-soft);
  border-color: var(--color-danger-border);
  color: var(--color-danger);
}

.badge.info,
.badge.low {
  background: var(--color-info-soft);
  border-color: var(--color-info-border);
  color: var(--color-info);
}

.badge.stable {
  background: var(--slate-100);
  border-color: var(--slate-200);
  color: var(--slate-700);
}

/* ---- Loading, empty, error ---- */
.loading {
  text-align: center;
  padding: var(--space-12) var(--space-4);
  color: var(--color-text-muted);
  font-size: var(--text-base);
}

.error {
  background: var(--color-danger-soft);
  border: 1px solid var(--color-danger-border);
  color: var(--color-danger);
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-md);
  margin: var(--space-4) 0;
  font-size: var(--text-base);
}
</style>
