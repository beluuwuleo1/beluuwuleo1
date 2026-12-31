# Project Handoff — NCARVIS Personal Website

## Direction
- This is the user's personal website, not a designer agency, client portfolio, or fictional persona.
- Public identity: NCARVIS / @beluuwuleo1. Do not display the user's legal/real name.
- Visual reference: user's uploaded 57-second screen recording. Use its light, rounded, minimal visual language: white/light-grey surfaces, muted lavender, soft shadows, centered intro, floating previews, compact black floating menu, FAQ and dark 3D closing scene.
- Content is about the user: student, maker, learner and technology enthusiast. Do not invent professional roles, clients, testimonials, experience years, client metrics or agency services.

## Verified projects
- Diy-phone: ESP32-2432S028R / CYD pocket-sized control panel; Arduino/PlatformIO, LVGL and companion web interface. Hardware validation is separate from firmware build status.
- Magnet: Android AI coding agent and chat assistant, Kotlin / Jetpack Compose.
- fileforge: browser-based file workspace; README separates implemented from unfinished features.
- cyd-cyberwatch: offline-first smartwatch-style firmware for ESP32 CYD.
- Opentools: browser-based productivity and developer utilities.
- forgecode: zero-dependency Python coding-agent CLI.
- study-tracker: native Android home-screen study widget.
- line-liqudglass-android: standalone Android translucent dock UI concept.
- aolon-glass-: Android frosted-glass companion prototype; no watch upload protocol claimed.
- sway-dots: personal Sway / Foot Linux configuration.

## Implementation
- Static Vite + TypeScript + Three.js.
- GitHub Pages root base path / for beluuwuleo1/beluuwuleo1.
- Output folder dist/.
- Project cards link to real repositories. The mini UI art is illustrative, not product screenshots.
- Interactive 5-step project journey, accessible FAQ, floating menu, responsive layout, reduced-motion handling and decorative Three.js closing scene.

## Contact links
- Contact section includes minimal icon links for Roblox and TikTok using the user's supplied profile URLs, plus the GitHub profile at https://github.com/beluuwuleo1.
- Social links are external, open in a new tab, and use compact responsive cards with accessible labels.

## Deployment
- GitHub Actions builds npm install then npm run build and deploys dist/.
- GitHub Settings → Pages → Source should be GitHub Actions.
- Target: https://beluuwuleo1.github.io/

## Checks / limitations
- Build has not yet been run in a local Node runtime during this remote update.
- 3D is decorative and hides if WebGL initialization fails.
- Google Fonts requires internet; system font fallbacks remain.
- No backend, contact form, fake contact details or invented career history.

## Next tasks
1. Check GitHub Actions build and deployment.
2. Test mobile and desktop layout, especially floating menu and 3D scene.
3. Replace illustrative project mockups with real screenshots if the user wants.
4. Keep this file updated after meaningful changes.