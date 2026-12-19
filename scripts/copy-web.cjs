const fs = require("node:fs");
const path = require("node:path");

const root = path.resolve(__dirname, "..");
const destination = path.join(root, "www");
fs.mkdirSync(destination, { recursive: true });
fs.copyFileSync(
  path.join(root, "index.html"),
  path.join(destination, "index.html"),
);
console.log("Copied game HTML to www/ for Capacitor.");
