import { defineNotebooks } from "@docframes/notebook/validate"
import { dpForAiNotebook } from "./dp-for-ai/dp-for-ai.notebook"

/** Every 3D notebook of this site. Start one with `docframes new notebook <id>`; pages open it with <Notebook id="..." />. */
export const notebooks = defineNotebooks([dpForAiNotebook])
