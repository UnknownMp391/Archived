<script setup>
// Base
import { ref, onBeforeMount, onServerPrefetch, useSSRContext } from 'vue'
// SSR
import ClientOnly from '@/ssr/ClientOnly.vue'
import { getInitialState, useInitialState } from '@/ssr/useInitialState.js'
const ssrContext = import.meta.env.SSR ? useSSRContext() : null
// API
import { useApiStore } from '@/stores/api.js'
const api = useApiStore()
// UI
import { mduiAlert } from '@/utils.js'

const data = ref('')
const duration = ref(-1)

onServerPrefetch(async () => {
	if (!ssrContext) return
	let response = await api.test()
	ssrContext.initialState.data = response
	if (response.status === 200) {
		data.value = response.data.content
	}
})

onBeforeMount(() => {
	let response = useInitialState('data')
	if (response) {
		if (response.status === 200) {
			// mount Everthing
		} else {
			mduiAlert('加载失败', '网络错误')
		}
	}
})
</script>

<template>
	<ClientOnly>
		<template #ssr>
			{{ data }}<br />
		</template>
		{{ data }}<br/>
		Reuqest in {{ duration }}ms
	</ClientOnly>
</template>

