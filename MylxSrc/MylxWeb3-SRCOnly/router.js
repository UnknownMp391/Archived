import config from "./config.js"
import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
	history: createWebHistory(import.meta.env.BASE_URL),
	routes: [
		{
			path: '/post/new',
			name: 'PostNew',
			component: () => import('./views/PostNew.vue'),
			meta: {
				title: "新的帖子"
			}
		},
		{
			path: '/',
			name: 'Home',
			component: () => import('./views/Home.vue'),
			meta: {
				title: `${config.title}`
			}
		},
		{
			path: '/login',
			name: 'Login',
			component: () => import('./views/Login.vue'),
			meta: {
				title: `登录到 ${config.title}`
			}
		},
		{
			path: '/account',
			name: 'Account',
			component: () => import('./views/Account.vue'),
			meta: {
				title: "我的账号"
			}
		},
		{
			path: '/post',
			name: 'Post',
			component: () => import('./views/Post.vue'),
			meta: {
				title: "帖子详情"
			}
		},
		{
			path: '/register',
			name: 'Register',
			component: () => import('./views/Register.vue'),
			meta: {
				title: "注册账号"
			}
		},
		{
			path: '/:catchAll(.*)',
			component: () => import('./views/NotFound.vue'),
			meta: {
				title: "页面未找到"
			}
		}
	]
});


export default router
