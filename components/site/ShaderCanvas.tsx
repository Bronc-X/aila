"use client";

import { useEffect, useRef } from "react";

const VERTEX_SHADER = `
  attribute vec2 a_position;
  varying vec2 v_uv;

  void main() {
    v_uv = a_position;
    gl_Position = vec4(a_position, 0.0, 1.0);
  }
`;

const FRAGMENT_SHADER = `
  precision mediump float;

  varying vec2 v_uv;
  uniform float u_time;
  uniform vec2 u_resolution;
  uniform vec2 u_pointer;
  uniform float u_pointer_intensity;

  float hash(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
  }

  float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    float a = hash(i);
    float b = hash(i + vec2(1.0, 0.0));
    float c = hash(i + vec2(0.0, 1.0));
    float d = hash(i + vec2(1.0, 1.0));
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
  }

  float layeredNoise(vec2 p) {
    return (noise(p) * 0.5 + noise(p * 2.0) * 0.25) * 1.06667;
  }

  void main() {
    vec2 uv = (v_uv * 0.5 + 0.5) * u_resolution / u_resolution.x;
    vec2 pointer = u_pointer / u_resolution.x;
    vec2 pointer_delta = uv - pointer;
    float pointer_falloff = exp(-length(pointer_delta) * 8.0) * u_pointer_intensity;

    vec2 drift = vec2(
      noise(uv * 6.0 + vec2(u_time * 0.8, 0.0)),
      noise(uv * 6.0 + vec2(0.0, u_time * 1.0))
    ) - 0.5;
    uv = uv * 5.0 + drift * pointer_falloff * 2.4;

    vec2 d1 = vec2(0.18, 0.07) * u_time;
    vec2 d2 = vec2(-0.13, 0.21) * u_time;
    vec2 d3 = vec2(0.09, -0.16) * u_time;

    float a = layeredNoise(uv + d1);
    vec3 color = mix(vec3(0.015, 0.045, 0.05), vec3(0.78, 0.18, 0.025), a * 2.4);

    float b = layeredNoise(uv + a * 2.4 + d2);
    color = mix(color, vec3(0.035, 0.48, 0.34), b * 1.35);

    float c = layeredNoise(uv + b * 3.5 + d3);
    color = mix(color, vec3(0.025, 0.18, 0.30), c);
    color += vec3(0.33, 0.10, 0.015) * pointer_falloff;

    float vignette = smoothstep(1.45, 0.18, length((v_uv) * vec2(0.82, 1.0)));
    color *= mix(0.72, 1.0, vignette);
    gl_FragColor = vec4(color * 1.65, 1.0);
  }
`;

function compileShader(
  gl: WebGLRenderingContext,
  type: number,
  source: string,
): WebGLShader | null {
  const shader = gl.createShader(type);
  if (!shader) return null;

  gl.shaderSource(shader, source);
  gl.compileShader(shader);

  if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
    gl.deleteShader(shader);
    return null;
  }

  return shader;
}

function createProgram(gl: WebGLRenderingContext): WebGLProgram | null {
  const vertex = compileShader(gl, gl.VERTEX_SHADER, VERTEX_SHADER);
  const fragment = compileShader(gl, gl.FRAGMENT_SHADER, FRAGMENT_SHADER);
  if (!vertex || !fragment) {
    if (vertex) gl.deleteShader(vertex);
    if (fragment) gl.deleteShader(fragment);
    return null;
  }

  const program = gl.createProgram();
  if (!program) {
    gl.deleteShader(vertex);
    gl.deleteShader(fragment);
    return null;
  }

  gl.attachShader(program, vertex);
  gl.attachShader(program, fragment);
  gl.linkProgram(program);
  gl.deleteShader(vertex);
  gl.deleteShader(fragment);

  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    gl.deleteProgram(program);
    return null;
  }

  return program;
}

type ShaderCanvasProps = {
  className?: string;
};

export default function ShaderCanvas({
  className = "",
}: ShaderCanvasProps) {
  const hostRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const host = hostRef.current;
    if (!host) return;

    const canvas = document.createElement("canvas");
    canvas.setAttribute("aria-hidden", "true");
    canvas.style.position = "absolute";
    canvas.style.inset = "0";
    canvas.style.width = "100%";
    canvas.style.height = "100%";
    canvas.style.display = "block";
    canvas.style.pointerEvents = "none";
    host.appendChild(canvas);

    const gl = canvas.getContext("webgl", {
      alpha: false,
      antialias: false,
      depth: false,
      stencil: false,
      premultipliedAlpha: false,
      powerPreference: "high-performance",
    });

    if (!gl) {
      canvas.remove();
      return;
    }

    const program = createProgram(gl);
    if (!program) {
      canvas.remove();
      return;
    }

    const buffer = gl.createBuffer();
    if (!buffer) {
      gl.deleteProgram(program);
      canvas.remove();
      return;
    }

    gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
    gl.bufferData(
      gl.ARRAY_BUFFER,
      new Float32Array([-1, -1, 3, -1, -1, 3]),
      gl.STATIC_DRAW,
    );
    gl.useProgram(program);

    const position = gl.getAttribLocation(program, "a_position");
    gl.enableVertexAttribArray(position);
    gl.vertexAttribPointer(position, 2, gl.FLOAT, false, 0, 0);

    const timeLocation = gl.getUniformLocation(program, "u_time");
    const resolutionLocation = gl.getUniformLocation(program, "u_resolution");
    const pointerLocation = gl.getUniformLocation(program, "u_pointer");
    const pointerIntensityLocation = gl.getUniformLocation(
      program,
      "u_pointer_intensity",
    );

    const reducedMotion = window.matchMedia(
      "(prefers-reduced-motion: reduce)",
    ).matches;
    const dpr = Math.min(window.devicePixelRatio || 1, window.innerWidth < 680 ? 1 : 1.35);
    const pointerTarget = [0, 0];
    const pointerCurrent = [0, 0];
    let pointerIntensityTarget = 0;
    let pointerIntensityCurrent = 0;
    let visible = true;
    let raf = 0;
    let resizeRaf = 0;
    let lastWidth = 0;
    let lastHeight = 0;
    let lastTime = performance.now();
    let lastFrame = lastTime;
    const startTime = lastTime;
    const frameDuration = window.innerWidth < 680 ? 1000 / 30 : 1000 / 60;

    const draw = (time: number) => {
      const rect = host.getBoundingClientRect();
      const width = Math.max(1, Math.round(rect.width));
      const height = Math.max(1, Math.round(rect.height));

      if (width !== lastWidth || height !== lastHeight) {
        lastWidth = width;
        lastHeight = height;
        canvas.width = Math.max(1, Math.round(width * dpr));
        canvas.height = Math.max(1, Math.round(height * dpr));
        gl.viewport(0, 0, canvas.width, canvas.height);
      }

      const dt = Math.min(50, Math.max(0, time - lastTime));
      lastTime = time;
      const pointerK = 1 - Math.pow(1 - 0.12, dt / (1000 / 60));
      pointerCurrent[0] += (pointerTarget[0] - pointerCurrent[0]) * pointerK;
      pointerCurrent[1] += (pointerTarget[1] - pointerCurrent[1]) * pointerK;
      const intensityK = 1 - Math.pow(1 - 0.06, dt / (1000 / 60));
      pointerIntensityCurrent +=
        (pointerIntensityTarget - pointerIntensityCurrent) * intensityK;

      gl.useProgram(program);
      gl.uniform1f(timeLocation, reducedMotion ? 0 : (time - startTime) * 0.001);
      gl.uniform2f(resolutionLocation, canvas.width, canvas.height);
      gl.uniform2f(pointerLocation, pointerCurrent[0], pointerCurrent[1]);
      gl.uniform1f(pointerIntensityLocation, pointerIntensityCurrent);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    };

    const resize = () => {
      resizeRaf = 0;
      draw(performance.now());
    };

    const queueResize = () => {
      if (resizeRaf) return;
      resizeRaf = requestAnimationFrame(resize);
    };

    const onPointerMove = (event: PointerEvent) => {
      const rect = canvas.getBoundingClientRect();
      if (
        event.clientX < rect.left ||
        event.clientX > rect.right ||
        event.clientY < rect.top ||
        event.clientY > rect.bottom
      ) {
        pointerIntensityTarget = 0;
        return;
      }

      pointerTarget[0] = (event.clientX - rect.left) * dpr;
      pointerTarget[1] = canvas.height - (event.clientY - rect.top) * dpr;
      pointerIntensityTarget = 1;
    };

    const clearPointer = () => {
      pointerIntensityTarget = 0;
    };

    const loop = (time: number) => {
      raf = requestAnimationFrame(loop);
      if (!visible || document.hidden) {
        cancelAnimationFrame(raf);
        raf = 0;
        return;
      }
      const frameDelta = time - lastFrame;
      if (frameDelta < frameDuration - 1) return;
      lastFrame = time - (frameDelta % frameDuration);
      draw(time);
    };

    const observer = new IntersectionObserver(
      (entries) => {
        visible = entries[0]?.isIntersecting ?? true;
        if (visible && !raf && !reducedMotion) {
          lastTime = performance.now();
          raf = requestAnimationFrame(loop);
        }
      },
      { threshold: 0 },
    );

    const onVisibilityChange = () => {
      if (document.hidden) {
        cancelAnimationFrame(raf);
        raf = 0;
      } else if (visible && !raf && !reducedMotion) {
        lastTime = performance.now();
        raf = requestAnimationFrame(loop);
      }
    };

    draw(performance.now());
    observer.observe(host);
    window.addEventListener("resize", queueResize, { passive: true });
    window.addEventListener("pointermove", onPointerMove, { passive: true });
    window.addEventListener("pointerleave", clearPointer, { passive: true });
    document.addEventListener("visibilitychange", onVisibilityChange);

    if (!reducedMotion) {
      raf = requestAnimationFrame(loop);
    }

    return () => {
      cancelAnimationFrame(raf);
      cancelAnimationFrame(resizeRaf);
      observer.disconnect();
      window.removeEventListener("resize", queueResize);
      window.removeEventListener("pointermove", onPointerMove);
      window.removeEventListener("pointerleave", clearPointer);
      document.removeEventListener("visibilitychange", onVisibilityChange);
      gl.deleteBuffer(buffer);
      gl.deleteProgram(program);
      gl.getExtension("WEBGL_lose_context")?.loseContext();
      canvas.remove();
    };
  }, []);

  return (
    <div
      ref={hostRef}
      className={className}
      aria-hidden="true"
      data-shader-canvas
    />
  );
}
