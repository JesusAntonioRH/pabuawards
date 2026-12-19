// @ts-check
import { defineConfig } from "astro/config";

import tailwindcss from "@tailwindcss/vite";

const githubPages = process.env.GITHUB_PAGES === "true";

// https://astro.build/config
export default defineConfig({
  site: githubPages ? "https://jesusantoniorh.github.io" : undefined,
  base: githubPages ? "/pabuawards" : "/",
  vite: {
    plugins: [tailwindcss()],
  },
});
