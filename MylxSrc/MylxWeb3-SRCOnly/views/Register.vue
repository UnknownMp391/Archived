<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import utils from "../utils.js";
import api from "../api.js";

import 'mdui/components/button.js';
import 'mdui/components/text-field.js';
import 'mdui/components/linear-progress.js';
import { snackbar } from 'mdui/functions/snackbar.js';
import { alert } from 'mdui/functions/alert.js';

const router = useRouter();

var userName = '';
var password = '';
var passwordCheck = '';
var nickName = '';
var email = '';
var processing = ref(false);

async function register() {
	processing.value = true;
	if (!userName || !password || !passwordCheck || !nickName) {
		alert({
			headline: "注册失败",
			description: "信息填写不完全!",
			closeOnEsc: true,
			closeOnOverlayClick: true
		});
	} else {
		if (password != passwordCheck) {
			alert({
				headline: "注册失败",
				description: "密码不一致!",
				closeOnEsc: true,
				closeOnOverlayClick: true
			});
		} else {
			const result = await api.accountRegister(userName, password, nickName, email);
			switch (result.status) {
				case 1:{
					snackbar({
						message: "注册成功",
						//action: "",
					});
					const target = utils.getQueryVariable("redirect");
					if (target) {
						router.replace(`/login?redirect=${target}`);
					} else {
						router.replace(`/login`);
					}
					break;
				}
		    	case 6:{
					alert({
						headline: "注册失败",
						description: "用户名已被使用!",
						closeOnEsc: true,
						closeOnOverlayClick: true
					});
					break;
		    	}
		    	default:{
					alert({
						headline: "注册失败",
						description: `系统错误 ${result.status}`,
						closeOnEsc: true,
						closeOnOverlayClick: true
					});
		    	}
		    }
		}
	}
	processing.value = false;
}
</script>

<template>
	<main>
		<h1>墨宇留香</h1>
		<h2>注册账号</h2>
		<mdui-text-field id="userName" label="用户名" type="text" v-model="userName" clearable></mdui-text-field><br/><br/>
		<mdui-text-field id="password" label="密码" type="password" v-model="password" toggle-password clearable></mdui-text-field><br/><br/>
		<mdui-text-field id="passwordCheck" label="确认密码" type="password" v-model="passwordCheck" toggle-password clearable></mdui-text-field><br/><br/>
		<mdui-text-field id="nickName" label="昵称" type="text" v-model="nickName" clearable></mdui-text-field><br/><br/>
		<mdui-text-field id="email" label="邮箱 (选填)" type="text" v-model="email" clearable></mdui-text-field><br/><br/>
		<div v-if="processing">
			<mdui-button loading disabled full-width>注册</mdui-button>
		</div>
		<div v-else>
			<mdui-button @click="register()" full-width>注册</mdui-button>
		</div>
		<br/><br/>
	</main>
</template>
