<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import utils from "../utils.js";
import api from "../api.js";

import 'mdui/components/button.js';
import 'mdui/components/text-field.js';
import 'mdui/components/linear-progress.js';
import '@mdui/icons/close.js';
import { snackbar } from 'mdui/functions/snackbar.js';
import { alert } from 'mdui/functions/alert.js';

const router = useRouter();

var title = ref('');
var content = ref('');
var posting = ref(false);
var linearProgress = ref(0);
const fileInput = ref(null);
const selectedFiles = ref([]);

async function post() {
	posting.value = true;
	console.log(selectedFiles.value);
	if (content.value == "" && !selectedFiles.value) {
		alert({
			headline: "发布失败",
			description: `没有内容!`,
			closeOnEsc: true,
			closeOnOverlayClick: true
		});
	} else {
		var imageList = [];
		if (selectedFiles.value) {
			let imageIndex = 0;
			const imageCount = selectedFiles.value.length;

			for (const image of selectedFiles.value) {
				const imageStatus = await api.uploadImage(image.file, (progressEvent) => {
					const imageProgress = progressEvent.loaded / progressEvent.total; // 单个图片的上传进度
					linearProgress.value = (imageIndex + imageProgress) / imageCount; // 计算总进度
				});
				switch (imageStatus.status) {
					case 1: {
						imageList.push(imageStatus.id);
						imageIndex += 1;
						break;
					}
					default: {
						alert({
							headline: "上传失败",
							description: `错误码 ${imageStatus.status}`,
							closeOnEsc: true,
							closeOnOverlayClick: true
						});
						posting.value = false;
						return;
					}
				}
			}
		}
		const result = await api.postNew(title.value, content.value, imageList);
		switch (result.status) {
			case 1:{
				snackbar({
					message: "发布成功",
				});
				router.replace(`/post?postId=${result.postId}`);
				break;
			}
			case 4:{
				utils.loginCheck();
				break;
			}
			default:{
				alert({
					headline: "发布失败",
					description: `错误码 ${result.status}`,
					closeOnEsc: true,
					closeOnOverlayClick: true
				});
			}
		}
	}
	posting.value = false;
}

function uploadImages() {
	fileInput.value.click();
}

function onImagesChange(event) {
	const files = Array.from(event.target.files);
	const newFiles = files.map(file => ({
		file,
		url: URL.createObjectURL(file) // 创建每个文件的预览 URL
	}));
	selectedFiles.value = [...selectedFiles.value, ...newFiles]; // 追加新文件到末尾
}

function removeImage(index) {
	selectedFiles.value.splice(index, 1); // 删除指定索引的图片
}

onMounted(() => {
	if (!utils.loginStatus()) {
		router.replace(utils.getLoginRedirectUrl());
	}
});
</script>

<template>
	<main>
		<h1>墨宇留香</h1>
		<h2>文章发布</h2>
		<mdui-text-field v-model="title" id="title" label="标题" type="text"></mdui-text-field><br/><br/>
		<mdui-text-field v-model="content" id="content" label="正文" type="text" rows="4" autosize min-rows="3" max-rows="16"></mdui-text-field><br/><br/>
		
		<!-- 隐藏的文件输入框 -->
		<input 
			type="file" 
			ref="fileInput" 
			style="display: none" 
			@change="onImagesChange"
			multiple
		/>
		
		<!-- 上传按钮 -->
		<mdui-button @click="uploadImages()">上传图片</mdui-button>

		<!-- 预览图片区域 -->
		<div v-if="selectedFiles.length" style="margin-top: 20px;">
			<h3>图片预览</h3>
			<div v-for="(file, index) in selectedFiles" :key="index" style="position: relative; margin-bottom: 10px;">
				<!-- 图片预览 -->
				<img :src="file.url" alt="Image Preview" style="border-radius: 8px;" class="responsive-image" />

				<!-- 删除按钮 -->
				<mdui-icon-close style="position: absolute; top: 5px; right: 5px; border: none; border-radius: 50%; width: 24px; height: 24px; cursor: pointer;" @click="removeImage(index)"></mdui-icon-close>
			</div>
		</div>
		<br/>
		<mdui-linear-progress v-model="linearProgress" value="0"></mdui-linear-progress><br/><br/>
		<!-- 发布按钮 -->
		<div v-if="posting">
			<mdui-button loading disabled full-width>发布</mdui-button>
		</div>
		<div v-else>
			<mdui-button @click="post()" full-width>发布</mdui-button>
		</div>
		<br/><br/>
	</main>
</template>

