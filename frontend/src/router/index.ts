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
      component: () => import('@/views/HelpView.vue'),
    },
    {
      path: '/release-notes',
      component: () => import('@/views/ReleaseNotesView.vue'),
    },
    {
      path: '/kb-upload',
      component: () => import('@/views/KbUploadView.vue'),
    },
    {
      path: '/prompt-admin',
      component: () => import('@/views/PromptAdminView.vue'),
    },
    {
      path: '/stats-admin',
      component: () => import('@/views/StatsAdminView.vue'),
    },
  ],
})

export default router
