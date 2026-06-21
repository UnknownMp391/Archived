<script setup lang="ts">
import { Line } from 'vue-chartjs'

const szdxData = {
  labels: ['2022', '2024', '2025'],
  datasets: [
    {
      label: '普通本科',
      data: [584, 595, 602],
      borderColor: 'rgb(75, 192, 192)',
    },{
      label: '地方专项',
      data: [554, 570, 578],
      borderColor: 'rgb(192, 75, 192)',
    }
]}

const wsdxData = {
  labels: ['2022', '2023', '2024', '2025'],
  datasets: [
    {
      label: '广东物理本科线',
      data: [445, 439, 433, 430],
      borderColor: 'rgb(75, 75, 192)',
    },{
      label: '专业最低',
      data: [468, 470, 508, 510],
      borderColor: 'rgb(200, 75, 75)',
    }
]}
</script>
<template><div>
  <mdui-card variant="filled" id="background-card"> 
    <h2 id="header">分数线</h2>
    <h5 id="header-1">深圳大学：新能源科学与工程专业</h5>
    <div id="chart-1">
      <Line
        id="zsdx-line"
        :data="szdxData"
      />
    </div>
    <h5 id="header-2">五邑大学：电子信息工程</h5>
    <div id="chart-2">
      <Line
        id="wsdx-line"
        :data="wsdxData"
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
  left: 12%;
  top: 55%;
}

#header-2 {
  position: fixed;
  left: 62%;
  top: 35%;
}

#chart-1 {
  position: fixed;
  left: 10%;
  top: 20%;

  width: 40%;
}

#chart-2 {
  position: fixed;
  left: 52%;
  top: 50%;

  width: 40%;
}

</style>