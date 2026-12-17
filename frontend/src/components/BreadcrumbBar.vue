<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
const route = useRoute()

// Sub-pages say what they are called in the route's meta.titleKey. The start
// page (chat) needs no breadcrumb.
const pageTitle = computed(() => {
  const key = route.meta?.titleKey as string | undefined
  return key ? t(key) : ''
})
</script>

<template>
  <nav v-if="pageTitle" class="breadcrumb" :aria-label="t('nav_breadcrumb')">
    <ol class="breadcrumb__list">
      <li>
        <router-link to="/">{{ t('nav_home') }}</router-link>
      </li>
      <li aria-current="page">{{ pageTitle }}</li>
    </ol>
  </nav>
</template>

<style scoped>
.breadcrumb {
  max-width: 1200px;
  width: 100%;
  margin: 0 auto;
  padding: 8px 20px 0;
  font-size: 0.85rem;
}
.breadcrumb__list {
  list-style: none;
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  color: var(--color-muted);
}
.breadcrumb__list li + li::before {
  content: '›';
  margin-right: 6px;
}
.breadcrumb__list a {
  color: var(--color-link);
}
.breadcrumb__list [aria-current='page'] {
  color: var(--color-text);
}
</style>
