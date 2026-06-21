<script setup lang="ts">
import 'mdui/components/card.js'
import 'mdui/components/fab.js'

import '@mdui/icons/light-mode.js';
</script>

<template><div>
  <mdui-card variant="filled" id="background-card">
    <h1 id="main-title">职业介绍</h1>
    <h3 id="group-label">第六小组</h3>
  </mdui-card>
</div></template>

<style scoped>
#background-card {
  position: fixed;
  left: 6%;
  top: 10%;

  width: 88%;
  height: 80%;
}

#main-title {
  position: fixed;
  left: 50%;
  top: 40%;

  transform: translate(-50%, -50%);
}

#group-label {
position: fixed;
  left: 50%;
  top: 60%;

  transform: translate(-50%, -50%);
}

</style>