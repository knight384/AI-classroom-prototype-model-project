// Read package manifests only. The controller supplies the committed lock on stdin.
const fs = require("node:fs");
const path = require("node:path");
const lock = JSON.parse(fs.readFileSync(0, "utf8")).packages;
const manifest = require("./package.json");
const forbidden = new Set([...Object.keys(manifest.devDependencies), "playwright", "playwright-core"]);
let packages = 0;
let locked = true;
let toolsAbsent = true;
function inspect(dir) {
  for (const name of fs.readdirSync(dir)) {
    if (name.startsWith(".")) continue;
    const sub = path.join(dir, name);
    if (name.startsWith("@")) { inspect(sub); continue; }
    const pkg = JSON.parse(fs.readFileSync(path.join(sub,"package.json"), "utf8"));
    const entry = lock[sub.split(path.sep).join("/")];
    packages++;
    if (forbidden.has(pkg.name) || entry?.dev) toolsAbsent = false;
    if (!entry || entry.version !== pkg.version) locked = false;
    if (fs.existsSync(path.join(sub,"node_modules"))) inspect(path.join(sub,"node_modules"));
  }
}
inspect("node_modules");
const imports = Object.keys(manifest.dependencies).every(name => {
  const file = path.join("node_modules",name,"package.json");
  return fs.existsSync(file) && !!require.resolve(name);
});
console.log(JSON.stringify({
  uid:process.getuid(), packages, locked, imports,
  runtime:process.versions.node==="24.15.0" && process.env.NODE_ENV==="production",
  layout:fs.existsSync(".next/BUILD_ID") && !["tests","src",".env",".git",".next/cache"].some(f=>fs.existsSync(f)),
  tools_absent:toolsAbsent && !["playwright","playwright-core","eslint","tsc"].some(tool=>fs.existsSync("node_modules/.bin/"+tool))
}));
