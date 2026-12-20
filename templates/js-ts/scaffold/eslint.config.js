import js from "@eslint/js";
import tseslint from "typescript-eslint";

// Naming convention (claude_practices): my_variable, myFunction, MyClass, UPPER_SNAKE constants.
const NAMING_RULES = [
  "error",
  { selector: "default", format: null },
  { selector: "variable", format: ["snake_case", "UPPER_CASE"], leadingUnderscore: "allow" },
  { selector: "variable", types: ["function"], format: ["camelCase"] },
  { selector: "parameter", format: ["snake_case"], leadingUnderscore: "allow" },
  { selector: "parameter", types: ["function"], format: ["camelCase"] },
  { selector: "function", format: ["camelCase"] },
  { selector: ["classMethod", "typeMethod"], format: ["camelCase"] },
  { selector: ["classProperty", "parameterProperty"], format: ["snake_case", "UPPER_CASE"] },
  { selector: "typeLike", format: ["PascalCase"] },
  { selector: "enumMember", format: ["UPPER_CASE"] },
];

export default tseslint.config(
  {
    ignores: [
      "dist/**",
      "coverage/**",
      "node_modules/**",
      "build/**",
      "install/**",
      "log/**",
      ".venv/**",
    ],
  },
  js.configs.recommended,
  ...tseslint.configs.recommended,
  {
    files: ["**/*.ts", "**/*.tsx"],
    languageOptions: {
      parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname },
    },
    rules: { "@typescript-eslint/naming-convention": NAMING_RULES },
  },
);
