import { defineConfig } from 'vite';

export default defineConfig({
  // Relative asset paths work on both the profile domain root and project subpaths.
  base: './',
  build: {
    outDir: 'dist',
    sourcemap: false,
    target: 'es2020',
  },
});
