# Plain JavaScript web apps (existing)

For an existing web app in plain JavaScript (no React or other framework). It stays JavaScript; moving to TypeScript is only the owner's choice (`typescript.md`, "Moving from JavaScript"). New web apps use React or Flutter.

## Detect
An `index.html` with `.js` files, with or without a `package.json` that has no React. A server framework dependency (Express and others) is a Node server: not supported.

## Working rules
- The project's structure, tools and style win. Add no framework, bundler or package without the owner's yes.
- Smallest change; every screen keeps its states, keyboard use and the 360 px check. Security: `fsdevops-security/references/web.md`.

## Gate
The project's own scripts first. Where there is none:
- Syntax: `node --check <file>` for each own `.js` file (https://nodejs.org/api/cli.html). It does not notice a missing import; open the page and read the console. An import or export error only because Node read a browser module as CommonJS is NOT RUN, not FAIL.
- Logic: Node's built-in test runner, `node --test` (https://nodejs.org/api/test.html).
- Types, optional: `// @ts-check` on the first line of a file makes TypeScript report type errors without converting it (https://www.typescriptlang.org/docs/handbook/intro-to-js-ts.html). Needs an editor with TypeScript, or `tsc --allowJs --checkJs --noEmit --target es2022 --module esnext --moduleResolution bundler --lib es2022,dom <files>`; TypeScript 6 and later are strict by default: add `--strict false` when parameters have no JSDoc types.

What cannot run is NOT RUN, never a pass.

## Release
Use the project's existing way. Know the way back before the deploy, and check a clean URL (no cache, signed out) after it.

## Not covered
Node servers, Next.js, React Native.
