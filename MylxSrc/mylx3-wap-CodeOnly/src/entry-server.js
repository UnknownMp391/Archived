import { renderToWebStream, renderToString } from 'vue/server-renderer'
import { createApp } from './main'

export async function render(_url, cookies, host) {
  const { app, pinia, router } = createApp()
  
  await router.push(_url)
  await router.isReady()

  const ctx = {
    cookies,
    host,
    initialState: {}
  }

  await new Promise((resolve) => setTimeout(resolve, 0))

  const piniaState = pinia.state.value

  const stream = renderToWebStream(app, ctx)

  const initialState = ctx.initialState

  return { stream, initialState, piniaState }
}

