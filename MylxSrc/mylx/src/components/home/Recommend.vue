<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick, defineAsyncComponent } from 'vue'
import { useRouter } from 'vue-router'
import { storeToRefs } from 'pinia'

import { throttle } from 'mdui/functions/throttle.js';
import 'mdui/components/card.js';
import 'mdui/components/dropdown.js';
import 'mdui/components/linear-progress.js';

import { useApiStore } from '@/stores/api.js'
import { mduiSnackbar, mduiAlert, escapeAndFormatText, getQueryVariable, formatUnixTimestamp } from '@/utils.js'

import { useHomePageScrollStore, useRecommendStore } from '@/stores/homePage.js'

import AccountBar from '@/components/AccountBar.vue'

const router = useRouter()
const homePageScrollStore = useHomePageScrollStore()
const recommendStore = useRecommendStore()
const api = useApiStore()

const recommends = recommendStore.recommends

const isLoaded = ref(false)
if (homePageScrollStore.getPosition('recommend')) {
	isLoaded.value = true
}

const onScroll = throttle(() => {
	const scrollTop = document.documentElement.scrollTop || document.body.scrollTop;
	const scrollHeight = document.documentElement.scrollHeight;
	const clientHeight = document.documentElement.clientHeight;

	if (Math.abs(scrollTop + clientHeight - scrollHeight) < 10) {
		recommendStore.fetchRecommend().then((result) => {
			if (result) {
				mduiAlert("错误",`${result[0]} ${result[1]}`)
			}
		})
	}
}, 500)

onMounted(async () =>{
	await api.init()
	nextTick(async () => {
		window.scrollTo(0, homePageScrollStore.getPosition('recommend'))
		const result = await recommendStore.fetchRecommend()
		if (result) {
			mduiAlert("错误",`${result[0]} ${result[1]}`)
		}
		isLoaded.value = true
	})
	window.addEventListener('scroll', onScroll)
})


onBeforeUnmount(() => {
	window.removeEventListener('scroll', onScroll)
    homePageScrollStore.savePosition('recommend', window.scrollY);
})

</script>

<template>
	<div v-if="isLoaded">
		<mdui-card v-for="item in recommends" :key="item.postId" @click="router.push(`/post?postId=${item.postId}`)" class="recommend-card">
			<div v-if="item.title" class="typescale-headline-medium" style="margin: 10px"><strong>{{ item.title }}</strong></div>
			<AccountBar :avatarUrl="item.avatar" :name="escapeAndFormatText(item.authorInfo.nickName)" />
			<div class="typescale-label-small" style="margin: 6px 10px 0px; color: rgb(var(--mdui-color-on-surface-variant));">{{ formatUnixTimestamp(item.createdAt) }}</div>
			<div v-if="item.images[0]">
				<img class="recommend-image" :src="`${api.config.ossEndpoint}/${item.images[0]}`" />
			</div>
			<div style="text-indent: 0em; margin: 10px;">
				<div style="white-space: pre-wrap;" v-html="escapeAndFormatText(item.content)"></div>
			</div>
		</mdui-card>
	</div><div v-else style="margin: 10px">
		加载中
		<mdui-linear-progress></mdui-linear-progress>
	</div>
</template>

<style scope>
.recommend-card {
	background-color: rgb(var(--mdui-color-surface-variant));
	max-width: 100%;
}

.recommend-image {
	max-width: 100%;
	height: auto;
	object-fit: cover;
    margin: 10px auto;
}
</style>
