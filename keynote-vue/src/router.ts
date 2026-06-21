import { createWebHistory, createRouter } from 'vue-router'

export default createRouter({
  history: createWebHistory(),
  routes: [{
    path: '/',
    name: 'Home',
    component: () => import('./views/Home.vue'),
  },{
    path: '/:catchAll(.*)',
    name: 'NotFound',
    component: () => import('./views/fallback/NotFound.vue'),
  }
]})