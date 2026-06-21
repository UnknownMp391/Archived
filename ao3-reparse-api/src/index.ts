import { fromHono } from "chanfana"
import { Hono } from "hono"

import { GetWork } from "./endpoints/getWork"
import { GetRawWork } from "./endpoints/debug/getRawWork"

const app = new Hono<{ Bindings: Env }>()

const openapi = fromHono(app, {
  docs_url: "/swagger"
})

openapi.get("/api/work/:workId", GetWork)
openapi.get("/api/debug/:workId", GetRawWork)

export default app
