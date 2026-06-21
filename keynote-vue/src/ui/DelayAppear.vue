<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue';

const prop = defineProps<{
  time: number | string
}>()

const show = ref(false)

let timer: number | null = null;

onMounted(() => timer = setTimeout(() => show.value = true, typeof prop.time == 'string' ? parseInt(prop.time) : prop.time))

onBeforeUnmount(() => timer ? clearTimeout(timer) : undefined)
</script>

<template>
  <Transition name="fade">
    <slot v-if="show"></slot>
  </Transition>
</template>