import * as THREE from "three";

const particleFragmentShader = `
  varying vec3 vColor;
  uniform float opacity;
  uniform float glow;
  uniform float sizeScale;
  uniform float maxSize;
  void main() {
    vec2 uv = gl_PointCoord - vec2(0.5);
    float dist = length(uv);
    if (dist > 0.5) discard;
    float core = smoothstep(0.48, 0.08, dist);
    float halo = smoothstep(0.5, 0.12, dist) * glow;
    gl_FragColor = vec4(vColor * (0.9 + halo * 0.35), (core * 0.9 + halo * 0.28) * opacity);
  }
`;

const particleVertexShaderHalo = `
  attribute float size;
  attribute vec3 color;
  uniform float sizeScale;
  uniform float maxSize;
  varying vec3 vColor;
  void main() {
    vColor = color;
    vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
    gl_PointSize = clamp(size * sizeScale * (36.0 / max(-mvPosition.z, 0.35)), 1.0, maxSize);
    gl_Position = projectionMatrix * mvPosition;
  }
`;

export function createParticleCloud(positions, colors, sizes, options = {}) {
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(flatten(positions), 3));
  geometry.setAttribute("color", new THREE.Float32BufferAttribute(flatten(colors), 3));
  geometry.setAttribute("size", new THREE.Float32BufferAttribute(sizes, 1));

  const material = new THREE.ShaderMaterial({
    uniforms: {
      opacity: { value: options.opacity ?? 0.92 },
      glow: { value: options.glow ?? 0.55 },
      sizeScale: { value: options.sizeScale ?? 1 },
      maxSize: { value: options.maxSize ?? 8 },
    },
    vertexShader: particleVertexShaderHalo,
    fragmentShader: particleFragmentShader,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
  });

  const points = new THREE.Points(geometry, material);
  points.frustumCulled = false;
  return points;
}

export function createLineSegments(points, color, opacity = 0.7) {
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(flatten(points), 3));
  const material = new THREE.LineBasicMaterial({
    color: new THREE.Color(color[0], color[1], color[2]),
    transparent: true,
    opacity,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
  });
  return new THREE.LineSegments(geometry, material);
}

export function flatten(vectors) {
  const out = new Float32Array(vectors.length * 3);
  for (let i = 0; i < vectors.length; i += 1) {
    out[i * 3] = vectors[i][0];
    out[i * 3 + 1] = vectors[i][1];
    out[i * 3 + 2] = vectors[i][2];
  }
  return out;
}

export function disposeObject(object) {
  if (!object) return;
  object.traverse((child) => {
    if (child.geometry) child.geometry.dispose();
    if (child.material) {
      if (Array.isArray(child.material)) {
        child.material.forEach((material) => material.dispose());
      } else {
        child.material.dispose();
      }
    }
  });
}
