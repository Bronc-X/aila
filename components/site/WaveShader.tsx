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
  uniform float u_dark;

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

  float line(vec2 p, float phase, float offset, float thickness) {
    float x = p.x * 0.72;
    float wave = sin(x + u_time * 0.45 + phase) * 0.16;
    wave += sin(x * 2.3 + u_time * 0.32 + phase * 1.7) * 0.055;
    wave += (noise(vec2(p.x * 0.45 + u_time * 0.12, phase)) - 0.5) * 0.045;
    wave += (p.x * 0.5) * (p.x * 0.5) * 0.02;
    wave += offset;

    float distanceToLine = abs(p.y - wave);
    float width = thickness * (0.65 + 0.35 * sin(x * 0.6 + u_time * 0.2 + phase));
    return 1.0 - smoothstep(width * 0.45, width * 1.5, distanceToLine);
  }

  vec3 palette(float value) {
    float position = 2.0 * abs(fract(value * 0.5) - 0.5);
    float segment = position * 4.0;
    float index = floor(segment);
    float amount = segment - index;
    amount = amount * amount * (3.0 - 2.0 * amount);

    vec3 c0 = vec3(0.06, 0.03, 0.025);
    vec3 c1 = vec3(0.78, 0.18, 0.025);
    vec3 c2 = vec3(0.93, 0.55, 0.12);
    vec3 c3 = vec3(0.05, 0.48, 0.34);
    vec3 c4 = vec3(0.12, 0.28, 0.38);

    if (index < 0.5) return mix(c0, c1, amount);
    if (index < 1.5) return mix(c1, c2, amount);
    if (index < 2.5) return mix(c2, c3, amount);
    return mix(c3, c4, amount);
  }

  void main() {
    vec2 p = v_uv;
    p.x *= u_resolution.x / u_resolution.y;

    float density = 0.0;
    float weightedColor = 0.0;

    for (int i = 0; i < 5; i++) {
      float index = float(i);
      float layer = line(
        p,
        index * 1.61803,
        (index - 2.0) * 0.055,
        mix(0.11, 0.045, index / 4.0)
      );
      density += layer;
      weightedColor += layer * (0.2 + p.x * 0.06 + index * 0.035);
    }

    float alpha = 1.0 - exp(-density * 3.2);
    float colorKey = density > 0.001 ? weightedColor / density : 0.2;
    vec3 ribbon = palette(colorKey);
    ribbon = mix(ribbon, vec3(1.0), smoothstep(1.0, 2.0, density) * 0.24);
    ribbon += palette(colorKey + 0.2) * smoothstep(0.3, 1.0, density) * 0.12;

    vec3 background = mix(vec3(0.98, 0.97, 0.93), vec3(0.02, 0.06, 0.055), u_dark);
    vec3 color = mix(background, ribbon, alpha);
    gl_FragColor = vec4(color, 1.0);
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

type WaveShaderProps = {
  className?: string;
  dark?: boolean;
};

export default function WaveShader({
  className = "",
  dark = false,
}: WaveShaderProps) {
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
    const buffer = gl.createBuffer();
    if (!program || !buffer) {
      if (program) gl.deleteProgram(program);
      if (buffer) gl.deleteBuffer(buffer);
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
    const darkLocation = gl.getUniformLocation(program, "u_dark");
    const reducedMotion = window.matchMedia(
      "(prefers-reduced-motion: reduce)",
    ).matches;
    const dpr = Math.min(window.devicePixelRatio || 1, 1.2);
    let raf = 0;
    let resizeRaf = 0;
    let visible = true;
    let lastWidth = 0;
    let lastHeight = 0;
    const startTime = performance.now();
    let lastFrame = startTime;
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

      gl.useProgram(program);
      gl.uniform1f(timeLocation, reducedMotion ? 0 : (time - startTime) * 0.001);
      gl.uniform2f(resolutionLocation, canvas.width, canvas.height);
      gl.uniform1f(darkLocation, dark ? 1 : 0);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    };

    const resize = () => {
      resizeRaf = 0;
      draw(performance.now());
    };

    const queueResize = () => {
      if (!resizeRaf) resizeRaf = requestAnimationFrame(resize);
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
        raf = requestAnimationFrame(loop);
      }
    };

    draw(performance.now());
    observer.observe(host);
    window.addEventListener("resize", queueResize, { passive: true });
    document.addEventListener("visibilitychange", onVisibilityChange);

    if (!reducedMotion) {
      raf = requestAnimationFrame(loop);
    }

    return () => {
      cancelAnimationFrame(raf);
      cancelAnimationFrame(resizeRaf);
      observer.disconnect();
      window.removeEventListener("resize", queueResize);
      document.removeEventListener("visibilitychange", onVisibilityChange);
      gl.deleteBuffer(buffer);
      gl.deleteProgram(program);
      gl.getExtension("WEBGL_lose_context")?.loseContext();
      canvas.remove();
    };
  }, [dark]);

  return (
    <div
      ref={hostRef}
      className={className}
      aria-hidden="true"
      data-wave-shader
    />
  );
}
