<script setup lang="ts">
import { Line } from 'vue-chartjs'
const hnnyData = {
  labels: ['2023', '2024', '2025'],
  datasets: [
    {
      label: '动物医学',
      data: [498, 505, 507],
      borderColor: 'rgb(75, 75, 192)',
    },{
      label: '动物科学',
      data: [498, 505, 543],
      borderColor: 'rgb(192, 75, 192)',
    }
]}
</script>
<template><div>
  <h2 id="header">分数线</h2>
  <mdui-card variant="filled" id="background-card"> 
    <h5 id="header-1">华南农业大学 "宠物科学" 创新班</h5>
    <div id="chart-1">
      <Line
        id="wsdx-line"
        :data="hnnyData"
      />
    </div>
  </mdui-card>
</div></template>

<style scoped>
#background-card {
  position: fixed;
  left: 6%;
  top: 18%;

  width: 88%;
  height: 70%;
}

#header {
  position: fixed;
  left: 10%;
  top: 4%;
}

#header-1 {
  position: fixed;
  left: 50%;
  top: 77%;

  transform: translate(-50%, -50%);
}

#header-2 {
  position: fixed;
  left: 55%;
  top: 35%;
}

#chart-1 {
  position: fixed;
  left: 18%;
  top: 20%;

  width: 65%;
}

</style>