# Docframes site

This site is built with [Docframes](https://github.com/luuduccanh34/docframes): pages are MDX in `content/`, visuals are data files in `src/visuals/`.

Before adding or changing a page, diagram, flow, journey or notebook:

1. Run `pnpm docframes guide`. It prints the folder with the guide that matches the installed version.
2. Read `AGENTS.md` there (design and content rules), then the recipe in `recipes/` for the job.
3. Never invent a number, a version or a source. Ask.
4. Finish with `pnpm docframes check --strict` and `pnpm typecheck`, then look at the page: light, dark, 375px.
