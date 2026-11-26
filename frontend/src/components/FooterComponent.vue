<template>
  <footer class="site-footer full-bleed">
    <div class="footer-inner app-container">
      <div class="footer-left">
        <ul class="footer-links">
          <li>{{ t('header_title') }}</li>
        </ul>
      </div>

      <div class="footer-center">
        <ul class="footer-links">
          <li>
            <a href="https://www.admin.ch/gov/de/start/rechtliches.html" target="_blank" rel="noopener">
              {{ t('footer_legal') }}
            </a>
          </li>
          <li>
            <a href="mailto:digitalisierung@bfe.admin.ch">{{ t('footer_contact') }}</a>
          </li>
          <li>
            <router-link to="/help">{{ t('help_link') }}</router-link>
          </li>
          <li>
            <router-link to="/release-notes">{{ t('release_notes_link') }}</router-link>
          </li>
          <li>
            <router-link to="/kb-upload">{{ t('kb_upload_link') }}</router-link>
          </li>
          <li v-if="promptAdmin">
            <router-link to="/prompt-admin">{{ t('prompt_admin_link') }}</router-link>
          </li>
          <li v-if="statsAdmin">
            <router-link to="/stats-admin">{{ t('stats_admin_link') }}</router-link>
          </li>
        </ul>
      </div>

      <div class="footer-right">
        <p>&copy; {{ new Date().getFullYear() }}</p>
      </div>
    </div>
  </footer>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { backendHttp } from '@/services/http'

const { t } = useI18n()

// The link is only a convenience: the backend enforces the e-mail allowlist on
// every prompt-admin request, so hiding it here is not what protects the page.
const promptAdmin = ref(false)
// Same idea for the usage statistics page (separate allowlist, STATS_ADMIN_EMAILS).
const statsAdmin = ref(false)

async function checkAccess(path: string): Promise<boolean> {
  try {
    const { data } = await backendHttp.get<{ allowed: boolean }>(path)
    return data.allowed === true
  } catch {
    return false
  }
}

onMounted(async () => {
  ;[promptAdmin.value, statsAdmin.value] = await Promise.all([
    checkAccess('v1/admin/prompts/access'),
    checkAccess('v1/admin/stats/access'),
  ])
})
</script>

<style scoped>
.site-footer {
  background-color: var(--color-primary);
  color: #fff;
  font-size: 0.8rem;
  line-height: 1.4;
  padding: 12px 0;
}

.footer-inner {
  margin: 0 auto;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
}

.footer-links {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  gap: 24px;
}

.site-footer a {
  color: rgba(255, 255, 255, 0.85);
  text-decoration: none;
  transition: color 0.2s ease;
}

.site-footer a:hover {
  color: #fff;
  text-decoration: underline;
}

.footer-right p {
  margin: 0;
  text-align: right;
  color: rgba(255, 255, 255, 0.7);
}

@media (max-width: 768px) {
  .footer-inner {
    flex-direction: column;
    text-align: center;
    gap: 16px;
  }

  .footer-links {
    flex-direction: column;
    gap: 8px;
  }

  .footer-right {
    text-align: center;
  }
}
</style>
