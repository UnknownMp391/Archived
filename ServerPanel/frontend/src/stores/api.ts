import { defineStore } from 'pinia'
import { reactive } from 'vue'

import { useAxios } from '@vueuse/integrations/useAxios'
import axios from 'axios'
import type { AxiosError, AxiosRequestConfig } from 'axios'

import { objectToQueryString } from '../utils.ts'
import type { UseAxiosOptions } from '@vueuse/integrations'


const useFetchStore = defineStore('fetch', () => {
	function getEndpoint() {
		return '/api/'
	}

	function fetch(method: string, url: string, data: Record<string, any> = {}, config = {}) {
		const baseURL = getEndpoint()
		const fullURL: string = method === 'GET' && data
			? `${baseURL}${url}?${objectToQueryString(data)}`
			: `${baseURL}${url}`
		const {
			response,
			isFinished,
			isLoading,
			execute,
		} = useAxios<any>(
			fullURL,
			{
				method,
				...(method === 'POST' ? { data } : {}),
				...(config || {}),
				headers: {
				},
			} as AxiosRequestConfig,
			{
				axios
			} as UseAxiosOptions
		)
		const exec = async () => {
			const start = Date.now()
			try { await execute() }
			catch (e) { 
				const err = e as AxiosError
				return {
					status: err.response?.status ?? -1,  // 如果没有 response，返回 -1
					data: err.response?.data ?? null,    // 如果没有 data，返回 null
					error: err,
				}
			}
			const stop = Date.now()
			return {
				status: response.value?.status,
				data: response.value?.data || null,
				duration: stop - start,
			}
		}
		return { execute: exec, isFinished, isLoading }
	}
	return {
		fetch
	}
})

export const useApiStore = defineStore('api', () => {
	let configuration = reactive({})
	let user = reactive({ logined: false })

	let { fetch } = useFetchStore()

	async function init() {
		if (Object.keys(configuration).length == 0) {
			const { execute } = fetch('GET', 'config')
			const result = await execute()
			if (result.status === 200) {
				Object.assign(configuration, result.data)
				if (result.data.user) {
					Object.assign(user, result.data.user)
					user.logined = true
				} else {
					user.logined = false
				}
			} //else 
				//configuration.status = result.status
		}
	}

	async function login(userName: string, password: string) {
		if (user.logined) return -1
		const { execute } = fetch('POST', 'account/login',{ userName, password })
		const result = await execute()
		if (result.status === 200) {
			Object.assign(user, result.data)
			user.logined = true
			return 0
		} else {
			user.logined = false
			return result.status
		}
	}

	async function logout() {
		if (!user.logined) return -1
		const { execute } = fetch('POST', 'account/logout')
		const result = await execute()
		if (result.status === 200) {
			user.logined = false
			return 0
		} else return result.status
		
	}

	async function metrics(): Promise<any> {
		const { execute } = fetch('GET', 'metrics')
		const result = await execute()
		if (result.status === 200) {
			return result.data
		} else return result.status
	}

	return {
		init, configuration, user,
		login, logout, metrics
	}
})
