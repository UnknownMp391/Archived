import { Num, OpenAPIRoute } from "chanfana"
import { z } from "zod"
import { type AppContext } from "../../types/appContext"
import { buildFetch } from "../../apiEndpoint"

export class GetRawWork extends OpenAPIRoute {
  schema = {
    tags: ["Work", "Debug"],
    summary: "Get a work in raw",
    request: {
      params: z.object({
        workId: Num({ description: "Work Id" }),
        chapterId: Num({ description: "Chapter Id" }).optional()
      })
    }
  }

  async handle(c: AppContext) {
    const data = await this.getValidatedData<typeof this.schema>()

    const { workId, chapterId } = data.params

    const response = await buildFetch(`/works/${workId}?view_adult=yes`)

    const content = await response.text()

    return {
      content,
      status: response.status
    }
  }
}
