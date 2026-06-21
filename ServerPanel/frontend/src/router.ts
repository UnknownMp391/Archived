import { createWebHistory, createRouter } from 'vue-router'


const router = createRouter({
	history: createWebHistory(),
	scrollBehavior(to, _from, savedPosition) {
		if (savedPosition) return savedPosition
		else if (to.hash) {
			return {
				el: to.hash,
				behavior: 'smooth',
			}
		} else return { top: 0 }
	},
	routes: [{
		path: '/',
		name: '首页',
		component: () => import('./views/home/Root.vue'),
		meta: {
			title: '首页',
			show: true,
			order: 1,
		}
	},
]})

import 'vue-router'

declare module 'vue-router' {
  interface RouteMeta {
    title?: string
  }
}

export default router;