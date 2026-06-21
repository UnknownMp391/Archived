import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import VuewechatTitle from 'vue-wechat-title' 

const app = createApp(App)

app.use(router)
app.use(VuewechatTitle)

app.mount('#app')
