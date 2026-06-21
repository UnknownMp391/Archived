import { snackbar } from 'mdui/functions/snackbar.js'
import { alert } from 'mdui/functions/alert.js'
import { confirm } from 'mdui/functions/confirm.js'
import type { Dialog } from 'mdui'

export const mduiSnackbar = (message: string) => snackbar({ message })

export const mduiAlert = (
  title: string | undefined, desc: string,
  onConfirm: (dialog: Dialog) => boolean | void | Promise<void> = () => {},
  confirmText = "了解"
) =>
  alert({
    headline: title,
    description: desc,
    confirmText,
    onConfirm,
    closeOnOverlayClick: true,
    closeOnEsc: true,
  })

export const mduiConfirm = (
  headline: string, description: string,
  onConfirm: (dialog: Dialog) => boolean | void | Promise<void> = () => {},
  onCancel: (dialog: Dialog) => boolean | void | Promise<void> = () => {},
  confirmText = "确认",
  cancelText = "取消"
) =>
  confirm({
    headline, description,
    onConfirm, onCancel,
    confirmText, cancelText,
    closeOnOverlayClick: true,
    closeOnEsc: true,
  });

/*export function getQueryVariable(variable: string) {
  var query = window.location.search.substring(1)
  var vars = query.split("&")
  for (var i=0;i<vars.length;i++) {
    var pair = vars[i].split("=")
    if(pair[0] == variable){return pair[1]}
  }
  return null
}*/

export const escapeHtml = (text: string) => text
  .replace(/&/g, "&amp;") // 转义 &
  .replace(/</g, "&lt;") // 转义 <
  .replace(/>/g, "&gt;") // 转义 >
  .replace(/"/g, "&quot;") // 转义 "
  .replace(/'/g, "&#39;"); // 转义 '

export const escapeAndFormatText = (text: string) =>
  escapeHtml(text)
    .replace(/ /g, "&nbsp;")
    .replace(/\t/g, "&emsp;&emsp;")
    .replace(/\n/g, "<br/>")

export function normalizeLineBreaks(text: string) {
  return text
    .replace(/\r\n/g, '\n')
    .replace(/\n{2,}/g, '\n');
}

/*export function getCookie(name: string) {
  const cookieArr = document.cookie.split(";")
  for (let i = 0; i < cookieArr.length; i++) {
    const cookiePair = cookieArr[i].trim()
    if (cookiePair.startsWith(name + "=")) return cookiePair.substring(name.length + 1)
  }
  return null
}*/

export function setCookie(name: string, value: string, days = 3650) {
  var expires = ""
  if (days) {
    var date = new Date()
    date.setTime(date.getTime() + (days * 24 * 60 * 60 * 1000))
    expires = "; expires=" + date.toUTCString()
  }
  document.cookie = name + "=" + value + expires + "; path=/"
}

export function objectToQueryString(obj: Record<string, any>, parentKey = ''): string {
  const parts = []
  for (let key in obj) {
    if (!Object.prototype.hasOwnProperty.call(obj, key)) continue
    let value = obj[key]
    let newKey = parentKey ? `${parentKey}[${key}]` : key
    if (typeof value === 'object' && value !== null) parts.push(objectToQueryString(value, newKey))
    else parts.push(encodeURIComponent(newKey) + '=' + encodeURIComponent(value))
  }
  return parts.join('&')
}

export function formatUnixTimestamp(
  unixTimestamp: number,
  timeZone: string = Intl.DateTimeFormat().resolvedOptions().timeZone
): string {
  const date = new Date(unixTimestamp * 1000)

  const formatter = new Intl.DateTimeFormat('en-US', {
    timeZone,
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false,
  })

  const parts = formatter.formatToParts(date)

  const formatMap: Record<string, string> = parts.reduce((acc, { type, value }) => {
    acc[type] = value
    return acc
  }, {} as Record<string, string>)

  return `${formatMap.year}-${formatMap.month}-${formatMap.day} ${formatMap.hour}:${formatMap.minute}:${formatMap.second}`
}


export function isMobileDeviceByUA() {
  const ua = navigator.userAgent
  return /android/i.test(ua) ||
    /iphone/i.test(ua) ||
    /ipod/i.test(ua) ||
    /ipad/i.test(ua) ||
    /blackberry/i.test(ua) ||
    /windows phone/i.test(ua)
}

export function cookiesToString(cookies: Record<string, string>): string {
  return Object.entries(cookies)
    .map(([key, value]) => `${key}=${encodeURIComponent(value)}`)
    .join('; ');
}