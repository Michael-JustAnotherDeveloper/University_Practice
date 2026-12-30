import { useEffect, useRef, useState } from 'react';
import { Mesh, Program, Renderer, Triangle } from 'ogl';
import { useReducedMotion } from '../../hooks/useReducedMotion';

type Vec2 = [number, number];
type Vec3 = [number, number, number];

type Uniforms = {
  iTime: { value: number };
  iResolution: { value: Vec2 };
  rayPos: { value: Vec2 };
  rayDir: { value: Vec2 };
  raysColor: { value: Vec3 };
  raysSpeed: { value: number };
  lightSpread: { value: number };
  rayLength: { value: number };
  pulsating: { value: number };
  fadeDistance: { value: number };
  saturation: { value: number };
  mousePos: { value: Vec2 };
  mouseInfluence: { value: number };
  noiseAmount: { value: number };
  distortion: { value: number };
};

const vertexShader = `
  attribute vec2 position;
  varying vec2 vUv;
  void main() {
    vUv = position * 0.5 + 0.5;
    gl_Position = vec4(position, 0.0, 1.0);
  }
`;

const fragmentShader = `
  precision highp float;
  uniform float iTime;
  uniform vec2 iResolution;
  uniform vec2 rayPos;
  uniform vec2 rayDir;
  uniform vec3 raysColor;
  uniform float raysSpeed;
  uniform float lightSpread;
  uniform float rayLength;
  uniform float pulsating;
  uniform float fadeDistance;
  uniform float saturation;
  uniform vec2 mousePos;
  uniform float mouseInfluence;
  uniform float noiseAmount;
  uniform float distortion;
  varying vec2 vUv;

  float noise(vec2 st) {
    return fract(sin(dot(st.xy, vec2(12.9898, 78.233))) * 43758.5453123);
  }

  float rayStrength(vec2 raySource, vec2 rayRefDirection, vec2 coord,
                    float seedA, float seedB, float speed) {
    vec2 sourceToCoord = coord - raySource;
    vec2 dirNorm = normalize(sourceToCoord);
    float cosAngle = dot(dirNorm, rayRefDirection);
    float d = distortion * sin(iTime * 1.5 + length(sourceToCoord) * 0.005);
    float distortedAngle = cosAngle + d;
    float spreadFactor = pow(max(distortedAngle, 0.0), 1.0 / max(lightSpread, 0.001));
    float distance = length(sourceToCoord);
    float maxDistance = max(iResolution.x, iResolution.y) * rayLength;
    float lengthFalloff = clamp((maxDistance - distance) / maxDistance, 0.0, 1.0);
    float fadeFactor = fadeDistance * max(iResolution.x, iResolution.y);
    float fadeFalloff = clamp((fadeFactor - distance) / fadeFactor, 0.0, 1.0);
    float pulse = pulsating > 0.5 ? (0.85 + 0.15 * sin(iTime * speed * 4.0)) : 1.0;
    float baseStrength = clamp(
      (0.5 + 0.2 * sin(distortedAngle * seedA + iTime * speed)) +
      (0.3 + 0.2 * cos(-distortedAngle * seedB + iTime * speed * 0.8)),
      0.0, 1.0
    );
    return baseStrength * lengthFalloff * fadeFalloff * spreadFactor * pulse;
  }

  void main() {
    vec2 coord = gl_FragCoord.xy;
    vec2 finalRayDir = normalize(rayDir);
    if (mouseInfluence > 0.0) {
      vec2 mouseScreenPos = mousePos * iResolution.xy;
      vec2 mouseDirection = normalize(mouseScreenPos - rayPos);
      finalRayDir = normalize(mix(finalRayDir, mouseDirection, mouseInfluence));
    }
    float r1 = rayStrength(rayPos, finalRayDir, coord, 45.2, 31.4, 0.8 * raysSpeed);
    float r2 = rayStrength(rayPos, finalRayDir, coord, 28.5, 19.8, 1.2 * raysSpeed);
    float r3 = rayStrength(rayPos, finalRayDir, coord, 12.1, 56.2, 0.5 * raysSpeed);
    float combined = (r1 * 0.4 + r2 * 0.4 + r3 * 0.2);
    combined = pow(combined, 0.7);
    combined *= 1.5;
    vec3 finalColor = raysColor * combined;
    if (noiseAmount > 0.0) {
      float n = noise(coord * 0.01 + iTime * 0.05);
      finalColor *= (1.0 - noiseAmount + noiseAmount * n);
    }
    if (saturation != 1.0) {
      float gray = dot(finalColor, vec3(0.299, 0.587, 0.114));
      finalColor = mix(vec3(gray), finalColor, saturation);
    }
    gl_FragColor = vec4(finalColor, combined);
  }
`;

function hexToRgb(hex: string): Vec3 {
  const match = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
  return match
    ? [parseInt(match[1], 16) / 255, parseInt(match[2], 16) / 255, parseInt(match[3], 16) / 255]
    : [1, 1, 1];
}

const finePointerQuery = '(hover: hover) and (pointer: fine)';

export function LightRays() {
  const containerRef = useRef<HTMLDivElement>(null);
  const reducedMotion = useReducedMotion();
  const [finePointer, setFinePointer] = useState(
    () => window.matchMedia(finePointerQuery).matches,
  );

  useEffect(() => {
    const query = window.matchMedia(finePointerQuery);
    const update = () => setFinePointer(query.matches);
    query.addEventListener('change', update);
    return () => query.removeEventListener('change', update);
  }, []);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    let renderer: Renderer | null = null;
    let frameId: number | null = null;
    let intersecting = true;
    const mouse = { x: 0.5, y: 0.5 };
    const smoothMouse = { x: 0.5, y: 0.5 };
    const followMouse = finePointer && !reducedMotion;

    try {
      renderer = new Renderer({
        dpr: Math.min(window.devicePixelRatio, 2),
        alpha: true,
      });
      const gl = renderer.gl;
      gl.canvas.style.width = '100%';
      gl.canvas.style.height = '100%';
      gl.canvas.style.display = 'block';
      container.replaceChildren(gl.canvas);
      container.dataset.renderer = 'webgl';

      const uniforms: Uniforms = {
        iTime: { value: 0 },
        iResolution: { value: [1, 1] },
        rayPos: { value: [0, 0] },
        rayDir: { value: [0, 1] },
        raysColor: { value: hexToRgb('#6366F1') },
        raysSpeed: { value: 1.5 },
        lightSpread: { value: 1.2 },
        rayLength: { value: 1.8 },
        pulsating: { value: 0 },
        fadeDistance: { value: 1 },
        saturation: { value: 1 },
        mousePos: { value: [0.5, 0.5] },
        mouseInfluence: { value: followMouse ? 0.3 : 0 },
        noiseAmount: { value: 0.03 },
        distortion: { value: 0.08 },
      };
      const geometry = new Triangle(gl);
      const program = new Program(gl, {
        vertex: vertexShader,
        fragment: fragmentShader,
        uniforms,
        transparent: true,
      });
      const mesh = new Mesh(gl, { geometry, program });

      const updatePlacement = () => {
        const width = container.clientWidth;
        const height = container.clientHeight;
        renderer?.setSize(width, height);
        const dpr = renderer?.dpr ?? 1;
        const renderWidth = width * dpr;
        const renderHeight = height * dpr;
        uniforms.iResolution.value = [renderWidth, renderHeight];
        uniforms.rayPos.value = [0.5 * renderWidth, -0.2 * renderHeight];
        uniforms.rayDir.value = [0, 1];
        renderer?.render({ scene: mesh });
      };

      const animate = (time: number) => {
        frameId = null;
        if (!renderer || !intersecting || document.hidden || reducedMotion) return;
        uniforms.iTime.value = time * 0.001;
        if (followMouse) {
          smoothMouse.x = smoothMouse.x * 0.95 + mouse.x * 0.05;
          smoothMouse.y = smoothMouse.y * 0.95 + mouse.y * 0.05;
          uniforms.mousePos.value = [smoothMouse.x, 1 - smoothMouse.y];
        }
        renderer.render({ scene: mesh });
        frameId = window.requestAnimationFrame(animate);
      };

      const syncAnimation = () => {
        const shouldAnimate = intersecting && !document.hidden && !reducedMotion;
        if (shouldAnimate && frameId === null) {
          frameId = window.requestAnimationFrame(animate);
        } else if (!shouldAnimate && frameId !== null) {
          window.cancelAnimationFrame(frameId);
          frameId = null;
        }
        if (reducedMotion) {
          uniforms.iTime.value = 0;
          renderer?.render({ scene: mesh });
        }
      };

      const handleMouseMove = (event: MouseEvent) => {
        const bounds = container.getBoundingClientRect();
        if (!bounds.width || !bounds.height) return;
        mouse.x = (event.clientX - bounds.left) / bounds.width;
        mouse.y = (event.clientY - bounds.top) / bounds.height;
      };

      const intersectionObserver = new IntersectionObserver(([entry]) => {
        intersecting = entry.isIntersecting;
        syncAnimation();
      }, { threshold: 0.1 });
      const resizeObserver = new ResizeObserver(updatePlacement);
      intersectionObserver.observe(container);
      resizeObserver.observe(container);
      document.addEventListener('visibilitychange', syncAnimation);
      if (followMouse) window.addEventListener('mousemove', handleMouseMove);
      updatePlacement();
      syncAnimation();

      return () => {
        if (frameId !== null) window.cancelAnimationFrame(frameId);
        intersectionObserver.disconnect();
        resizeObserver.disconnect();
        document.removeEventListener('visibilitychange', syncAnimation);
        window.removeEventListener('mousemove', handleMouseMove);
        gl.canvas.remove();
        renderer = null;
      };
    } catch {
      container.replaceChildren();
      container.dataset.renderer = 'fallback';
      if (frameId !== null) window.cancelAnimationFrame(frameId);
      renderer = null;
    }
  }, [finePointer, reducedMotion]);

  return <div ref={containerRef} className="light-rays" aria-hidden="true" />;
}
