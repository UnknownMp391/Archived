<script setup lang="ts">
import 'mdui/components/card.js'
import 'mdui/components/fab.js'

import '@mdui/icons/light-mode.js';
import DelayAppear from '../ui/DelayAppear.vue';
</script>

<template><div>
  <mdui-card variant="filled" id="background-card">
    <p id="lz1">
      今天我们所推荐的专业, 或许并不适合每一个人
      <br/>
      我们都有自己所热爱的, 想去追求的
      <br/>
      但是永远要有信心, 要相信
    </p>
    <delay-appear time="1800"><h4 id="lz2">
      你所热爱的事情, 终会带领你到你应该在的地方
    </h4></delay-appear>
    <delay-appear time="3600"><h4 id="lz3">
      你所追求的, 终将使你所向披靡
    </h4></delay-appear>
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

#lz1 {
position: fixed;
  left: 50%;
  top: 40%;

  width: 80%;
  text-align: center;

  transform: translate(-50%, -50%);
}

#lz2 {
position: fixed;
  left: 50%;
  top: 60%;

  width: 80%;
  text-align: center;

  transform: translate(-50%, -50%);
}

#lz3 {
position: fixed;
  left: 50%;
  top: 68%;

  width: 80%;
  text-align: center;

  transform: translate(-50%, -50%);
}

</style>