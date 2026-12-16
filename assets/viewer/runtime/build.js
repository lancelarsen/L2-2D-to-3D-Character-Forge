// The generated classic script is shared by the hosted and single-file viewers.
import { build } from "esbuild";
import { readFileSync, writeFileSync } from "node:fs";
const license = readFileSync("node_modules/three/LICENSE", "utf8").trim();
const result = await build({
  entryPoints: ["stage.js"],
  bundle: true, minify: true, format: "iife", globalName: "ModelMotion",
  platform: "browser", target: "es2020", write: false, legalComments: "inline",
  banner: {js: "/*! Built with runtime/build.js. Three.js and its addons\n" + license + "\n*/"},
});
const source = result.outputFiles[0].text;
if (/<\/script/i.test(source)) throw new Error("Unsafe inline script terminator");
writeFileSync("../motion.js", source);
