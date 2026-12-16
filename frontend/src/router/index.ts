import { createRouter, createWebHistory } from 'vue-router'
import ChatView from '@/views/ChatView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      component: ChatView,
    },
    {
      path: '/help',
      meta: { titleKey: 'help_link' },
      component: () => import('@/views/HelpView.vue'),
    },
    {
      path: '/release-notes',
      meta: { titleKey: 'release_notes_link' },
      component: () => import('@/views/ReleaseNotesView.vue'),
    },
    {
      path: '/kb-upload',
      meta: { titleKey: 'kb_upload_link' },
      component: () => import('@/views/KbUploadView.vue'),
    },
    {
      path: '/superset',
      meta: { titleKey: 'superset_link' },
      component: () => import('@/views/SupersetView.vue'),
    },
    {
      path: '/prompt-admin',
      meta: { titleKey: 'prompt_admin_link' },
      component: () => import('@/views/PromptAdminView.vue'),
    },
    {
      path: '/stats-admin',
      meta: { titleKey: 'stats_admin_link' },
      component: () => import('@/views/StatsAdminView.vue'),
    },
  ],
})

export default router
