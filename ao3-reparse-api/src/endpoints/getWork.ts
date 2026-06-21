import { Num, OpenAPIRoute } from "chanfana"
import { z } from "zod"
import { type AppContext } from "../types/appContext"
import { buildFetch } from "../apiEndpoint"
import { parseWorkPage } from "../utils/parsers/work"

export class GetWork extends OpenAPIRoute {
  schema = {
    tags: ["Work"],
    summary: "Get a work",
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

    const work = parseWorkPage(content, workId, chapterId)

    return {
      work
    }
  }
}
