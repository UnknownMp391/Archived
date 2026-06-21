<script setup lang="ts">
import '../keynote.scss'

import IndexStore from '../stores/index';

import 'mdui/components/card.js'
import 'mdui/components/button-icon.js'

import '@mdui/icons/navigate-before.js'
import '@mdui/icons/navigate-next.js'
import { useDark, useElementSize } from '@vueuse/core'

import { computed, onBeforeUnmount, onMounted, useTemplateRef, watch } from 'vue';
import { Chart } from 'chart.js';
import { getTheme, setTheme } from 'mdui';

const indexStore = IndexStore()

const el = useTemplateRef('el')
const elSize = useElementSize(el)

const fontSize = computed(() => 0.01 * 2.8 * Math.min(elSize.height.value, elSize.width.value))
watch(fontSize, (value) => {
  if (value) {
    Chart.defaults.font.size = value
  }
})

function handleInput(event: KeyboardEvent) {
  switch(event.key) {
    case 'ArrowUp':
    case 'ArrowLeft':
    case 'PageUp':
      event.preventDefault();
      indexStore.prevPage()
      break;
    case 'ArrowDown':
    case 'ArrowRight':
    case 'PageDown':
      event.preventDefault();
      indexStore.nextPage()
      break;
  }
}

onMounted(() => {
  document.addEventListener('keydown', handleInput);
})

onBeforeUnmount(() => {
  document.removeEventListener('keydown', handleInput);
})

</script>

<template>
  <section class="page article keynote" ref="el">
    <Transition name="fade" appear>
      <component :is="indexStore.page" />
    </Transition>
  </section>
  <mdui-card variant="filled" id="controller">
    <mdui-button-icon id="navigate-prev" @click="indexStore.prevPage" :disabled="indexStore.isBegin">
      <mdui-icon-navigate-before>
      </mdui-icon-navigate-before>
    </mdui-button-icon>
    <span id="index-label">{{ indexStore.index + 1 }} / {{ indexStore.length }}</span>
    <mdui-button-icon id="navigate-next" @click="indexStore.nextPage" :disabled="indexStore.isEnd">
      <mdui-icon-navigate-next>
      </mdui-icon-navigate-next>
    </mdui-button-icon>
  </mdui-card>
  <mdui-fab variant="tertiary" id="btn-lgt" @click="setTheme(getTheme() == 'auto' ? useDark() ? 'dark' : 'light' : getTheme() == 'dark' ? 'light' : 'dark')">
    <mdui-icon-light-mode slot="icon"></mdui-icon-light-mode>
  </mdui-fab>
</template>

<style scoped>
.page {  
  aspect-ratio: 16 / 9;
  
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  
  contain: layout style paint;
  will-change: transform;
}

@media (min-aspect-ratio: 16/9) {
  .page {
    max-width: 100%;
    height: 100%;
  }
}

@media (max-aspect-ratio: 16/9) {
  .page {
    width: 100%;
    max-height: 100%;
  }
}

#controller {
  position: fixed;
  right: 16px;
  bottom: 16px;

  padding: 8px 8px 8px 8px;

  display: flex;
  flex-direction: row;
  align-items: center;

  background-color: rgb(var(--mdui-color-tertiary-container));
}
#navigate-prev {
  margin-right: 16px;
}
#navigate-next {
  margin-left: 16px;
}
#font-scale-label {
  position: fixed;
  left: 16px;
  bottom: 16px;
}
#btn-lgt {
  position: fixed;
  left: 16px;
  bottom: 16px;
}
</style>