<script setup lang="ts">
import { onBeforeMount } from 'vue';
import './style.scss'
import './typescale.scss'
import 'mdui/mdui.css'

import { RouterView } from 'vue-router';
import { setColorScheme } from 'mdui';

import { Chart, registerables } from 'chart.js'

onBeforeMount(() => {
  setColorScheme("#B33B15")
  Chart.register(...registerables)
})
</script>

<template>
  <main>
    <RouterView />
  </main>
</template>

<style scoped></style>