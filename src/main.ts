import * as THREE from 'three';
import './style.css';

const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const steps = [
  ['Get curious','It starts with a question, a problem I notice, or something I want to understand better.','✳','tiny idea<br/>big curiosity'],
  ['Look it up','I explore how similar things work, check what is possible, and figure out what I need to learn.','⌕','read, search<br/>understand'],
  ['Make a first version','I start small and turn the idea into something I can actually run, touch, or test.','▱','make it<br/>real'],
  ['Test and fix','I try it on real devices, spot what feels wrong, and work through the bugs one by one.','✓','test it<br/>again'],
  ['Share and improve','I put the project on GitHub, write down what works, and keep a list of what I want to improve next.','↗','share the<br/>progress']
];
let stepIndex = 0;
const stepTabs = [...document.querySelectorAll<HTMLButtonElement>('.step-tabs button')];
const stepTitle = document.querySelector<HTMLElement>('#step-title');
const stepText = document.querySelector<HTMLElement>('#step-text');
const stepCount = document.querySelector<HTMLElement>('#step-count');
function showStep(index: number) {
  stepIndex = Math.max(0, Math.min(steps.length - 1, index));
  const step = steps[stepIndex];
  if (stepTitle) stepTitle.textContent = step[0];
  if (stepText) stepText.textContent = step[1];
  if (stepCount) stepCount.textContent = 'STEP 0' + (stepIndex + 1) + ' / 05';
  const symbol = document.querySelector<HTMLElement>('.step-symbol');
  const note = document.querySelector<HTMLElement>('.step-note');
  if (symbol) symbol.textContent = step[2];
  if (note) note.innerHTML = step[3];
  stepTabs.forEach((tab, i) => {
    tab.classList.toggle('active', i === stepIndex);
    tab.setAttribute('aria-selected', String(i === stepIndex));
  });
  const prev = document.querySelector<HTMLButtonElement>('#step-prev');
  const next = document.querySelector<HTMLButtonElement>('#step-next');
  if (prev) prev.disabled = stepIndex === 0;
  if (next) next.disabled = stepIndex === steps.length - 1;
}
stepTabs.forEach((tab) => tab.addEventListener('click', () => showStep(Number(tab.dataset.step))));
document.querySelector('#step-prev')?.addEventListener('click', () => showStep(stepIndex - 1));
document.querySelector('#step-next')?.addEventListener('click', () => showStep(stepIndex + 1));

const menu = document.querySelector<HTMLElement>('.floating-menu');
const toggle = document.querySelector<HTMLButtonElement>('#menu-toggle');
toggle?.addEventListener('click', () => {
  const open = menu?.classList.toggle('open') ?? false;
  toggle.setAttribute('aria-expanded', String(open));
});
document.querySelectorAll<HTMLAnchorElement>('.menu-links a').forEach((link) => link.addEventListener('click', () => {
  menu?.classList.remove('open');
  toggle?.setAttribute('aria-expanded', 'false');
}));
document.addEventListener('click', (event) => {
  if (menu && !menu.contains(event.target as Node)) {
    menu.classList.remove('open');
    toggle?.setAttribute('aria-expanded', 'false');
  }
});

// Floating 3D project-card sculpture in the dark closing section.
const canvas = document.querySelector<HTMLCanvasElement>('#scene');
if (canvas) {
  try {
    const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'low-power' });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 100);
    camera.position.z = 8;
    scene.add(new THREE.AmbientLight(0xffffff, 1.8));
    const key = new THREE.DirectionalLight(0xded9ef, 3);
    key.position.set(3, 5, 5);
    scene.add(key);
    const glow = new THREE.PointLight(0x9b95bd, 18, 15);
    glow.position.set(-3, 1, 3);
    scene.add(glow);
    const group = new THREE.Group();
    scene.add(group);
    const palette = [0xe8e7f0, 0xddebe1, 0xe9e2ed, 0xd9e2eb, 0xf0ece5, 0xd8e7df];
    const cards: THREE.Mesh[] = [];
    for (let i = 0; i < 6; i++) {
      const card = new THREE.Mesh(
        new THREE.BoxGeometry(1.45, 1.02, 0.05),
        new THREE.MeshStandardMaterial({ color: palette[i], roughness: 0.48, metalness: 0.08 })
      );
      const angle = i / 6 * Math.PI * 2;
      card.position.set(Math.cos(angle) * 2.4, Math.sin(angle) * 0.65, -0.4 + Math.sin(angle * 2) * 0.3);
      card.rotation.set(Math.sin(angle) * 0.2, angle * 0.3, -Math.sin(angle) * 0.2);
      group.add(card);
      cards.push(card);
      const inset = new THREE.Mesh(new THREE.BoxGeometry(1.18, 0.73, 0.012), new THREE.MeshStandardMaterial({ color: i % 2 ? 0x282731 : 0xfaf9fc }));
      inset.position.z = 0.04;
      card.add(inset);
      const accent = new THREE.Mesh(new THREE.SphereGeometry(0.12, 12, 10), new THREE.MeshStandardMaterial({ color: i % 2 ? 0xa9cdb7 : 0xb9b3d0 }));
      accent.position.set(-0.32, 0.12, 0.05);
      card.add(accent);
      const line = new THREE.Mesh(new THREE.BoxGeometry(0.65, 0.035, 0.01), new THREE.MeshStandardMaterial({ color: i % 2 ? 0xbab6ce : 0xaaa7ba }));
      line.position.set(-0.1, -0.25, 0.05);
      card.add(line);
    }
    const center = new THREE.Mesh(new THREE.TorusKnotGeometry(0.55, 0.15, 90, 12, 2, 3), new THREE.MeshPhysicalMaterial({ color: 0xc9c5d9, metalness: 0.48, roughness: 0.22, clearcoat: 0.8 }));
    group.add(center);
    let px = 0, py = 0, tx = 0, ty = 0, frame = 0;
    const onPointer = (event: PointerEvent) => {
      const rect = canvas.getBoundingClientRect();
      tx = ((event.clientX - rect.left) / Math.max(rect.width, 1) - 0.5) * 0.35;
      ty = ((event.clientY - rect.top) / Math.max(rect.height, 1) - 0.5) * 0.25;
    };
    canvas.addEventListener('pointermove', onPointer, { passive: true });
    const resize = () => {
      const w = canvas.clientWidth || 1, h = canvas.clientHeight || 1;
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      camera.position.z = w < 600 ? 10 : 8;
      camera.updateProjectionMatrix();
    };
    const resizeObserver = new ResizeObserver(resize);
    resizeObserver.observe(canvas);
    resize();
    const render = () => {
      frame = requestAnimationFrame(render);
      if (!reducedMotion) {
        px += (tx - px) * 0.035;
        py += (ty - py) * 0.035;
        group.rotation.y += 0.0018;
        group.rotation.x += (py - group.rotation.x) * 0.018;
        group.rotation.z += (px - group.rotation.z) * 0.018;
        center.rotation.x += 0.003;
        center.rotation.y += 0.004;
        cards.forEach((card, i) => { card.position.y += Math.sin(Date.now() * 0.0007 + i) * 0.0007; });
      }
      renderer.render(scene, camera);
    };
    render();
    window.addEventListener('pagehide', () => {
      cancelAnimationFrame(frame);
      resizeObserver.disconnect();
      canvas.removeEventListener('pointermove', onPointer);
      renderer.dispose();
    }, { once: true });
  } catch (error) {
    console.warn('3D scene unavailable; the rest of the page still works.', error);
    canvas.style.display = 'none';
  }
}

if ('IntersectionObserver' in window && !reducedMotion) {
  const observer = new IntersectionObserver((entries, current) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('shown');
        current.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });
  document.querySelectorAll<HTMLElement>('.project, .interest-grid article, .repo-list>a, .step-card').forEach((item) => {
    item.classList.add('reveal');
    observer.observe(item);
  });
}