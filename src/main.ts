import * as THREE from 'three';
import './style.css';

const canvas = document.querySelector<HTMLCanvasElement>('#scene');
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

if (canvas) {
  try {
    const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'low-power' });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.6));
    renderer.setSize(canvas.clientWidth || 600, canvas.clientHeight || 600, false);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.12;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(34, 1, 0.1, 100);
    camera.position.set(0, 0, 8.4);

    scene.add(new THREE.AmbientLight(0xffffff, 1.25));
    const key = new THREE.DirectionalLight(0xd7f5e8, 3.2);
    key.position.set(4, 5, 6);
    scene.add(key);
    const rim = new THREE.PointLight(0x80bba6, 18, 18);
    rim.position.set(-4, -2, 3);
    scene.add(rim);
    const warm = new THREE.PointLight(0xe3b88e, 12, 16);
    warm.position.set(3, -3, -3);
    scene.add(warm);

    const sculpture = new THREE.Group();
    scene.add(sculpture);

    const knotGeometry = new THREE.TorusKnotGeometry(1.05, 0.31, 180, 24, 2, 3);
    const metal = new THREE.MeshPhysicalMaterial({
      color: 0xb8c8c0,
      metalness: 0.82,
      roughness: 0.22,
      clearcoat: 0.9,
      clearcoatRoughness: 0.14,
    });
    const knot = new THREE.Mesh(knotGeometry, metal);
    sculpture.add(knot);

    const inner = new THREE.Mesh(
      new THREE.IcosahedronGeometry(0.58, 2),
      new THREE.MeshPhysicalMaterial({ color: 0x789c8e, metalness: 0.55, roughness: 0.18, transmission: 0.18, thickness: 0.8 })
    );
    sculpture.add(inner);

    const ringMaterial = new THREE.MeshStandardMaterial({ color: 0xd6e7df, metalness: 0.75, roughness: 0.25 });
    const ringA = new THREE.Mesh(new THREE.TorusGeometry(1.8, 0.018, 8, 140), ringMaterial);
    ringA.rotation.set(1.05, 0.3, 0.25);
    sculpture.add(ringA);
    const ringB = new THREE.Mesh(new THREE.TorusGeometry(2.12, 0.009, 6, 140), new THREE.MeshStandardMaterial({ color: 0x9b8065, metalness: 0.8, roughness: 0.32 }));
    ringB.rotation.set(0.25, 1.1, 0.8);
    sculpture.add(ringB);

    const beadGeometry = new THREE.SphereGeometry(0.065, 16, 12);
    const beadMaterial = new THREE.MeshStandardMaterial({ color: 0xd6b68e, metalness: 0.65, roughness: 0.2 });
    const beads = new THREE.Group();
    for (let i = 0; i < 12; i++) {
      const bead = new THREE.Mesh(beadGeometry, beadMaterial);
      const angle = (i / 12) * Math.PI * 2;
      bead.position.set(Math.cos(angle) * 2.12, Math.sin(angle) * 0.72, Math.sin(angle) * 1.15);
      beads.add(bead);
    }
    sculpture.add(beads);

    const dustGeometry = new THREE.BufferGeometry();
    const dustPositions = new Float32Array(240 * 3);
    for (let i = 0; i < 240; i++) {
      dustPositions[i * 3] = (Math.random() - 0.5) * 9;
      dustPositions[i * 3 + 1] = (Math.random() - 0.5) * 7;
      dustPositions[i * 3 + 2] = (Math.random() - 0.5) * 5 - 1;
    }
    dustGeometry.setAttribute('position', new THREE.BufferAttribute(dustPositions, 3));
    const dust = new THREE.Points(dustGeometry, new THREE.PointsMaterial({ color: 0xa9c4b8, size: 0.018, transparent: true, opacity: 0.62 }));
    scene.add(dust);

    let pointerX = 0;
    let pointerY = 0;
    let targetX = 0;
    let targetY = 0;
    let frame = 0;
    const onPointer = (event: PointerEvent) => {
      const rect = canvas.getBoundingClientRect();
      targetX = ((event.clientX - rect.left) / rect.width - 0.5) * 0.65;
      targetY = ((event.clientY - rect.top) / rect.height - 0.5) * 0.5;
    };
    canvas.addEventListener('pointermove', onPointer, { passive: true });

    const resize = () => {
      const width = canvas.clientWidth || 1;
      const height = canvas.clientHeight || 1;
      renderer.setSize(width, height, false);
      camera.aspect = width / height;
      camera.position.z = width < 520 ? 9.8 : 8.4;
      camera.updateProjectionMatrix();
    };
    const observer = new ResizeObserver(resize);
    observer.observe(canvas);
    resize();

    const render = () => {
      frame = requestAnimationFrame(render);
      if (!reduceMotion) {
        pointerX += (targetX - pointerX) * 0.035;
        pointerY += (targetY - pointerY) * 0.035;
        sculpture.rotation.y += 0.0026;
        sculpture.rotation.x += (pointerY * 0.28 - sculpture.rotation.x) * 0.018;
        sculpture.rotation.z += (pointerX * 0.22 - sculpture.rotation.z) * 0.018;
        ringA.rotation.z += 0.0008;
        ringB.rotation.x -= 0.00065;
        dust.rotation.y += 0.00018;
      }
      renderer.render(scene, camera);
    };
    render();

    window.addEventListener('pagehide', () => {
      cancelAnimationFrame(frame);
      observer.disconnect();
      canvas.removeEventListener('pointermove', onPointer);
      renderer.dispose();
      knotGeometry.dispose();
      metal.dispose();
    }, { once: true });
  } catch (error) {
    console.warn('3D scene unavailable; showing the CSS fallback.', error);
    canvas.classList.add('scene-failed');
  }
}

const revealTargets = document.querySelectorAll<HTMLElement>('.project-card, .process-grid article, .about-left, .about-right, .toolkit-list > div');
if ('IntersectionObserver' in window && !reduceMotion) {
  const revealObserver = new IntersectionObserver((entries, observer) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });
  revealTargets.forEach((item) => {
    item.classList.add('will-reveal');
    revealObserver.observe(item);
  });
} else {
  revealTargets.forEach((item) => item.classList.add('is-visible'));
}

const nav = document.querySelector<HTMLElement>('.topbar');
let lastScroll = 0;
window.addEventListener('scroll', () => {
  const current = window.scrollY;
  nav?.classList.toggle('is-scrolled', current > 24);
  lastScroll = current;
}, { passive: true });
