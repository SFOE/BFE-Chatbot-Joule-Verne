<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useAccess } from '@/composables/useAccess'

const { t } = useI18n()
const route = useRoute()
const access = useAccess()

interface NavItem {
  to: string
  label: string
}

// Main pages. The Superset page is only offered to users who may use it.
const mainItems = computed<NavItem[]>(() => {
  const items: NavItem[] = [{ to: '/', label: t('nav_chat') }]
  if (access.superset) items.push({ to: '/superset', label: t('superset_link') })
  items.push({ to: '/kb-upload', label: t('kb_upload_link') })
  items.push({ to: '/help', label: t('help_link') })
  return items
})

// Rarely used admin pages live in a small menu, shown only to people with access.
const adminItems = computed<NavItem[]>(() => {
  const items: NavItem[] = []
  if (access.promptAdmin) items.push({ to: '/prompt-admin', label: t('prompt_admin_link') })
  if (access.statsAdmin) items.push({ to: '/stats-admin', label: t('stats_admin_link') })
  return items
})

function isActive(to: string): boolean {
  return to === '/' ? route.path === '/' : route.path === to || route.path.startsWith(`${to}/`)
}

const adminActive = computed(() => adminItems.value.some((item) => isActive(item.to)))

// Mobile: the whole bar collapses into a menu button.
const mobileOpen = ref(false)
// Admin dropdown (disclosure pattern: a button that shows / hides a list).
const adminOpen = ref(false)
const adminRoot = ref<HTMLElement | null>(null)
const adminButton = ref<HTMLButtonElement | null>(null)

function closeAll() {
  mobileOpen.value = false
  adminOpen.value = false
}

// Leaving a page closes any open menu.
watch(() => route.path, closeAll)

function onDocumentClick(event: MouseEvent) {
  if (adminOpen.value && adminRoot.value && !adminRoot.value.contains(event.target as Node)) {
    adminOpen.value = false
  }
}

function onKeydown(event: KeyboardEvent) {
  if (event.key !== 'Escape') return
  if (adminOpen.value) {
    adminOpen.value = false
    void nextTick(() => adminButton.value?.focus())
  } else if (mobileOpen.value) {
    mobileOpen.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', onDocumentClick)
  document.addEventListener('keydown', onKeydown)
})
onBeforeUnmount(() => {
  document.removeEventListener('click', onDocumentClick)
  document.removeEventListener('keydown', onKeydown)
})
</script>

<template>
  <nav class="main-nav" :aria-label="t('nav_main_label')">
    <div class="main-nav__inner">
      <button
        type="button"
        class="main-nav__toggle"
        :aria-expanded="mobileOpen"
        aria-controls="main-nav-list"
        @click="mobileOpen = !mobileOpen"
      >
        <span aria-hidden="true">☰</span>
        {{ t('nav_menu') }}
      </button>

      <ul id="main-nav-list" class="main-nav__list" :class="{ 'main-nav__list--open': mobileOpen }">
        <li v-for="item in mainItems" :key="item.to">
          <router-link
            :to="item.to"
            class="main-nav__link"
            :class="{ 'main-nav__link--active': isActive(item.to) }"
            :aria-current="isActive(item.to) ? 'page' : undefined"
          >
            {{ item.label }}
          </router-link>
        </li>

        <li v-if="adminItems.length" ref="adminRoot" class="main-nav__admin">
          <button
            ref="adminButton"
            type="button"
            class="main-nav__link main-nav__admin-button"
            :class="{ 'main-nav__link--active': adminActive }"
            :aria-expanded="adminOpen"
            aria-controls="main-nav-admin"
            @click="adminOpen = !adminOpen"
          >
            {{ t('nav_admin') }}
            <span aria-hidden="true" class="main-nav__caret">▾</span>
          </button>
          <ul v-show="adminOpen" id="main-nav-admin" class="main-nav__dropdown">
            <li v-for="item in adminItems" :key="item.to">
              <router-link
                :to="item.to"
                class="main-nav__dropdown-link"
                :aria-current="isActive(item.to) ? 'page' : undefined"
              >
                {{ item.label }}
              </router-link>
            </li>
          </ul>
        </li>
      </ul>
    </div>
  </nav>
</template>

<style scoped>
.main-nav {
  /* Swiss red: underline of the current page; text + underline while hovering,
     clicking and for the keyboard focus ring. */
  --nav-red: #d8232a;
  width: 100%;
  background-color: var(--color-bg);
  border-top: 1px solid var(--color-separator);
}
.main-nav__inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}
.main-nav__list {
  list-style: none;
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
}
.main-nav__link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 12px 14px;
  font-size: 0.95rem;
  font-weight: 400;
  color: var(--color-text);
  text-decoration: none;
  background: none;
  border: none;
  border-bottom: 3px solid transparent;
  cursor: pointer;
  font-family: inherit;
}
/* Current page: only the underline is red, the text keeps its normal colour. */
.main-nav__link--active {
  border-bottom-color: var(--nav-red);
}
/* Hovering or pressing: text and underline are red. Comes last so it also wins
   over the current-page style. */
.main-nav__link:hover,
.main-nav__link:active {
  color: var(--nav-red);
  border-bottom-color: var(--nav-red);
}
.main-nav__link:focus-visible,
.main-nav__dropdown-link:focus-visible,
.main-nav__toggle:focus-visible {
  outline: 2px solid var(--nav-red);
  outline-offset: -2px;
}

.main-nav__admin {
  position: relative;
  margin-left: auto;
}
.main-nav__dropdown {
  position: absolute;
  right: 0;
  top: 100%;
  z-index: 20;
  min-width: 14rem;
  list-style: none;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  box-shadow: var(--shadow-md);
}
.main-nav__dropdown-link {
  display: block;
  padding: 10px 14px;
  color: var(--color-text);
  text-decoration: none;
  font-size: 0.9rem;
}
.main-nav__dropdown-link:hover {
  background: #f2f4f6;
  color: var(--nav-red);
}
.main-nav__dropdown-link:active {
  color: var(--nav-red);
}
/* Current page in the dropdown: a red bar at the side, the text stays normal. */
.main-nav__dropdown-link {
  border-left: 3px solid transparent;
}
.main-nav__dropdown-link[aria-current='page'] {
  border-left-color: var(--nav-red);
}

/* Menu button: only on small screens. */
.main-nav__toggle {
  display: none;
  width: 100%;
  padding: 12px 0;
  text-align: left;
  font-size: 0.95rem;
  font-weight: 400;
  font-family: inherit;
  color: var(--color-text);
  background: none;
  border: none;
  cursor: pointer;
}

@media (max-width: 768px) {
  .main-nav__toggle {
    display: block;
  }
  .main-nav__list {
    display: none;
    flex-direction: column;
    gap: 0;
    padding-bottom: 8px;
  }
  .main-nav__list--open {
    display: flex;
  }
  .main-nav__link {
    width: 100%;
    border-bottom: none;
    border-left: 3px solid transparent;
  }
  .main-nav__link:hover,
  .main-nav__link--active {
    border-bottom: none;
  }
  .main-nav__link--active,
  .main-nav__link:hover,
  .main-nav__link:active {
    border-left-color: var(--nav-red);
  }
  .main-nav__admin {
    margin-left: 0;
  }
  .main-nav__dropdown {
    position: static;
    box-shadow: none;
    border: none;
    padding-left: 14px;
  }
}
</style>
