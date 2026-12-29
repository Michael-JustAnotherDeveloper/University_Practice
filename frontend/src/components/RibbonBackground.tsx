import { useEffect, useRef } from 'react';
import { useReducedMotion } from '../hooks/useReducedMotion';

const vertexShaderSource = `
  attribute vec2 a_position;

  void main() {
    gl_Position = vec4(a_position, 0.0, 1.0);
  }
`;

const fragmentShaderSource = `
  precision highp float;

  uniform vec2 u_resolution;
  uniform float u_time;

  float ribbon(vec2 uv, float phase, float offset) {
    float centre = offset
      + 0.16 * sin(uv.x * 5.0 + u_time * 0.32 + phase)
      + 0.065 * sin(uv.x * 11.0 - u_time * 0.21 + phase * 1.7);
    return 1.0 - smoothstep(0.0, 0.115, abs(uv.y - centre));
  }

  void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution.xy;
    float indigo = ribbon(uv, 0.0, 0.46);
    float violet = ribbon(uv, 2.1, 0.54);
    float cyan = ribbon(uv, 4.2, 0.50);

    vec3 light = indigo * vec3(0.388, 0.400, 0.945)
      + violet * vec3(0.545, 0.361, 0.965)
      + cyan * vec3(0.133, 0.827, 0.933);
    float centreGlow = (1.0 - smoothstep(0.0, 0.65, distance(uv, vec2(0.5))))
      * 0.035;
    light += centreGlow * vec3(0.388, 0.400, 0.945);

    float alpha = clamp(max(max(light.r, light.g), light.b), 0.0, 0.96);
    gl_FragColor = vec4(clamp(light, 0.0, 1.0), alpha);
  }
`;

function createShader(
  gl: WebGLRenderingContext,
  type: number,
  source: string,
): WebGLShader {
  const shader = gl.createShader(type);
  if (!shader) throw new Error('Не удалось создать WebGL-шейдер');
  gl.shaderSource(shader, source);
  gl.compileShader(shader);

  if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
    gl.deleteShader(shader);
    throw new Error('Не удалось скомпилировать WebGL-шейдер');
  }

  return shader;
}

export function RibbonBackground() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const reducedMotion = useReducedMotion();

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const gl = canvas.getContext('webgl', {
      alpha: true,
      antialias: false,
      powerPreference: 'low-power',
    });
    let draw: (time: number) => void;
    let cleanUpRenderer = () => {};

    if (gl) {
      const vertexShader = createShader(gl, gl.VERTEX_SHADER, vertexShaderSource);
      const fragmentShader = createShader(gl, gl.FRAGMENT_SHADER, fragmentShaderSource);
      const program = gl.createProgram();
      if (!program) throw new Error('Не удалось создать WebGL-программу');
      gl.attachShader(program, vertexShader);
      gl.attachShader(program, fragmentShader);
      gl.linkProgram(program);

      if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
        throw new Error('Не удалось связать WebGL-программу');
      }

      const buffer = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
      gl.bufferData(
        gl.ARRAY_BUFFER,
        new Float32Array([-1, -1, 1, -1, -1, 1, -1, 1, 1, -1, 1, 1]),
        gl.STATIC_DRAW,
      );
      const position = gl.getAttribLocation(program, 'a_position');
      const resolution = gl.getUniformLocation(program, 'u_resolution');
      const time = gl.getUniformLocation(program, 'u_time');
      gl.useProgram(program);
      gl.enableVertexAttribArray(position);
      gl.vertexAttribPointer(position, 2, gl.FLOAT, false, 0, 0);
      canvas.dataset.renderer = 'webgl';

      draw = (elapsed) => {
        gl.viewport(0, 0, canvas.width, canvas.height);
        gl.clearColor(0, 0, 0, 0);
        gl.clear(gl.COLOR_BUFFER_BIT);
        gl.useProgram(program);
        gl.uniform2f(resolution, canvas.width, canvas.height);
        gl.uniform1f(time, elapsed);
        gl.drawArrays(gl.TRIANGLES, 0, 6);
      };
      cleanUpRenderer = () => {
        gl.deleteBuffer(buffer);
        gl.deleteProgram(program);
        gl.deleteShader(vertexShader);
        gl.deleteShader(fragmentShader);
      };
    } else {
      const context = canvas.getContext('2d');
      if (!context) return;
      canvas.dataset.renderer = 'canvas-2d';
      const colours = ['#6366F1', '#8B5CF6', '#22D3EE'];

      draw = (elapsed) => {
        const { width, height } = canvas;
        context.clearRect(0, 0, width, height);
        context.globalCompositeOperation = 'lighter';
        context.lineCap = 'round';
        context.lineWidth = Math.max(24, height * 0.075);

        colours.forEach((colour, index) => {
          const phase = index * 2.1;
          const offset = height * (0.46 + (index === 1 ? 0.08 : index === 2 ? 0.04 : 0));
          context.strokeStyle = colour;
          context.globalAlpha = 0.68;
          context.beginPath();

          for (let step = 0; step <= 120; step += 1) {
            const progress = step / 120;
            const x = progress * width;
            const y = offset
              + height * 0.16 * Math.sin(progress * 5 + elapsed * 0.32 + phase)
              + height * 0.065 * Math.sin(progress * 11 - elapsed * 0.21 + phase * 1.7);
            if (step === 0) context.moveTo(x, y);
            else context.lineTo(x, y);
          }

          context.stroke();
        });

        context.globalAlpha = 1;
        context.globalCompositeOperation = 'source-over';
      };
    }

    let frameId: number | null = null;
    let intersecting = true;
    let elapsed = 0;
    let previousFrame = 0;

    const resize = () => {
      const bounds = canvas.getBoundingClientRect();
      const pixelRatio = Math.min(window.devicePixelRatio || 1, 2);
      const width = Math.max(1, Math.round(bounds.width * pixelRatio));
      const height = Math.max(1, Math.round(bounds.height * pixelRatio));
      if (canvas.width !== width || canvas.height !== height) {
        canvas.width = width;
        canvas.height = height;
      }
      draw(elapsed);
    };

    const animate = (now: number) => {
      frameId = null;
      if (!intersecting || document.hidden || reducedMotion) return;
      if (previousFrame) elapsed += Math.min(now - previousFrame, 64) / 1000;
      previousFrame = now;
      draw(elapsed);
      frameId = window.requestAnimationFrame(animate);
    };

    const syncAnimation = () => {
      const shouldAnimate = intersecting && !document.hidden && !reducedMotion;
      if (shouldAnimate && frameId === null) {
        previousFrame = 0;
        frameId = window.requestAnimationFrame(animate);
      } else if (!shouldAnimate && frameId !== null) {
        window.cancelAnimationFrame(frameId);
        frameId = null;
        previousFrame = 0;
      }
      if (reducedMotion) {
        elapsed = 0;
        draw(0);
      }
    };

    const intersectionObserver = new IntersectionObserver(([entry]) => {
      intersecting = entry.isIntersecting;
      syncAnimation();
    });
    const resizeObserver = new ResizeObserver(resize);
    intersectionObserver.observe(canvas);
    resizeObserver.observe(canvas);
    document.addEventListener('visibilitychange', syncAnimation);
    resize();
    syncAnimation();

    return () => {
      if (frameId !== null) window.cancelAnimationFrame(frameId);
      intersectionObserver.disconnect();
      resizeObserver.disconnect();
      document.removeEventListener('visibilitychange', syncAnimation);
      cleanUpRenderer();
    };
  }, [reducedMotion]);

  return <canvas ref={canvasRef} className="ribbon-background" aria-hidden="true" />;
}
