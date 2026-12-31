# NCARVIS Portfolio

A static, responsive portfolio for GitHub Pages. Built with Vite, TypeScript, and Three.js.

## Local development

```bash
npm install
npm run dev
```

## Production build

```bash
npm run build
npm run preview
```

Vite outputs the production site to `dist/`.

## GitHub Pages

This repository is the account profile repository (`beluuwuleo1/beluuwuleo1`), so the site uses the root base path. The workflow at `.github/workflows/deploy.yml` builds the project and deploys `dist/` to GitHub Pages whenever changes reach `main`.

In GitHub, open **Settings → Pages** and set **Build and deployment → Source** to **GitHub Actions**. The first workflow run will publish the site at:

https://beluuwuleo1.github.io/

## Notes

- The 3D hero uses Three.js and a lightweight custom scene.
- If WebGL is unavailable, the CSS artwork and page content remain visible.
- Reduced-motion preferences disable the animated scene.
- Project descriptions link to public repositories and are intentionally framed as experiments/builds rather than invented client work.
- The original profile `README.md` is preserved.
