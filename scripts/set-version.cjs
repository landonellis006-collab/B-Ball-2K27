const fs = require("node:fs");
const path = require("node:path");

const version = process.env.RELEASE_VERSION;
if (!version || !/^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$/.test(version)) {
  throw new Error(
    `Expected a semver RELEASE_VERSION, received: ${version || "(empty)"}`,
  );
}
const root = path.resolve(__dirname, "..");
const packagePath = path.join(root, "package.json");
const lockPath = path.join(root, "package-lock.json");
const pkg = JSON.parse(fs.readFileSync(packagePath, "utf8"));
const lock = JSON.parse(fs.readFileSync(lockPath, "utf8"));
pkg.version = version;
lock.version = version;
if (lock.packages?.[""]) lock.packages[""].version = version;
fs.writeFileSync(packagePath, `${JSON.stringify(pkg, null, 2)}\n`);
fs.writeFileSync(lockPath, `${JSON.stringify(lock, null, 2)}\n`);
console.log(`Set release package version to ${version}`);
