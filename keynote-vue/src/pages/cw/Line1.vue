<script setup lang="ts">
import { Line } from 'vue-chartjs'
const hnnyData = {
  labels: ['2021', '2022', '2023', '2024', '2025'],
  datasets: [
    {
      label: '广东物理本科线',
      data: [432, 445 ,439, 433, 430],
      borderColor: 'rgb(75, 75, 192)',
    },{
      label: '动物科学',
      data: [544, 556, 561, 566, 566],
      borderColor: 'rgb(200, 75, 75)',
    }
]}
</script>
<template><div>
  <mdui-card variant="filled" id="background-card"> 
    <h2 id="header">分数线</h2>
    <h5 id="header-1">中国农业大学: <br/>"动物科学 (伴侣动物)" 专业</h5>
    <table id="chart-1" class="mdui-table">
      <thead>
        <tr>
          <th>年份</th>
          <th>本科线</th>
          <th>最低分</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>2025</td>
          <td>430</td>
          <td>614</td>
        </tr>
      </tbody>
    </table>
    <p id="para-1">中国农业大学动物科学（伴侣动物）为2025年新增本科专业方向，仅2025年有公开投档数据</p>
    <h5 id="header-2">华南农业大学 "宠物科学" 创新班</h5>
    <div id="chart-2">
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
  left: 10%;
  top: 50%;
}

#header-2 {
  position: fixed;
  left: 55%;
  top: 35%;
}

#chart-1 {
  position: fixed;
  left: 10%;
  top: 22%;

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
  left: 10%;
  top: 60%;

  width: 40%;
}

</style>