<script setup lang="ts">
</script>

<template><div>
  <mdui-card variant="filled" id="background-card-1"> 
    <h2 id="header-1">优势</h2>
    <article id="para-1">
      <p class="fh5">
        &emsp;&emsp;行业的高质量发展需要科学支撑<br />无论是宠物医疗中的生物学、病理学，食品研发中的化学、营养学, 还是繁殖育种中的遗传学, 都离不开理科基础
      </p>
      <p class="fh5">
        &emsp;&emsp;理科生的科学素养更能推动行业专业化
      </p>
    </article>
  </mdui-card>
  <mdui-card variant="filled" id="background-card-2"> 
    <h2 id="header-2">困难</h2>
    <article id="para-2">
      <p class="fh5">
        &emsp;&emsp;工作体力消耗大（给大型犬洗澡、长时间手术），而且要直面动物的病痛甚至死亡，情感消耗也大
      </p>
      <p class="fh5">
        &emsp;&emsp;初期收入可能不高，需要一段时间的积累和沉淀
      </p>
    </article>
  </mdui-card>
</div></template>

<style scoped>
#background-card-1 {
  position: fixed;
  left: 6%;
  top: 18%;

  width: 41%;
  height: 70%;
}

#header-1 {
  position: fixed;
  left: 8%;
  top: 4%;
}

#para-1 {
  position: fixed;
  left: 8%;
  top: 16%;

  width: 37%;
}

#background-card-2 {
  position: fixed;
  left: 52%;
  top: 18%;

  width: 40%;
  height: 70%;
}

#header-2 {
  position: fixed;
  left: 54%;
  top: 4%;
}

#para-2 {
  position: fixed;
  left: 54%;
  top: 16%;

  width: 36%;
}
</style>