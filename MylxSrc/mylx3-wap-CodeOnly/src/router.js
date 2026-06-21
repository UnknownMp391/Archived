import { createMemoryHistory, createWebHistory, createRouter } from 'vue-router'

export function createSSRRouter() {
	const router = createRouter({
		history: import.meta.env.SSR ? createMemoryHistory() : createWebHistory(),
		routes: [
			{
				path: '/',
				name: 'Home',
				component: () => import('./views/Root.vue')
			},
			{
				path: '/:catchAll(.*)',
				component: () => import('./views/NotFound.vue'),
				meta: {
					title: "页面未找到"
				}
			}
		]
	})
	return router
}
