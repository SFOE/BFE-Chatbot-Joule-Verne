import { reactive } from 'vue'
import { backendHttp } from '@/services/http'

/**
 * Which restricted pages the signed-in user may see in the navigation.
 *
 * Only a convenience: the backend enforces every allowlist (e-mail lists) on each
 * request, so hiding a link here is not what protects a page. The checks run once
 * per page load and are shared by every component that shows navigation.
 */
const access = reactive({
  superset: false,
  promptAdmin: false,
  statsAdmin: false,
})

let started = false

async function check(path: string): Promise<boolean> {
  try {
    const { data } = await backendHttp.get<{ allowed: boolean }>(path)
    return data.allowed === true
  } catch {
    return false
  }
}

function load() {
  if (started) return
  started = true
  void Promise.all([
    check('v1/superset/access'),
    check('v1/admin/prompts/access'),
    check('v1/admin/stats/access'),
  ]).then(([superset, promptAdmin, statsAdmin]) => {
    access.superset = superset
    access.promptAdmin = promptAdmin
    access.statsAdmin = statsAdmin
  })
}

export function useAccess() {
  load()
  return access
}
