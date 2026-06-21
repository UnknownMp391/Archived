<script setup lang="ts">
</script>

<template><div>
  <h2 id="header">优秀院校</h2>
  <mdui-card variant="filled" id="background-card-1"> 
    <article id="para-1">
      <img src="/images/lnsf/1.jpg" id="img-1-1">
      <p class="fh5">
        岭南师范学院: 新能源汽车工程技术
        <br/>
        <span class="fs1">本科层次职业教育，重产教融合</span>
      </p>
      <p>
        这类省属应用型本科，相关专业录取分数通常在本科线上 20 - 40 分左右，性价比较高
      </p>
    </article>
  </mdui-card>
  <mdui-card variant="filled" id="background-card-2"> 
    <article id="para-2">
      <img src="/images/gdlg/1.jpg" id="img-2-1">
      <img src="/images/gdlg/2.jpg" id="img-2-2">
      <p class="fh5">
        广东理工学院:
        <br/>
        电气工程、自动化等专业
      </p>
      <p>
        电气工程及其自动化等专业设有新能源方向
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

#header {
  position: fixed;
  left: 8%;
  top: 4%;
}

#img-1-1 {
  position: fixed;
  left: 10%;
  top: 21%;

  height: 20%;
}

#para-1 {
  position: fixed;
  left: 8%;
  top: 40%;

  width: 37%;
}

#background-card-2 {
  position: fixed;
  left: 52%;
  top: 18%;

  width: 40%;
  height: 70%;
}

#para-2 {
  position: fixed;
  left: 54%;
  top: 40%;

  width: 36%;
}

#img-2-1 {
  position: fixed;
  left: 55%;
  top: 21%;

  height: 20%;
}

#img-2-2 {
  position: fixed;
  left: 74%;
  top: 24%;

  height: 15%;
}
</style>