import { inject, type InjectionKey } from 'vue'
import { useChatStore, type ChatStore } from '@/stores/chatStore'

/**
 * Provided by a chat page (general chat or Superset page) so that the shared chat
 * components (window, input, message, feedback, conversation list) work on that
 * page's OWN store instead of a global one.
 */
export const CHAT_STORE_KEY: InjectionKey<ChatStore> = Symbol('chat-store')

/** The chat store of the page the component is shown on (general chat as default). */
export function useActiveChatStore(): ChatStore {
  return inject(CHAT_STORE_KEY, null) ?? useChatStore()
}
