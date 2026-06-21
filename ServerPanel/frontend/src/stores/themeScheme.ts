import { ref, computed, watch } from 'vue'
import { defineStore, skipHydrate } from 'pinia'
import { useDark } from '@vueuse/core'

import { setTheme } from 'mdui/functions/setTheme.js'
import { setColorScheme } from 'mdui/functions/setColorScheme.js'

import { useAppSettingStore } from './appSetting.ts' 
import type { Theme } from 'mdui/internal/theme.js'

export const useThemeStore = defineStore('themeScheme', () => {
	const isDark = useDark()
	const appSetting = useAppSettingStore()

	const mode = ref<Theme>( 
		appSetting.value.autoTheme 
			? 'auto' 
			: appSetting.value.darkTheme 
				? 'dark' 
				: 'light'
	)

	const color = ref(appSetting.value.colorScheme)

	watch(mode, (newV) => setTheme(newV))
	watch(color, (newV) => {setColorScheme(newV)})

	function switchMode(callback: CallableFunction | null) {
		const newMode = mode.value === 'auto'
			? isDark.value ? 'light' : 'dark'
			: mode.value === 'dark' ? 'light' : 'dark'
		mode.value = newMode
		callback?.(newMode)
	}

	function applyTheme() {
		setTheme(mode.value)
		setColorScheme(color.value)
	}

	return { 
		applyTheme, 
		switchMode, 
		mode: skipHydrate(mode),
		color: skipHydrate(color),
		darked: computed(() => 
			mode.value === 'auto' 
				? isDark.value 
				: mode.value === 'dark' 
		)
	}
})
