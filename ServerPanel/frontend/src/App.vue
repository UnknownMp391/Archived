<script setup lang="ts">
import { onMounted, onBeforeMount, nextTick, ref, watch, computed, onServerPrefetch } from 'vue'
import { useRoute } from 'vue-router'

import { useApiStore } from '@/stores/api'
import { useThemeStore } from './stores/themeScheme'
import { useMobileScreen } from './stores/device'
import { useRouteStore } from './stores/route'

import type { NavigationDrawer } from 'mdui/components/navigation-drawer.js'
import 'mdui/components/top-app-bar.js'
import 'mdui/components/top-app-bar-title.js'
import 'mdui/components/navigation-drawer.js'
import 'mdui/components/list.js'
import 'mdui/components/list-item.js'
import 'mdui/components/circular-progress.js'
import 'mdui/components/button-icon.js'
import 'mdui/components/switch.js'
import 'mdui/components/navigation-rail.js'
import 'mdui/components/navigation-rail-item.js'
import 'mdui/components/navigation-bar.js'
import 'mdui/components/navigation-bar-item.js'
import 'mdui/components/fab.js'

import '@mdui/icons/arrow-back.js'
import '@mdui/icons/light-mode.js'
import '@mdui/icons/menu.js'
import '@mdui/icons/home.js'

const menuItems = [
	{ name: '首页', path: '/' },
]

const barItems = [
	{ name: '首页', icon: 'home', path: '/' },
]

const routeStore = useRouteStore()
const api = useApiStore()
const mobileScreen = useMobileScreen()
const route = useRoute()
let themeScheme = useThemeStore()

const drawerOpen = ref(false)
const drawer = ref<NavigationDrawer | null>(null)
const closeDrawer = ref(true)

const navRailFocus = computed(() => {
	if (route.path === '/' || route.path === '') return '首页'
})

onServerPrefetch(async () => {
	await api.init()
})

onBeforeMount(() => {
	// if(!mobileScreen.isMobile) drawerOpen.value = true
})

onMounted(async () => {
	await api.init()
	mobileScreen.reCal()
	themeScheme?.applyTheme()
	new MutationObserver(() => { if (document.documentElement.style.width.includes('calc')) document.documentElement.style.width = '' })
	.observe(document.documentElement, { attributes: true, attributeFilter: ['style'] });
	watch(() => mobileScreen.isMobile, (newV, oldV) => {
		// if( oldV && !newV ) nextTick(() => drawer.value.open = true)
		if( !oldV && newV ) nextTick(() => { if (drawer.value != null) drawer.value.open = false } )
	})
})
</script>

<template>
	<header>
		<mdui-top-app-bar style="background-color: rgb(var(--mdui-color-primary-container));" scroll-behavior="shrink elevate">
		<mdui-button-icon @click="(drawer != null) ? drawer.open = !drawer?.open : null"><mdui-icon-menu></mdui-icon-menu></mdui-button-icon>
		<mdui-top-app-bar-title style="color: rgb(var(--mdui-color-on-surface-variant))">{{ routeStore.title }}</mdui-top-app-bar-title>
		<mdui-circular-progress v-if="routeStore.showProgress" :value="routeStore.progress || 0" :max="routeStore.progressMax || 100"></mdui-circular-progress>
		<div style="flex-grow: 1"></div>
		<mdui-button-icon @click="themeScheme?.switchMode(null)" style="margin-right: 4px;">
			<mdui-icon-light-mode style="color: rgb(var(--mdui-color-on-surface-variant))"></mdui-icon-light-mode>
		</mdui-button-icon>
		</mdui-top-app-bar>
	</header>
	<nav>
		<mdui-navigation-drawer ref='drawer' :open="drawerOpen" close-on-overlay-click close-on-esc style="margin-top: 64px;" modal>
			<mdui-list style="height: 100%; background-color: rgb(var(--mdui-color-surface-variant));">
				<KeepAlive></KeepAlive><hr/>
				<KeepAlive><mdui-list-item
					v-for="item in menuItems"
					:key="item.path"
					@click="if (item.path != $route.path) {routeStore.drawerPress(item.path); if (closeDrawer && drawer != null) drawer.open = false}"
					:class="{ 'active-item' : item.path == $route.path }"
				>{{ item.name }}</mdui-list-item></KeepAlive>
				<div class="bottom no-select"><mdui-switch @change="closeDrawer = $event.target.checked" :checked="closeDrawer"></mdui-switch><div style="margin-left: 8px">切换页面时关闭菜单</div></div>
			</mdui-list>
		</mdui-navigation-drawer>
		<KeepAlive><mdui-navigation-rail :value="navRailFocus" style="margin-top: 64px; background-color: rgb(var(--mdui-color-surface-variant));" v-if="!mobileScreen.isMobile">
			<mdui-navigation-rail-item v-for="item in barItems" :value="item.name" :key="item.name" @click="$router.push(item.path)">
				{{ item.name }}
				<component :is="`mdui-icon-${item.icon}`" slot="icon"></component>
			</mdui-navigation-rail-item>
		</mdui-navigation-rail></KeepAlive>
		<KeepAlive><mdui-navigation-bar :value="navRailFocus" v-if="mobileScreen.isMobile && navRailFocus" style="background-color: rgb(var(--mdui-color-primary-container));">
			<mdui-navigation-bar-item v-for="item in barItems" :value="item.name" :key="item.name" @click="$router.push(item.path)">
				{{ item.name }}
				<component :is="`mdui-icon-${item.icon}`" slot="icon"></component>
			</mdui-navigation-bar-item>
		</mdui-navigation-bar></KeepAlive>
    </nav>
	<main :class="{'content-desktop' : !mobileScreen.isMobile }" class="mdui-prose">
		<RouterView />
	</main><footer >
		<Hr />
		<div class="mdui-prose" style="margin: auto; display:flex; flex-direction: column; align-items: center; color: #777a">
			<p>
			    Server Panel<br/>
			</p>
		</div>
		<div style="height: 64px"/>
	</footer>
</template>

<style scoped>
.active-item {
	background-color: rgb(var(--mdui-color-surface-container-high));
}

.bottom {
	position: fixed;
	display: flex;
	align-items: center;
	background-color: rgb(var(--mdui-color-surface-variant));
	bottom: 16px;
	left: 16px;
}

.card {
	display: flex;
	flex-direction: row;
	align-items: center;
	padding: 8px;
}

.avatar {
	width: 80px;	
	object-fit: cover;
	border-radius: 50%;
	margin-right: 16px;
}

.menu-title {
	margin: 0;
	font-size: 18px;
}

.menu-desc {
	font-size: 14px;
	color: #999;
}

.mdui-fab {
	position: fixed;
	bottom: 16px;
	right: 16px;
	z-index: 1000;
	animation: slideInFromRight var(--mdui-motion-duration-medium2)
		var(--mdui-motion-easing-standard);
}
</style>
