import { defineStore } from 'pinia'
import { useStorage } from '@vueuse/core'

const CURRENT_VERSION = 1

export const DEFAULT_SETTINGS = {
	version: CURRENT_VERSION,
	darkTheme: false,
	autoTheme: true,
	colorScheme: '#D1BCF1'
}

export const useAppSettingStore = defineStore('appSetting', () => {
	const stored = useStorage('app-settings', DEFAULT_SETTINGS)
	function resetSettings() {
		Object.assign(stored.value, { ...DEFAULT_SETTINGS })
	}
	return {
		value: stored.value,
		resetSettings,
	}
})


