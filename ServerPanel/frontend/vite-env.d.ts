declare module '*.css'
declare module '*.scss'
declare module '*.less'

interface ImportMetaEnv {
  readonly SSR: bool
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}