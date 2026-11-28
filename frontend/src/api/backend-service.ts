import { request } from './client'
import { moduleMeta } from '@/data/modules'
import type { ActionResult, EntryRow, OverviewResult, PageResult } from '@/data/types'

export { moduleMeta }

export async function listEntries(
  key: string,
  filters: Record<string, string> = {},
): Promise<PageResult> {
  const query = new URLSearchParams(filters).toString()
  const response = await request(`/api/${key}?${query}`)
  if (!response.ok) throw new Error('业务数据读取失败')
  return await response.json()
}

export async function createEntry(
  key: string,
  values: Record<string, string>,
): Promise<ActionResult> {
  const response = await request(`/api/${key}`, {
    method: 'POST',
    body: JSON.stringify({ values }),
  })
  return await response.json()
}

export async function runAction(
  key: string,
  id: number,
  action: string,
): Promise<ActionResult> {
  const response = await request(`/api/${key}/${id}/actions`, {
    method: 'POST',
    body: JSON.stringify({ action }),
  })
  return await response.json()
}

export async function downloadEntries(
  key: string,
  filters: Record<string, string> = {},
): Promise<void> {
  const query = new URLSearchParams(filters).toString()
  const response = await request(`/api/${key}/export?${query}`)
  if (!response.ok) throw new Error('业务数据导出失败')
  const url = URL.createObjectURL(await response.blob())
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = `${key}.csv`
  document.body.appendChild(anchor)
  anchor.click()
  document.body.removeChild(anchor)
  URL.revokeObjectURL(url)
}

export async function loadOverview(): Promise<OverviewResult> {
  const response = await request('/api/overview')
  if (!response.ok) throw new Error('运营概览读取失败')
  return await response.json()
}

// ── 课程代授流水线 ──

async function postCross(path: string, body?: Record<string, unknown>): Promise<ActionResult> {
  const response = await request(path, {
    method: 'POST',
    body: JSON.stringify(body ?? {}),
  })
  return await response.json()
}

export function issueSubstituteCredential(authorizationId: number): Promise<ActionResult> {
  return postCross(`/api/cross/substitute/credential/issue?authorization_id=${authorizationId}`)
}

export function submitSubstituteRequest(authorizationId: number): Promise<ActionResult> {
  return postCross(`/api/cross/substitute/request/submit?authorization_id=${authorizationId}`)
}

export function confirmSubstituteRequest(authorizationId: number): Promise<ActionResult> {
  return postCross(`/api/cross/substitute/request/confirm?authorization_id=${authorizationId}`)
}

export function reassignSubstitute(
  authorizationId: number,
  newSubstitute: string,
  reason: string,
): Promise<ActionResult> {
  return postCross('/api/cross/substitute/reassign', {
    authorization_id: authorizationId,
    new_substitute: newSubstitute,
    reason,
  })
}

export function signinSubstituteSession(authorizationId: number): Promise<ActionResult> {
  return postCross(`/api/cross/substitute/session/signin?authorization_id=${authorizationId}`)
}

export async function checkSigninPermission(
  craftCategory: string,
  sessionName: string,
  timeSlot: string,
): Promise<{
  ok: boolean
  has_permission: boolean
  message: string
  holder: { 代课人: string; 授权人: string; 凭证编号: string } | null
  candidates: Array<Record<string, unknown>>
}> {
  const params = new URLSearchParams({
    craft_category: craftCategory,
    session_name: sessionName,
    time_slot: timeSlot,
  })
  const response = await request(`/api/cross/substitute/signin-permission?${params.toString()}`)
  if (!response.ok) throw new Error('签到权限核对失败')
  return await response.json()
}
