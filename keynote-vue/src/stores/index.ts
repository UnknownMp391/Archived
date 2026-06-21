import { defineStore } from "pinia";
import { computed, ref } from "vue";

import SecondPage from "../pages/Second.vue";
import MainIndex from "../pages/MainIndex.vue";
import XNYCover from "../pages/xny/Cover.vue";
import XNYImport from "../pages/xny/Import.vue";
import XNYWCID from "../pages/xny/WCID.vue";
import XNYCompare from "../pages/xny/Compare.vue";
import XNYYuanxiao1 from "../pages/xny/Yuanxiao1.vue";
import XNYYuanxiao2 from "../pages/xny/Yuanxiao2.vue";
import XNYLine1 from "../pages/xny/Line1.vue";
import XNYLine2 from "../pages/xny/Line2.vue";
import CWCover from "../pages/cw/Cover.vue";
import CWImport from "../pages/cw/Import.vue";
import CWWCID from "../pages/cw/WCID.vue";
import CWCompare from "../pages/cw/Compare.vue";
import CWYuanxiao1 from "../pages/cw/Yuanxiao1.vue";
import CWLine1 from "../pages/cw/Line1.vue";
import CWLine2 from "../pages/cw/Line2.vue";
import CWYuanxiao2 from "../pages/cw/Yuanxiao2.vue";
import End from "../pages/End.vue";

const pages = [
  SecondPage, MainIndex,
  XNYCover, XNYImport, XNYWCID, XNYCompare, XNYYuanxiao1, XNYYuanxiao2, XNYLine1, XNYLine2,
  CWCover, CWImport, CWWCID, CWCompare, CWYuanxiao1, CWYuanxiao2, CWLine1, CWLine2,
  End
]

const length = pages.length

export default defineStore('index', () => {
  const index = ref(0)
  const page = computed(() => pages[index.value > 0 ? index.value : -index.value % length])

  function setIndex(newIndex: number) {
    index.value = newIndex
  }

  function nextPage(force: boolean = false) {
    if (force === true || index.value == length - 1) return false;
    index.value++
    if (index.value >= length) index.value = 0;
    return index.value == 0
  }

  function prevPage(force: boolean = false) {
    if (force === true || index.value == 0) return false;
    index.value--
    if (index.value < 0) index.value = length - 1;
    return index.value == length - 1
  }

  return {
    index, page, length,
    setIndex, nextPage, prevPage,
    isBegin: computed(() => index.value == 0),
    isEnd: computed(() => index.value == length - 1)
  }
})