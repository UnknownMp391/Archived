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

var username = '';
var password = '';
var logining = ref(false);

async function login() {
	console.log('用户名:', username);
	console.log('Password:', password);
	if (username == '' || password == '') {
		alert({
			headline: "登录失败",
			description: "用户名和密码不能为空",
			closeOnEsc: true,
			closeOnOverlayClick: true
		});
		return;
	} else {
		logining.value = true;
		try {
			const data = await api.accountLogin(username, password)
			const status = data.status;
			const token = data.token;
			switch (status){
				case 1:{
					utils.setCookie("mylx1webtoken", token, 365);
					const target = utils.getQueryVariable("redirect");
					snackbar({
						message: "登录成功",
						//action: "",
					});
					if (target) {
						router.replace(decodeURIComponent(target));
					}else{
						router.replace("/");
					}
					break;
				}
				case 4:{
					alert({
						headline: "登录失败",
						description: "密码错误",
						closeOnEsc: true,
						closeOnOverlayClick: true
					});
					break;
				}
				default:{
					alert({
						headline: "登录失败",
						description: `系统错误 ${result.status}`,
						closeOnEsc: true,
						closeOnOverlayClick: true
					});
				}
			}
		} catch (error) {
			alert({
				headline: "获取文章信息失败",
				description: `错误信息: ${error.message}`,
				closeOnEsc: true,
				closeOnOverlayClick: true
			});
		}
	}
	logining.value = false;	
}
</script>

<template>
	<main>
        <h1>墨宇留香</h1>
        <h2>登录账号</h2>
        <mdui-text-field id="username" label="用户名" type="text" v-model="username" clearable></mdui-text-field><br/><br/>
        <mdui-text-field id="password" label="密码" type="password" v-model="password" toggle-password clearable></mdui-text-field><br/><br/>
        <div v-if="logining">
        	<mdui-button loading disabled full-width>登录</mdui-button>
        </div>
        <div v-else>
        	<mdui-button @click="login()" full-width>登录</mdui-button>
        </div>
        <br/>
 		<router-link to="/register"><mdui-button full-width>现在注册👍</mdui-button></router-link>
	</main>
</template>

