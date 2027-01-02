import js from "@eslint/js";
import globals from "globals";

export default [
  js.configs.recommended,
  { files: ["public/**"], languageOptions: { globals: globals.browser } },
  { files: ["tests/**"], languageOptions: { globals: globals.node } },
];
