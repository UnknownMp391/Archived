<script setup lang="ts">
import { computed, onBeforeMount, onMounted, ref } from 'vue';

import { useApiStore } from '@/stores/api'

import 'mdui/components/card.js'
import 'mdui/components/linear-progress.js'
import { mduiSnackbar } from '@/utils';

let interval: null | number = null

const api = useApiStore()

const metricsData = ref<any>(null)

onMounted(async () => {
    metricsData.value = await api.metrics()
    interval = setInterval(async () => {
        try {metricsData.value = await api.metrics()}
        catch {mduiSnackbar('加载错误')}
    }, 2500)
})

onBeforeMount(() => {
    if (interval != null) clearInterval(interval)
})

const loadPercent = computed(() => 
    metricsData != null ?
    ((metricsData.value.load.load1 / metricsData.value.cpuCore.logical_core) * 100)
    : 0
)

function formatBytes(bytes: number, decimals = 2) {
  if (bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB', 'PB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  const value = bytes / Math.pow(k, i);
  return `${value.toFixed(decimals)} ${sizes[i]}`;
}

function toOpts(options: any): string {
    return Object.entries(options)
        .map(([key, value]) => (value === null ? key : `${key}=${value}`))
        .join(',');
}

</script>

<template>
    
        <h2>资源监控</h2>
        <template v-if="metricsData != null">
            <section :class=" loadPercent > 80 ? 'warning' : ''"><mdui-card variant="filled">
                <h4>负载 {{ loadPercent.toFixed(2) }}%</h4>
                {{ metricsData.load.load1.toFixed(2) }}, {{ metricsData.load.load5.toFixed(2) }}, {{ metricsData.load.load15.toFixed(2) }}
                <mdui-linear-progress :max="metricsData.cpuCore.logical_core" :value="metricsData.load.load1"></mdui-linear-progress>
            </mdui-card></section>
        
            <section :class=" metricsData.cpu.avg_usage > 80 ? 'warning' : ''"><mdui-card variant="filled">
                <h4>CPU {{ metricsData.cpu.avg_usage.toFixed(2) }}%</h4>
                <mdui-linear-progress max="100" :value="metricsData.cpu.avg_usage"></mdui-linear-progress>
                <span>核心 (L/P): {{ metricsData.cpuCore.logical_core }} / {{ metricsData.cpuCore.phsyics_core }}</span><br/>
                <span>频率: {{ metricsData.cpu.freq.toFixed(2) }}MHz</span>
            </mdui-card></section>

            <section :class="(metricsData.memory.used / metricsData.memory.total) > 0.8 || (metricsData.memory.swap.used / metricsData.memory.swap.total) > 0.8 ? 'warning' : ''"><mdui-card variant="filled">
                <h4>内存 {{ formatBytes(metricsData.memory.used + metricsData.memory.kernel) }} / {{ formatBytes(metricsData.memory.total) }}
                    ({{ ((metricsData.memory.used + metricsData.memory.kernel) / metricsData.memory.total * 100).toFixed(2) }}%)</h4>
                <mdui-linear-progress :max="metricsData.memory.total" :value="metricsData.memory.used + metricsData.memory.kernel"></mdui-linear-progress>
                <span>
                    已用: {{ formatBytes(metricsData.memory.used) }}
                    ({{ (metricsData.memory.used / metricsData.memory.total * 100).toFixed(2) }}%)
                </span><br/>
                <span>
                    缓存: {{ formatBytes(metricsData.memory.cache) }}
                    ({{ (metricsData.memory.cache / metricsData.memory.total * 100).toFixed(2) }}%)
                </span><br/>
                <span>
                    缓冲: {{ formatBytes(metricsData.memory.buffer) }}
                    ({{ (metricsData.memory.buffer / metricsData.memory.total * 100).toFixed(2) }}%)
                </span><br/>
                <span>
                    内核: {{ formatBytes(metricsData.memory.kernel) }}
                    ({{ (metricsData.memory.kernel / metricsData.memory.total * 100).toFixed(2) }}%)
                </span>
                <Hr />
                <h4>交换 {{ formatBytes(metricsData.memory.swap.used) }} / {{ formatBytes(metricsData.memory.swap.total) }}
                    ({{ (metricsData.memory.swap.used / metricsData.memory.swap.total * 100).toFixed(2) }}%)</h4>
                <mdui-linear-progress :max="metricsData.memory.swap.total" :value="metricsData.memory.swap.used"></mdui-linear-progress>
                <span>
                    交换入: {{ formatBytes(metricsData.memory.swap.swap_in) }}
                </span><br/>
                <span>
                    交换出: {{ formatBytes(metricsData.memory.swap.swap_out) }}
                </span>
            </mdui-card></section>
            <section><mdui-card variant="filled">
                <h4>磁盘 {{ metricsData.disk.percent.toFixed(2) }}%</h4>
                <mdui-linear-progress max="100" :value="metricsData.disk.percent"></mdui-linear-progress>
                <strong style="font-size: large;">读</strong><br/>
                <span>
                    带宽: {{ formatBytes(metricsData.disk.read) }} /s
                </span><br/>
                <span>
                    IOPS: {{ metricsData.disk.read_iops.toFixed(2) }} /s
                </span><br/>
                <span>
                    延迟: {{ metricsData.disk.read_latency.toFixed(2) }} ms
                </span><br/>
                <strong style="font-size: large;">写</strong><br/>
                <span>
                    带宽: {{ formatBytes(metricsData.disk.write) }} /s
                </span><br/>
                <span>
                    IOPS: {{ metricsData.disk.write_iops.toFixed(2) }} /s
                </span><br/>
                <span>
                    延迟: {{ metricsData.disk.write_latency.toFixed(2) }} ms
                </span>
            </mdui-card></section>

            <section><mdui-card variant="outlined" class="mdui-table">
                <h4>文件系统</h4>
                <table>
                    <thead><tr>
                        <th scope="col">设备</th>
                        <th scope="col">挂载点</th>
                        <th scope="col">类型</th>
                        <!--<th scope="col">参数</th>-->
                        <th scope="col">总大小</th>
                        <th scope="col">已用</th>
                        <th scope="col">空闲</th>
                        <th scope="col">保留</th>
                        <th scope="col">百分比</th>
                    </tr></thead>
                    <tr v-for="part in metricsData.fs">
                        <th scope="row">{{ part.device }}</th>
                        <td>{{ part.mount_point }}</td>
                        <td>{{ part.type }}</td>
                        <!--<td>{{ toOpts(part.options) }}</td>-->
                        <td>{{ formatBytes(part.total) }}</td>
                        <td>{{ formatBytes(part.used) }}</td>
                        <td>{{ formatBytes(part.free) }}</td>
                        <td>{{ formatBytes(part.reversed) }}</td>
                        <td>{{ part.percent.toFixed(2) }}%</td>
                    </tr>
                </table>
            </mdui-card></section>
            
        </template>
    <template v-else>加载中</template>
</template>

<style lang="css" scoped>
.warning {
    color: rgb(var(--mdui-color-error));
}
</style>