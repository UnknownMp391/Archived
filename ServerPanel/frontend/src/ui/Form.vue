<script setup>
import { ref, onMounted, nextTick } from 'vue'

const emit = defineEmits(['submit'])

const formRef = ref(null)

function handleSubmit(event) {
  event.preventDefault()
  const form = event.target

  if (!form.checkValidity()) {
    form.reportValidity()
    return
  }
  const formData = new FormData(form)
  const data = Object.fromEntries(formData.entries())
  emit('submit', data, event)
}

onMounted(async () => {
  // 等待 DOM 完全渲染 + mdui 初始化完成
  await nextTick()
    formRef.value?.addEventListener('submit', handleSubmit)
})
</script>

<template>
  <form ref="formRef">
    <slot></slot>
  </form>
</template>
