<script setup>
import { ref, onMounted, onServerPrefetch } from 'vue'
import { RouterView } from 'vue-router'
import ClientOnly from '@/components/ClientOnly.vue'

import { useThemeStore } from './stores/themeScheme.js'


import 'mdui/components/top-app-bar.js'
import 'mdui/components/top-app-bar-title.js'
import 'mdui/components/button-icon.js'

import '@mdui/icons/arrow-back.js';

import '@mdui/icons/light-mode.js'

const themeScheme = useThemeStore()
import { useApiStore } from './stores/api.js'
const api = useApiStore()

onServerPrefetch(async () => {
	await api.init()
})

onMounted(async () => {
	themeScheme.applyTheme()
	await api.init()
})
</script>

<template>
	<header></header>
	<main>
		<ClientOnly>
			<template #ssr>
				墨宇留香 正在加载 ......<br/>
			</template>
			<mdui-top-app-bar class="top-bar" style="background-color: rgb(var(--mdui-color-primary-container));" scroll-behavior="shrink elevate">
				<mdui-button-icon @click="$router.back()">
					<mdui-icon-arrow-back></mdui-icon-arrow-back>
				</mdui-button-icon>
				<!--<img class="responsive-image" src="/favicon.png" @click="$router.push('/')"/>-->
				<mdui-top-app-bar-title style="color: rgb(var(--mdui-color-on-surface-variant))"><strong>墨宇留香</strong></mdui-top-app-bar-title>
				<div style="flex-grow: 1"></div>
				<mdui-button-icon @click="switchTheme()">
					<mdui-icon-light-mode class="child" style="color: rgb(var(--mdui-color-on-surface-variant))"></mdui-icon-light-mode>
				</mdui-button-icon>
			</mdui-top-app-bar>
		</ClientOnly>
		<RouterView />
	</main>
	<footer></footer>
</template>

