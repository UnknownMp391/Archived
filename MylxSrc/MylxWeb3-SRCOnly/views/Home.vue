<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import api from "../api.js";
import AccountBar from '../components/AccountBar.vue';

import { snackbar } from 'mdui/functions/snackbar.js';
import { alert } from 'mdui/functions/alert.js';
import 'mdui/components/divider.js';

const router = useRouter();

var recommends = ref([]);
var lastRecommed = null;

async function loadRecommend(count) {
	const result = await api.recommendGet(count);
	switch (result.status) {
		case 1: {
			result.recommends.forEach(post => {
				console.log(post.title)
				recommends.value.push(post);
			});
			break;
		}
		default:{
			alert({
				headline: "获取推荐信息失败",
				description: `状态码: ${result.status}`,
				closeOnEsc: true,
				closeOnOverlayClick: true
			});
		}
		
	}
}

onMounted(() => {
	loadRecommend(10);
});
</script>

<template>
	<main>
		<h1>墨宇留香</h1>
		<p style="font-size:12px;">
			开发模式: Enabled<br/>
			当前版本: 3.1.2 + 1.0.0 + 2.0.0(Async)<br/>
			数据库类型: PostgreSQL<br/>
			协程支持: 部分
		</p>
		<mdui-divider></mdui-divider>
		<AccountBar />
		<br/>
		<mdui-divider></mdui-divider>
		<div v-for="post in recommends" :key="post.postId">
			<p/>
				<div class="recommend-post">
					<router-link target="_blank" :to="`/post?postId=${post.postId}`">
						<h2 class="text-content">{{ post.title || "无标题" }}</h2>
					</router-link>
					<p/>
					<strong class="text-content">{{ post.author.nickName }}</strong><p/>
					<div v-for="image in post.images" :key="image">
						<img :src="image" class="responsive-image"/>	
					</div>
					<div v-html="post.content" class="text-content"></div>
				</div>
			<br/>
		</div>
	</main>
</template>
