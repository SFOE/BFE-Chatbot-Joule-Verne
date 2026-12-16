<script setup lang="ts">
import { ref, onMounted, provide } from 'vue'
import { useI18n } from 'vue-i18n'
import { useSupersetChatStore } from '@/stores/chatStore'
import { CHAT_STORE_KEY } from '@/composables/useActiveChatStore'
import ChatWindow from '@/components/ChatWindow.vue'
import ChatInput from '@/components/ChatInput.vue'
import ConversationList from '@/components/ConversationList.vue'

const { t } = useI18n()

// Link to the Superset instance itself (opens in a new tab).
const SUPERSET_URL = 'https://superset-dev.data-lake-house-dev.prometheon.bfe.admin.ch/'

// The Superset page has its OWN chat store: its messages, session and saved
// conversations never mix with the general chat. The shared chat components
// below work on this store through provide/inject.
const store = useSupersetChatStore()
provide(CHAT_STORE_KEY, store)

// Only a UI check: the backend enforces the e-mail allowlist on every
// Superset chat request, so hiding the page here is not what protects it.
const access = ref<'checking' | 'allowed' | 'denied'>('checking')

onMounted(async () => {
  try {
    const response = await fetch('/v1/superset/access')
    const allowed = response.ok && (await response.json()).allowed === true
    access.value = allowed ? 'allowed' : 'denied'
  } catch {
    access.value = 'denied'
  }
})
</script>

<template>
  <div v-if="access !== 'allowed'" class="superset-status">
    <p v-if="access === 'checking'">{{ t('superset_checking') }}</p>
    <p v-else role="alert">{{ t('superset_denied') }}</p>
  </div>
  <div v-else class="chat-view">
    <aside class="sidebar">
      <div class="sidebar-section">
        <h3>{{ t('superset_title') }}</h3>
        <p class="superset-note">{{ t('superset_intro') }}</p>
        <p class="superset-note">{{ t('superset_limits') }}</p>
        <p class="superset-note">
          <a :href="SUPERSET_URL" target="_blank" rel="noopener noreferrer">
            {{ t('superset_open') }}
          </a>
        </p>
      </div>
      <div class="sidebar-section">
        <ConversationList />
      </div>
    </aside>
    <section class="chat-main">
      <p class="disclaimer">{{ t('disclaimer') }}</p>
      <ChatWindow />
      <ChatInput />
    </section>
  </div>
</template>

<style scoped>
.superset-status {
  padding: 1.5rem;
}
.superset-note {
  font-size: 0.85rem;
  line-height: 1.4;
  margin: 0.5rem 0 0;
}
</style>
