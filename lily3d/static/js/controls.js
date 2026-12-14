export function readRequestParams() {
  return {
    density: "14000",
    seed: "42",
    palette: "rose",
    petals: "6",
    species: document.getElementById("species").value,
  };
}

export function setSpecies(species) {
  document.getElementById("species").value = species;
  document.querySelectorAll(".species-btn").forEach((button) => {
    button.classList.toggle("is-active", button.dataset.species === species);
  });
  const active = document.querySelector(`.species-btn[data-species="${species}"]`);
  document.getElementById("species-title").textContent = active ? active.textContent.trim() : species;
}

export function bindUi({ onSpeciesChange }) {
  document.querySelectorAll(".species-btn").forEach((button) => {
    button.addEventListener("click", () => {
      onSpeciesChange(button.dataset.species);
    });
  });
}
