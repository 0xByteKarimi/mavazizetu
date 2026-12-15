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
const popup = document.getElementById("restock-popup");
if (popup) {
  let seen = null;
  try { seen = localStorage.getItem("restockSeen"); } catch (e) {}
  if (seen !== popup.dataset.key) {
    popup.hidden = false;
    const close = () => {
      popup.hidden = true;
      try { localStorage.setItem("restockSeen", popup.dataset.key); } catch (e) {}
    };
    popup.querySelector(".popup-close").addEventListener("click", close);
    popup.addEventListener("click", (e) => { if (e.target === popup) close(); });
  }
}