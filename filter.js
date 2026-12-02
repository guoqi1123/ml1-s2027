const normalizeSearch = (text) => text.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ");

for (const catalog of document.querySelectorAll("[data-catalog]")) {
  const filter = catalog.querySelector("[data-filter]");
  const query = filter.querySelector("input");
  const count = filter.querySelector("[role='status']");
  const units = [...catalog.querySelectorAll("[data-unit]")];
  const records = units.flatMap((unit) => [...unit.querySelectorAll("[data-entry]")]);
  const empty = catalog.querySelector("[data-empty]");

  function refresh() {
    const terms = normalizeSearch(query.value).trim().split(/\s+/).filter(Boolean);
    let matches = 0;
    for (const entry of records) {
      const text = normalizeSearch(entry.dataset.entry);
      const visible = terms.every((term) => text.includes(term));
      entry.hidden = !visible;
      matches += Number(visible);
    }
    for (const unit of units) {
      unit.hidden = !unit.querySelector("[data-entry]:not([hidden])");
    }
    empty.hidden = matches > 0;
    count.textContent = matches === records.length ? `${matches} entries` : `${matches} of ${records.length} entries`;
  }

  query.addEventListener("input", refresh);
  catalog.querySelector(".jump-links").addEventListener("click", (event) => {
    if (event.target.closest("a")) {
      query.value = "";
      refresh();
    }
  });
  filter.hidden = false;
  refresh();
}
