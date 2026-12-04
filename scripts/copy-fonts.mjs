import { copyFile, mkdir } from "node:fs/promises";

const source = new URL("../node_modules/@fontsource-variable/vazirmatn/", import.meta.url);
const destination = new URL("../static/generated/", import.meta.url);
await mkdir(destination, { recursive: true });

for (const name of ["arabic", "latin"]) {
  const file = `vazirmatn-${name}-wght-normal.woff2`;
  await copyFile(new URL(`files/${file}`, source), new URL(file, destination));
}
await copyFile(new URL("LICENSE", source), new URL("vazirmatn-LICENSE.txt", destination));

await copyFile(new URL("../node_modules/htmx.org/dist/htmx.min.js", import.meta.url), new URL("htmx.min.js", destination));
