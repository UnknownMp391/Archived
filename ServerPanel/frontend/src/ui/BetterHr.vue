<script setup>
import 'mdui/components/divider.js'
defineProps(['class', 'vertical'])
</script>

<template>
  <mdui-divider :class="['hr-divider', $attrs.class]" :vertical="$attrs.vertical ? true : false"></mdui-divider>
</template>

<style scoped>
.hr-divider {
  margin: 8px 0px;
}
</style>

