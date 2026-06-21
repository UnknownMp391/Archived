<script setup lang="ts">
import 'mdui/components/card.js'
</script>

<template><div>
  <mdui-card variant="filled" id="background-card">
    <h1 id="main-title">一</h1>
    <h1 id="name-label">新能源</h1>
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

#name-label {
position: fixed;
  left: 50%;
  top: 60%;

  transform: translate(-50%, -50%);
}
</style>