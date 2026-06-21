import { ref, computed } from 'vue'
import { defineStore } from 'pinia'

import { useApiStore } from '@/stores/api.js'

export const useHomePageStore = defineStore('homePage', () => {
	page = ref('')
	return { page }
})

export const useHomePageScrollStore = defineStore('homeScroll', () => {
	scroll = ref({})
	function savePosition(key, position) {
		return scroll[key] = position
	}
	function getPosition(key) {
		return scroll[key] || 0
	}
	return { scroll, savePosition, getPosition }
})

export const useRecommendStore = defineStore('recommendData', () => {
	const api = useApiStore()
	const recommends = ref([])
	const lastRecommend = ref(0)
	const moreRecommend = ref(true)
	async function fetchRecommend() {
		const result = await api.getRecommend(null, lastRecommend.value);
		lastRecommend.value = result.last
		moreRecommend.value = result.more
		if (result.code == 1 && result.status == 1) {
			result.recommends.forEach((post) => {
				if ( post.authorInfo.avatar ) {
					post.avatar = `${api.config.ossEndpoint}/${post.authorInfo.avatar}`
				} else {
					post.avatar = `${api.config.ossEndpoint}/${api.config.defaultAvatarID}`
				}
				recommends.value.push(post);
			})
		} else {
			return [result.code, result.status]
		}
	}
	return { recommends, lastRecommend, moreRecommend, fetchRecommend }
})


