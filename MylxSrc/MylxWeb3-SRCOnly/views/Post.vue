<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import utils from "../utils.js"
import api from "../api.js"

import 'mdui/components/button.js'
import 'mdui/components/text-field.js'
import 'mdui/components/linear-progress.js'
import { snackbar } from 'mdui/functions/snackbar.js'
import { alert } from 'mdui/functions/alert.js'

const router = useRouter()
const postId = ref('')
const isLoaded = ref(false)
const postDetail = ref({})
const comments = ref([])
const comment = ref("")

async function fetchPostDetail() {
	try {
		const result = await api.postDetail(postId.value)
		switch (result.status){
			case 1:{
				postDetail.value = result
				document.title = `${postDetail.author?.nickName} ${postDetail.title}`
				break
			}
			case 5:{
				alert({
					headline: "获取文章信息失败",
					description: `文章不存在, 是不是链接没复制完全?`,
					closeOnEsc: true,
					closeOnOverlayClick: true
				})
				break
			}
			default:{
				alert({
					headline: "获取文章信息失败",
					description: `状态码: ${result.status}`,
					closeOnEsc: true,
					closeOnOverlayClick: true
				})
			}
    	}
	} catch (error) {
		alert({
			headline: "获取文章信息失败",
			description: `错误信息: ${error.message}`,
			closeOnEsc: true,
			closeOnOverlayClick: true
		})
	}
	isLoaded.value = true
}

async function fetchComments() {
	const result = await api.commentData(postId.value, 10)
	switch (result.status) {
		case 1:{
			result.comments.forEach((comment) => {
				comments.value.push(comment)
			})
			break;
		}
		default: {
			alert({
				headline: "获取信息失败",
				description: `状态码: ${result.status}`,
				closeOnEsc: true,
				closeOnOverlayClick: true
			});
		}
	}
}

async function commentNew() {
	const result = await api.commentNew(postId.value, comment.value)
	switch (result.status) {
		case 1:{
			snackbar({
				message: "评论成功",
			});
			comments.value.splice(0, 0, {
				commentId: result.commentId,
				comment: comment.value,
				user: await api.accountInfo()
			})
			break;
		}
		default: {
			alert({
				headline: "评论失败",
				description: `状态码: ${result.status}`,
				closeOnEsc: true,
				closeOnOverlayClick: true
			});
		}
	}
}

onMounted(() => {
	postId.value = utils.getQueryVariable("postId") // 使用 postId.value
	if (postId.value) {
		fetchPostDetail()
		fetchComments()
	} else {
		alert({
			headline: "无法获取信息",
			description: `postId 未指定, 是不是链接没复制完全?`,
			closeOnEsc: true,
			closeOnOverlayClick: true
		})
	}
})

</script>

<template>
	<main>
		<div v-if="isLoaded">
			<h1 class="text-content">{{ postDetail.title || "无标题" }}</h1><br/>

			<h2 class="text-content">{{ postDetail.author?.nickName || '未知作者' }}</h2><br/>
			<div v-for="image in postDetail.images" :key="image">
				<img :src="image" class="responsive-image"/>	
			</div>
			<div class="text-content" v-html="postDetail.content"></div>
			<br/>
			<div v-if="utils.loginStatus()">
				<mdui-text-field v-model="comment" id="comment" label="来条评论吧" type="text" rows="4" autosize min-rows="3" max-rows="16"></mdui-text-field><br/><br/>
				<mdui-button @click="commentNew()">发布!</mdui-button>
			</div>
			<div v-else>
				<mdui-button @click="router.push(utils.getLoginRedirectUrl())">登录后发布评论</mdui-button>
			</div>
			<br/><br/>
			<h2>所有评论 ({{ postDetail.count.commentCount }})</h2>
			<div v-for="comment in comments" :key="comment.commentId">
				<h3>{{ comment.user.nickName }}</h3>
				<p class="text-content">{{ comment.comment }}</p>
			</div>
		</div>
		<div v-else>
			加载中<br/>
			<mdui-linear-progress></mdui-linear-progress>
		</div>
	</main>
</template>

