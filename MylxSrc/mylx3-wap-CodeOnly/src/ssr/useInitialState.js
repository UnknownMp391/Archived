import { ref } from 'vue'

/**
 * 从 SSR `window.__INITIAL_STATE__` 获取初始状态
 * @param {string} key - 状态键名
 * @param {Function} fetchFn - 用于获取数据的 API 方法（仅当没有 SSR 数据时调用）
 * @returns {import('vue').Ref} - 响应式数据
 */
export function useInitialState(key, fetchFn) {
  var state = ref(null)

  if (typeof window !== 'undefined' && window.__INITIAL_STATE__) {
    if (window.__INITIAL_STATE__[key] !== undefined) {
      state.value = window.__INITIAL_STATE__[key]
      delete window.__INITIAL_STATE__[key] // 删除已使用的 SSR 数据
    }
  }

  async function fetchData() {
    if (state.value === null && fetchFn) {
      state.value = await fetchFn()
    }
  }

  fetchData()

  return state.value
}

export function getInitialState(key) {
  if (typeof window !== 'undefined' && window.__INITIAL_STATE__) {
    if (window.__INITIAL_STATE__[key] !== undefined) {
      let value = window.__INITIAL_STATE__[key]
      delete window.__INITIAL_STATE__[key]
      return value
    }
  }
}
