import * as THREE from "three";
import { createLineSegments, createParticleCloud, flatten } from "./particles.js";

const SPECIES_LOOK = {
  lily: {
    roughness: 0.36,
    transmission: 0.46,
    thickness: 0.16,
    sheen: 0.32,
    sheenRoughness: 0.38,
    clearcoat: 0.1,
    clearcoatRoughness: 0.4,
    ior: 1.36,
  },
  rose: {
    roughness: 0.74,
    transmission: 0.06,
    thickness: 0.34,
    sheen: 0.9,
    sheenRoughness: 0.72,
    clearcoat: 0.03,
    clearcoatRoughness: 0.6,
    ior: 1.4,
  },
  tulip: {
    roughness: 0.26,
    transmission: 0.2,
    thickness: 0.3,
    sheen: 0.22,
    sheenRoughness: 0.32,
    clearcoat: 0.62,
    clearcoatRoughness: 0.18,
    ior: 1.42,
  },
  lavender: {
    roughness: 0.8,
    transmission: 0.03,
    thickness: 0.1,
    sheen: 0.18,
    sheenRoughness: 0.8,
    clearcoat: 0.0,
    clearcoatRoughness: 0.8,
    ior: 1.34,
  },
};

function createPetalMaterial(species) {
  const look = SPECIES_LOOK[species] || SPECIES_LOOK.lily;
  const material = new THREE.MeshPhysicalMaterial({
    vertexColors: true,
    side: THREE.DoubleSide,
    shadowSide: THREE.DoubleSide,
    roughness: look.roughness,
    metalness: 0.0,
    transmission: look.transmission,
    thickness: look.thickness,
    ior: look.ior,
    sheen: look.sheen,
    sheenColor: new THREE.Color(0xffd0ea),
    emissive: new THREE.Color(0x4a0830),
    emissiveIntensity: 0.16,
    sheenRoughness: look.sheenRoughness,
    clearcoat: look.clearcoat,
    clearcoatRoughness: look.clearcoatRoughness,
    transparent: false,
    opacity: 1,
    depthWrite: true,
  });
  material.onBeforeCompile = (shader) => {
    shader.fragmentShader = shader.fragmentShader.replace(
      "#include <color_fragment>",
      `#include <color_fragment>
      if (!gl_FrontFacing) {
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.94, 0.87, 0.84), 0.4);
      }`
    );
  };
  material.customProgramCacheKey = () => `petal-backface-${species}`;
  return material;
}

function createSurfaceMesh(vertices, normals, colors, indices, species) {
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(flatten(vertices), 3));
  geometry.setAttribute("normal", new THREE.Float32BufferAttribute(flatten(normals), 3));
  geometry.setAttribute("color", new THREE.Float32BufferAttribute(flatten(colors), 3));
  geometry.setIndex(indices);
  const mesh = new THREE.Mesh(geometry, createPetalMaterial(species));
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function createSolidMesh(vertices, colors, indices, roughness = 0.72) {
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(flatten(vertices), 3));
  geometry.setAttribute("color", new THREE.Float32BufferAttribute(flatten(colors), 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  const material = new THREE.MeshStandardMaterial({
    vertexColors: true,
    side: THREE.DoubleSide,
    roughness,
    metalness: 0.02,
  });
  const mesh = new THREE.Mesh(geometry, material);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

export function buildFlowerGroup(data) {
  const group = new THREE.Group();
  const surfaces = data.surfaces?.length
    ? data.surfaces
    : [
        {
          species: data.config.species,
          vertices: data.vertices,
          normals: data.normals,
          colors: data.colors,
          indices: data.indices,
        },
      ];

  surfaces.forEach((surface, index) => {
    const mesh = createSurfaceMesh(
      surface.vertices,
      surface.normals,
      surface.colors,
      surface.indices,
      surface.species
    );
    mesh.name = index === 0 ? "surface" : `surface-${index}`;
    group.add(mesh);
  });

  const sizeScale = data.config.species === "lavender" ? 0.32 : 0.82;
  const particles = createParticleCloud(
    data.particles,
    data.particle_colors,
    data.particle_sizes.map((size) => size * sizeScale),
    {
      opacity: data.config.species === "lavender" ? 0.06 : 0.12,
      glow: data.config.species === "lavender" ? 0.06 : 0.16,
      sizeScale: data.config.species === "lavender" ? 0.4 : 0.7,
      maxSize: data.config.species === "lavender" ? 3.5 : 5,
    }
  );
  particles.name = "particles";

  const lavender = data.config.species === "lavender";
  const haloColors = data.edge_particles.map(() => [0.9, 0.86, 1.0]);
  const edges = createParticleCloud(
    data.edge_particles,
    haloColors,
    data.edge_sizes.map((size) => size * (lavender ? 0.38 : 0.85)),
    {
      opacity: lavender ? 0.16 : 0.46,
      glow: lavender ? 0.28 : 0.78,
      sizeScale: lavender ? 0.55 : 1.05,
      maxSize: lavender ? 5 : 10,
    }
  );
  edges.name = "edges";

  const halo = createEdgeHalo(data.edge_particles, data.config.species);
  halo.name = "halo";

  const veins = createLineSegments(
    data.vein_lines.length ? data.vein_lines : [[0, 0, 0], [0, 0, 0]],
    data.config.palette_colors.vein,
    0.0
  );
  veins.name = "veins";
  veins.visible = false;

  const wire = createLineSegments(
    data.wire_lines.length ? data.wire_lines : [[0, 0, 0], [0, 0, 0]],
    data.config.palette_colors.wire,
    0.05
  );
  wire.name = "wire";
  wire.visible = false;

  const stemGroup = new THREE.Group();
  stemGroup.name = "stem";
  stemGroup.add(createSolidMesh(data.stem.vertices, data.stem.colors, data.stem.indices, 0.7));
  stemGroup.add(createSolidMesh(data.leaves.vertices, data.leaves.colors, data.leaves.indices, 0.58));

  const stamenGroup = new THREE.Group();
  stamenGroup.name = "stamens";
  const hasSolids = Boolean(data.details?.vertices?.length);
  if (hasSolids) {
    stamenGroup.add(createSolidMesh(data.details.vertices, data.details.colors, data.details.indices, 0.48));
  } else {
    if (data.stamens.filaments.length) {
      stamenGroup.add(createLineSegments(data.stamens.filaments, data.stamens.filament_color, 0.9));
    }
    if (data.stamens.pistil.length) {
      stamenGroup.add(createLineSegments(data.stamens.pistil, data.stamens.pistil_color, 0.92));
    }
    if (data.stamens.anthers.length) {
      const antherSizes = data.stamens.anthers.map(() => 1.15);
      const antherColors = data.stamens.anthers.map(() => data.stamens.anther_color);
      stamenGroup.add(createParticleCloud(data.stamens.anthers, antherColors, antherSizes, { opacity: 0.95, glow: 0.35 }));
    }
    if (data.stamens.stigma.length) {
      const stigmaSizes = data.stamens.stigma.map(() => 1.05);
      const stigmaColors = data.stamens.stigma.map(() => data.stamens.pistil_color);
      stamenGroup.add(createParticleCloud(data.stamens.stigma, stigmaColors, stigmaSizes, { opacity: 0.95, glow: 0.28 }));
    }
  }

  group.add(particles, edges, halo, veins, wire, stemGroup, stamenGroup);
  return group;
}

function createEdgeHalo(edgeParticles, species) {
  const positions = [];
  const colors = [];
  const sizes = [];
  const copies = species === "lavender" ? 2 : 3;
  const spread = species === "lavender" ? 0.012 : 0.022;
  edgeParticles.forEach((point, index) => {
    for (let k = 0; k < copies; k += 1) {
      const seed = index * 13.17 + k * 7.91;
      positions.push([
        point[0] + Math.sin(seed) * spread,
        point[1] + Math.cos(seed * 1.7) * spread,
        point[2] + Math.sin(seed * 0.63) * spread,
      ]);
      colors.push(k % 2 === 0 ? [0.95, 0.92, 1.0] : [0.78, 0.72, 1.0]);
      sizes.push(0.85 + (k % 3) * 0.22);
    }
  });
  if (!positions.length) {
    positions.push([0, 0, 0]);
    colors.push([0, 0, 0]);
    sizes.push(0.01);
  }
  return createParticleCloud(positions, colors, sizes, {
    opacity: species === "lavender" ? 0.1 : 0.4,
    glow: species === "lavender" ? 0.22 : 0.82,
    sizeScale: species === "lavender" ? 0.5 : 1.1,
    maxSize: species === "lavender" ? 4.5 : 11,
  });
}
