import { defineConfig } from 'vite';

export default defineConfig({
  // This is the account's profile repository, so GitHub Pages serves it at the domain root.
  base: '/',
  build: {
    outDir: 'dist',
    sourcemap: false,
    target: 'es2020',
  },
});