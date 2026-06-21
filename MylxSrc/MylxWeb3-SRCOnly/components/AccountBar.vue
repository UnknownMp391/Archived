<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();

import 'mdui/components/button.js';
import 'mdui/components/linear-progress.js';
import utils from "../utils.js";
import api from '../api.js';

var isLoggedin = ref(false);
var isLoaded = ref(false);
var userInfo = ref({});

async function fetchAccountInfo() {
	try {
		const info = await api.accountInfo();
		if ( info.status == 1 ) {
			userInfo.value = info; 
			isLoggedin.value = true; 
		}
		isLoaded.value = true;
	} catch (error) {
		alert({
			headline: "获取账号信息失败",
			description: `${error}`,
			closeOnEsc: true,
			closeOnOverlayClick: true
		});
		isLoggedin.value = false; 
	}
}

function logout() {
	utils.setCookie("mylx1webtoken", "null", 1);
	utils.refreshPage();
}

onMounted(() => {
	if (utils.loginStatus()){
		fetchAccountInfo();
	} else {
		isLoaded.value = true;
	}
});

</script>

<template>
	<div v-if="isLoaded">
		<div v-if="isLoggedin">
			<p >欢迎回来 {{ userInfo.nickName }}</p>
			<p >你的IP {{ userInfo.ip }}</p>
			<router-link to="/account"><mdui-button>账号中心</mdui-button></router-link><br/>
			
			<mdui-button @click="logout">登出</mdui-button>
		</div>
		<div v-else>
			<p>你现在还未登录哦!</p>
			<router-link to="/login"><mdui-button>登录 或 创建账号</mdui-button></router-link>
		</div>
	</div>
	<div v-else>
		加载中
		<mdui-linear-progress></mdui-linear-progress>
	</div>
</template>

<style scoped>

</style>

