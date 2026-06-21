import { createSSRApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import { createSSRRouter } from './router.js'

export function createApp() {
	const app = createSSRApp(App)
	const router = createSSRRouter()
	const pinia = createPinia()
	app.use(pinia)
	app.use(router)
	return { app, pinia, router }
}
