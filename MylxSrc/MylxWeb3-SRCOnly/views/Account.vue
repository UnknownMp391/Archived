<script setup>
import { ref, onMounted, watch } from 'vue';
import { useRouter } from 'vue-router';
import utils from "../utils.js";
import api from "../api.js";

import 'mdui/components/button.js';
import 'mdui/components/text-field.js';
import 'mdui/components/linear-progress.js';
import { snackbar } from 'mdui/functions/snackbar.js';
import { alert } from 'mdui/functions/alert.js';

const router = useRouter();

var isLoaded = ref(false);
var isApplying = ref(false);
var userInfo = ref({});
var nickName = ref('');
var bio = ref('');

watch(userInfo, (newUserInfo) => {
	nickName.value = newUserInfo.nickName;
	bio.value = newUserInfo.bio;
});

async function fetchAccountInfo() {
	try {
		const info = await api.accountInfo();
		if ( info.status == 1 ) {
			userInfo.value = info;
		}
		isLoaded.value = true;
	} catch (error) {
		alert({
			headline: "获取账号信息失败",
			description: `${error}`,
			closeOnEsc: true,
			closeOnOverlayClick: true
		});
	}
}

async function applyAccountInfo() {
	isApplying.value = true;
	var applyUserInfo = { bio : null, nickName: null};
	if (nickName.value != userInfo.value.nickName) {
		applyUserInfo.nickName = nickName.value;
	}
	if (bio.value != userInfo.value.bio) {
		applyUserInfo.bio = bio.value;
	}
	const result = await api.setAccountInfo(applyUserInfo);
	if (result.status == 1) {
		snackbar({
			message: "修改成功",
			//action: "",
		});
	} else {
		alert({
			headline: "修改失败",
			description: `错误码 ${result.status}`,
			closeOnEsc: true,
			closeOnOverlayClick: true
		});
	}
	isApplying.value = false;
	userInfo.value = result;
}

onMounted(() => {
	if (!utils.loginStatus()) {
		router.replace(utils.getLoginRedirectUrl());
	}
	fetchAccountInfo();
});

</script>

<template>
	<main>
		<h1>{{ userInfo.nickName }}</h1>
		<div v-if="isLoaded">
			<div v-if="isApplying">
				<mdui-text-field v-model="nickName" id="nickname" label="昵称" type="text" disabled></mdui-text-field><br/><br/>
				<mdui-text-field v-model="bio" id="bio" label="介绍" type="text" rows="4" autosize min-rows="3" max-rows="6" disabled></mdui-text-field><br/><br/>
				<mdui-button @click="applyAccountInfo()" full-width loading disabled>应用</mdui-button>
			</div>
			<div v-else>
				<mdui-text-field v-model="nickName" id="nickname" label="昵称" type="text"></mdui-text-field><br/><br/>
				<mdui-text-field v-model="bio" id="bio" label="介绍" type="text" rows="4" autosize min-rows="3" max-rows="6"></mdui-text-field><br/><br/>
				<mdui-button @click="applyAccountInfo()" full-width>应用</mdui-button>
			</div>
		</div>
		<div v-else>
			加载中<br/>
			<mdui-linear-progress></mdui-linear-progress>
		</div>
		<br/>
		<router-link to="/post/new"><mdui-button full-width>发布文章</mdui-button></router-link>
	</main>
</template>
