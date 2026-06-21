import { ref } from 'vue'
import { defineStore } from 'pinia'

import { breakpoint } from 'mdui/functions/breakpoint.js'
import { observeResize } from 'mdui/functions/observeResize.js'

export const useMobileScreen = defineStore('deviceMobileScreen', () => {
	function _() { 
		return breakpoint().down('md') ? true : false
	}
	const isMobile = ref(_())
	observeResize(document.body, (_1, _2) => {
		isMobile.value = _()
	})
	function reCal() {
		isMobile.value = _()
	}
	return {
		isMobile,
		reCal
	}
})
