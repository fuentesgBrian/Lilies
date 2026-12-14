import { createScene } from "./scene.js";
import { buildFlowerGroup } from "./flower.js";
import { disposeObject } from "./particles.js";
import { bindUi, readRequestParams, setSpecies } from "./controls.js";
import { setFooterStatus } from "./ui.js";

const canvas = document.getElementById("viewport");
const view = createScene(canvas);
let flowerGroup = null;
let loading = false;
let lastFrameTime = performance.now();

async function loadBouquetData() {
  try {
    const health = await fetch("/api/health");
    if (health.ok) {
      const params = new URLSearchParams(readRequestParams());
      const response = await fetch(`/api/lily?${params.toString()}`);
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || "No se pudo generar el ramo.");
      }
      return data;
    }
  } catch (error) {
    if (error instanceof Error && error.message.startsWith("No se pudo")) throw error;
  }

  const species = document.getElementById("species").value;
  const response = await fetch(`bouquets/${species}.json`);
  if (!response.ok) {
    throw new Error("No se pudo cargar el ramo.");
  }
  return response.json();
}

async function loadLily() {
  if (loading) return;
  loading = true;
  setFooterStatus("Generando el ramo…");
  try {
    const data = await loadBouquetData();
    if (flowerGroup) {
      view.scene.remove(flowerGroup);
      disposeObject(flowerGroup);
      flowerGroup = null;
    }
    flowerGroup = buildFlowerGroup(data);
    view.scene.add(flowerGroup);
    view.applyCamera(data.config.camera);
    setFooterStatus(`${data.config.species_label} · ${data.config.count} flores`);
  } catch (error) {
    setFooterStatus(error.message);
  } finally {
    loading = false;
  }
}

function animate(now) {
  const delta = Math.min(0.05, (now - lastFrameTime) / 1000);
  lastFrameTime = now;
  view.controls.update();
  if (flowerGroup) {
    flowerGroup.rotation.y += delta * 0.028;
  }
  view.render(now * 0.001);
  requestAnimationFrame(animate);
}

const cover = document.getElementById("cover");

function setCoverVisible(visible) {
  cover.classList.toggle("is-hidden", !visible);
}

document.getElementById("cover-open").addEventListener("click", () => {
  setCoverVisible(false);
  view.resize();
});

document.getElementById("note-open").addEventListener("click", () => {
  setCoverVisible(true);
});

bindUi({
  onSpeciesChange: (species) => {
    setSpecies(species);
    loadLily();
  },
});

window.addEventListener("resize", () => view.resize());
setSpecies("lily");
loadLily();
requestAnimationFrame(animate);
