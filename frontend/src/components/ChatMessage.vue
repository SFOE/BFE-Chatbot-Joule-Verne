<script setup lang="ts">
import { computed } from 'vue'
import MarkdownIt from 'markdown-it'
import { useI18n } from 'vue-i18n'
import type { ChatMessage } from '@/types/chat'
import { useActiveChatStore } from '@/composables/useActiveChatStore'
import { useChat } from '@/composables/useChat'
import type { ConfirmationRequest } from '@/types/chat'
import ConfirmationCard from '@/components/ConfirmationCard.vue'
import TraceExpander from '@/components/TraceExpander.vue'
import MessageSources from '@/components/MessageSources.vue'
import FeedbackWidget from '@/components/FeedbackWidget.vue'

const props = defineProps<{
  message: ChatMessage
  index: number
}>()

const { t } = useI18n()
const store = useActiveChatStore()
const md = new MarkdownIt({ linkify: true, breaks: true })

const renderedContent = computed(() => {
  if (props.message.role === 'assistant') {
    return md.render(props.message.content)
  }
  return props.message.content
})

const isLastMessage = computed(() => props.index === store.messages.length - 1)

// "eu.anthropic.claude-haiku-5-5" -> "Haiku 5.5". Falls back to the tier name
// ("simple"/"complex") or the raw id if the id has an unexpected shape.
const modelLabel = computed(() => {
  const model = props.message.model
  if (!model) return ''
  const match = /claude-([a-z]+)-(\d+(?:-\d+)?)/i.exec(model.model_id)
  if (match) {
    const family = match[1].charAt(0).toUpperCase() + match[1].slice(1)
    return `${family} ${match[2].replace('-', '.')}`
  }
  return model.model_id || model.tier
})
const { sendMessage } = useChat()

// The Confirm button sends a normal chat message that ends with a marker the
// agent's tools require ([confirm:<token>]); typed text never counts as a
// confirmation. The marker is hidden again when the message is shown.
const CONFIRM_MARKER = /\s*\[confirm:[0-9a-f]+\]\s*$/
const shownUserContent = computed(() => props.message.content.replace(CONFIRM_MARKER, ''))

function confirmAction(request: ConfirmationRequest) {
  void sendMessage(`${t('confirm_user_message')}: ${request.planned_action} [confirm:${request.token}]`)
}

function cancelAction(request: ConfirmationRequest) {
  void sendMessage(`${t('cancel_user_message')}: ${request.planned_action}`)
}
</script>

<template>
  <div class="chat-message" :class="`chat-message--${message.role}`">
    <div class="chat-message__bubble">
      <div v-if="message.role === 'assistant'" class="chat-message__content" v-html="renderedContent" />
      <p v-else class="chat-message__content">{{ shownUserContent }}</p>
      <p v-if="message.role === 'assistant' && store.isStreaming && isLastMessage" class="streaming-status">
        {{ store.streamingStatus || t('thinking') }}
      </p>
    </div>

    <template v-if="message.role === 'assistant' && message.confirmations?.length && !store.isStreaming">
      <ConfirmationCard
        v-for="request in message.confirmations"
        :key="request.token"
        :request="request"
        :active="isLastMessage"
        @confirm="confirmAction(request)"
        @cancel="cancelAction(request)"
      />
    </template>
    <template v-if="message.role === 'assistant' && message.content && !store.isStreaming">
      <p v-if="modelLabel" class="chat-message__model" :title="message.model?.model_id">
        {{ t('answered_with', { model: modelLabel }) }}
      </p>
      <TraceExpander v-if="message.traceSteps?.length" :steps="message.traceSteps" />
      <MessageSources v-if="message.citations?.length" :citations="message.citations" />
      <FeedbackWidget :message-index="index" />
    </template>
  </div>
</template>
