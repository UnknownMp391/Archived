<script setup lang="ts">
import { Line } from 'vue-chartjs'

const lnsfData = {
  labels: ['2024', '2025'],
  datasets: [
    {
      label: '最低分',
      data: [519, 521],
      borderColor: 'rgb(75, 192, 72)',
    }
]}

const gdlgData = {
  labels: ['2021', '2022', '2023', '2024', '2025'],
  datasets: [
    {
      label: '本科线',
      data: [432, 445, 439, 433, 430],
      borderColor: 'rgb(75, 200, 192)',
    },{
      label: '电气工程及其自动化',
      data: [433, 453, 443, 457, 458],
      borderColor: 'rgb(200, 75, 75)',
    },{
      label: '自动化',
      data: [433, 449, 440, 449, 458],
      borderColor: 'rgb(200, 75, 230)',
    }, {
      label: '电子信息工程',
      data: [433, 450, 441, 452, 453],
      borderColor: 'rgb(60, 75, 230)',
    }
]}
</script>
<template><div>
  <mdui-card variant="filled" id="background-card"> 
    <h2 id="header">分数线</h2>
    <h5 id="header-1">岭南师范学院：<br/>新能源汽车工程技术</h5>
    <p id="para-1" class="fs1">岭南师范学院新能源汽车工程技术为2024年新增职教本科专业，仅公布2024-2025年分数线</p>
    <div id="chart-1">
      <Line
        id="zsdx-line"
        :data="lnsfData"
      />
    </div>
    <h5 id="header-2">广东理工学院：<br/>电气工程及其自动化等专业</h5>
    <div id="chart-2">
      <Line
        id="wsdx-line"
        :data="gdlgData"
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
  left: 55%;
  top: 30%;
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


#para-1 {
  position: fixed;
  left: 12%;
  top: 65%;
  width: 36%;
}
</style>