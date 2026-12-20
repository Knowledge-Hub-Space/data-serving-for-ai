import { defineVisuals } from "@docframes/flow/validate"
import { dpForAiOverview } from "./dp-for-ai/overview.diagram"
import { stack } from "./overview/stack.diagram"

/** Every diagram and flow of this site. Cross-checked at startup; MDX refers to them by id. */
export const visuals = defineVisuals({
  diagrams: [dpForAiOverview, stack],
  flows: [],
})
