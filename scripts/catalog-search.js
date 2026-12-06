(() => {
  "use strict";

  const controls = document.getElementById("catalog-search");
  const query = document.getElementById("declaration-query");
  const clear = document.getElementById("clear-search");
  const status = document.getElementById("search-status");
  const list = document.getElementById("declaration-list");
  const normalize = (text) => text.toLowerCase().normalize("NFC");

  // Use the rendered catalog as the index. The same fragment that links to each
  // article also pairs its navigation item with the article for filtering.
  const entries = Array.from(list.querySelectorAll("li"), (item) => {
    const fragment = item.querySelector("a").hash.slice(1);
    const article = document.getElementById(decodeURIComponent(fragment));
    const fields = ["h2", "pre", ".docstring"].map((selector) =>
      normalize(article.querySelector(selector)?.textContent ?? ""),
    );
    return { item, article, fields };
  });

  function updateResults() {
    const terms = normalize(query.value).trim().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const { item, article, fields } of entries) {
      const matches = terms.every((term) => fields.some((field) => field.includes(term)));
      item.hidden = article.hidden = !matches;
      if (matches) count++;
    }
    const message = count === 0 && terms.length > 0
      ? "No declarations match your search."
      : `Showing ${count} of ${entries.length} declarations.`;
    if (status.textContent !== message) status.textContent = message;
  }

  query.addEventListener("input", updateResults);
  clear.addEventListener("click", () => {
    query.value = "";
    updateResults();
    query.focus();
  });
  updateResults();
  controls.hidden = false;
})();
