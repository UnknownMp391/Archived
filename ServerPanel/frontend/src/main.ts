import { createApp } from 'vue'
import { createPinia } from 'pinia'

import './main.scss'

import App from './App.vue'
import router from './router.ts'

// @ts-ignore
import Hr from './ui/BetterHr.vue'
// @ts-ignore
import Form from './ui/Form.vue'

createApp(App)
    .use(router)
    .use(createPinia())
    .component('Hr', Hr)
    .component('BetterHr', Hr)
    .component('Form', Form)
    .component('BetterForm', Form)
    .mount('#app')
