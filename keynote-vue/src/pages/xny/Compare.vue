<script setup lang="ts">
</script>

<template><div>
  <mdui-card variant="filled" id="background-card-1"> 
    <h2 id="header-1">优势</h2>
    <article id="para-1">
      <p class="fh5">
        &emsp;&emsp;新能源是典型的技术驱动型行业, 其核心研发与工程岗位高度依赖物理、化学、材料学的扎实基础
      </p>
      <p class="fh5">
        &emsp;&emsp;理科生的数理逻辑和实验能力, 能直接转化为解决技术问题的优势
      </p>
    </article>
  </mdui-card>
  <mdui-card variant="filled" id="background-card-2"> 
    <h2 id="header-2">困难</h2>
    <article id="para-2">
      <p class="fh5">
        &emsp;&emsp;这行最大的特点就是技术变得飞快。今天学的, 明年可能就过时了
      </p>
      <p class="fh5">
        &emsp;&emsp;所以需要不断学习新东西, 压力不小，适合那些真正对技术有热情、坐得住、喜欢钻研的人。工作环境也可能不像办公室那么光鲜, 有时候要去实验室或车间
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