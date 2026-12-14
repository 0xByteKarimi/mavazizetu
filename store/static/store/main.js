document.getElementById("menu-btn").addEventListener("click", () => {
  document.getElementById("menu").classList.toggle("open");
});

const search = document.getElementById("search");
if (search) {
  search.addEventListener("input", () => {
    const term = search.value.toLowerCase();
    document.querySelectorAll(".card").forEach((card) => {
      card.hidden = !card.dataset.name.includes(term);
    });
  });
}