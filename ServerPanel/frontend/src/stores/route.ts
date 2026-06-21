import { ref, computed, watch } from 'vue'
import { defineStore } from 'pinia'
import { useRouter, useRoute } from 'vue-router'

export const useRouteStore = defineStore('route', () => {
	const router = useRouter()
	const route = useRoute()
	const lastFromDrawer = ref(0)
	const customTitle = ref<string | null>(null)
	const title = computed<string | null>(() => {
		return customTitle.value 
			?? route.meta.title 
			?? (typeof route.name === 'string' ? route.name : null)
	})
	function drawerPress(target: string) {
		if (lastFromDrawer.value == 0) {
			lastFromDrawer.value = 1
			router.push(target)
		} else router.replace(target)
	}
	const progress = ref(0)
	const progressMax = ref(1)
	const showProgress = ref(false)
	watch(title, title => document.title = title ?? '')
	let progressTimer: number | null = null
	router.beforeEach((_to, _from) => {
		if (showProgress.value) return false
		if (lastFromDrawer.value == 2) lastFromDrawer.value = 0
		else if (lastFromDrawer.value == 1) lastFromDrawer.value = 2
		progress.value = 0
		progressMax.value = 1
		showProgress.value = true
		if (!progressTimer) {
			progressTimer = setInterval(() => {
				progress.value += progressMax.value / 10
				if (progressMax.value <= progress.value) progressMax.value = progressMax.value * 3
			}, 300)
		}
		return true
	})
	router.afterEach((_to, _from) => {
		if (progressTimer) {
			showProgress.value = false
			clearInterval(progressTimer)
			progressTimer = null
		}
		customTitle.value = null
		window.scrollTo({ top: 0, left: 0, behavior: 'auto' });
	})
	return { 
		lastFromDrawer,
		title,
		drawerPress,
		showProgress,
		progress,
		progressMax,
		customTitle
	}
})
