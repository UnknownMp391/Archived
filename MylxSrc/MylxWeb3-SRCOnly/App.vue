<script setup>
import { ref, onMounted } from 'vue';
import { RouterLink, RouterView, useRouter } from 'vue-router';

import "mdui/mdui.css";
import { setColorScheme } from 'mdui/functions/setColorScheme.js';
import { setTheme } from 'mdui/functions/setTheme.js';

const router = useRouter()

onMounted(() =>{
	setTheme('auto');
	setColorScheme('#475d92');
});
</script>

<template>
	<div id="main-container">
		<router-link to="/"><img style="opacity:value;" src="/favicon.png" width=64px height=64px/></router-link>
		<RouterView v-wechat-title="$route.meta.title"/>
		<br/><footer style="color: #777777">
			Power by 
			<a href="https://cn.vuejs.org/">Vue.js</a> & <a href="https://www.mdui.org/zh-cn/">MDUI</a>
		</footer>
	</div>
</template>

<style scope>
body {
	height: 100%;
	margin: 0;
	overflow-x: hidden;
	overflow-y: hidden;
	padding: 5px;
	font-family: Roboto,Noto Sans SC,PingFang SC,Lantinghei SC,Microsoft Yahei,Hiragino Sans GB,"Microsoft Sans Serif",WenQuanYi Micro Hei,sans-serif;
}

#root {
	min-height: 100vh;
	position: relative;
	height: 100vh;
}

#main-container {
	position: absolute;
	overflow-y: auto;
	top: 50%;
	left: 50%;
	transform: translate(-50%, -50%); 
	display: flex;
	flex-direction: column;
	gap: 16px;
	padding: 24px;
	border-radius: 8px;
	box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
	width: 100%;
	max-width: 1000px;
	box-sizing: border-box;
	max-height: 100vh;
	overflow-y: auto;
	margin: 0 auto;
}

.responsive-image {
    width: 100%;
    height: auto;
}

h1 {
	white-space: nowrap;
}

h2 {
	margin: 0 0 16px 0;
	font-size: 24px;
	color: rgb(var(--mdui-color-on-surface-variant));
}

@media (max-width: 600px) {
	.main-container {
		padding: 16px;
	}
	h2 {
		font-size: 20px;
	}
}

.text-content {
	white-space: pre-wrap;
}
</style>

