<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import type { ConfirmationRequest } from '@/types/chat'

const props = defineProps<{
  request: ConfirmationRequest
  /** True while the buttons can still be used (latest message, nothing streaming). */
  active: boolean
}>()

const emit = defineEmits<{
  confirm: []
  cancel: []
}>()

const { t } = useI18n()

// The exact arguments of the action, shown under "Details" so the user can check
// what will happen (e.g. the SQL of a dataset) before confirming.
const details = computed(() => JSON.stringify(props.request.arguments, null, 2))
</script>

<template>
  <div class="confirmation-card" role="group" :aria-label="t('confirm_title')">
    <p class="confirmation-card__title">{{ t('confirm_title') }}</p>
    <p class="confirmation-card__action">{{ request.planned_action }}</p>
    <details class="confirmation-card__details">
      <summary>{{ t('confirm_details') }}</summary>
      <pre>{{ details }}</pre>
    </details>
    <div v-if="active" class="confirmation-card__buttons">
      <button type="button" class="confirmation-card__confirm" @click="emit('confirm')">
        {{ t('confirm_button') }}
      </button>
      <button type="button" class="confirmation-card__cancel" @click="emit('cancel')">
        {{ t('cancel_button') }}
      </button>
    </div>
    <p v-else class="confirmation-card__done">{{ t('confirm_answered') }}</p>
  </div>
</template>

<style scoped>
.confirmation-card {
  margin-top: 0.5rem;
  padding: 0.75rem 1rem;
  border: 1px solid var(--color-primary, #1a73e8);
  border-left-width: 4px;
  border-radius: 4px;
  background: #f6f9fe;
  font-size: 0.9rem;
}
.confirmation-card__title {
  margin: 0 0 0.25rem;
  font-weight: 600;
}
.confirmation-card__action {
  margin: 0 0 0.5rem;
}
.confirmation-card__details summary {
  cursor: pointer;
  font-size: 0.8rem;
}
.confirmation-card__details pre {
  margin: 0.5rem 0 0;
  padding: 0.5rem;
  max-height: 14rem;
  overflow: auto;
  background: #fff;
  border: 1px solid #d0d7de;
  font-size: 0.75rem;
  white-space: pre-wrap;
  word-break: break-word;
}
.confirmation-card__buttons {
  display: flex;
  gap: 0.5rem;
  margin-top: 0.75rem;
}
.confirmation-card__buttons button {
  padding: 0.4rem 1rem;
  border-radius: 4px;
  border: 1px solid var(--color-primary, #1a73e8);
  cursor: pointer;
  font-size: 0.9rem;
}
.confirmation-card__confirm {
  background: var(--color-primary, #1a73e8);
  color: #fff;
}
.confirmation-card__cancel {
  background: #fff;
  color: var(--color-primary, #1a73e8);
}
.confirmation-card__buttons button:focus-visible {
  outline: 2px solid #000;
  outline-offset: 2px;
}
.confirmation-card__done {
  margin: 0.5rem 0 0;
  font-size: 0.8rem;
  opacity: 0.7;
}
</style>
