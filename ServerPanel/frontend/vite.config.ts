import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import VitePluginVueDevTools from 'vite-plugin-vue-devtools'

// https://vite.dev/config/
export default defineConfig({
  server: {
    port: 5173,  // Vite Dev Server 端口
    hmr: {
      port: 51740, // HMR 单独端口
      host: 'localhost',
    }
  },
  plugins: [vue(
    {
			template: {
				compilerOptions: {
					isCustomElement: (tag) => tag.startsWith('mdui') || tag.startsWith('swiper')
				}
			},
			//include: [/\.vue$/, /\.md$/],
		}
  ), VitePluginVueDevTools()],
  resolve: {
		alias: {
			'@': fileURLToPath(new URL('./src', import.meta.url))
		}
	},
})
