(() => {
  const controls = document.getElementById("catalog-search");
  const input = document.getElementById("declaration-query");
  const clear = document.getElementById("clear-search");
  const status = document.getElementById("search-status");
  const items = [...document.querySelectorAll("#declaration-list li")];
  const articles = [...document.querySelectorAll("main article")];

  function assert(condition, message) {
    if (!condition) throw new Error(message);
  }

  function search(value) {
    input.value = value;
    input.dispatchEvent(new Event("input", { bubbles: true }));
  }

  function expectResults(names, message) {
    const visible = (elements) => elements.filter((entry) => getComputedStyle(entry).display !== "none");
    const shownNames = visible(items).map((item) => item.textContent);
    const shownCards = visible(articles).map((article) => article.querySelector("h2").textContent);
    assert(shownNames.join() === names.join(), `Unexpected index for ${input.value}: ${shownNames}`);
    assert(shownCards.join() === names.join(), `Unexpected cards for ${input.value}: ${shownCards}`);
    assert(status.textContent === message, `Unexpected status: ${status.textContent}`);
  }

  const finset = "Finset.filter_α";
  const list = "List.filter";
  const all = "Showing 2 of 2 declarations.";
  const one = "Showing 1 of 2 declarations.";
  const none = "No declarations match your search.";
  try {
    assert(!controls.hidden, "Search script did not initialize");
    assert(input.labels[0]?.textContent === "Search declarations", "Search has no visible label");
    assert(input.tabIndex === 0 && clear.tabIndex === 0, "Search controls not in tab order");
    assert(status.getAttribute("role") === "status", "Result count is not a live status");
    expectResults([finset, list], all);
    search("  FILTER   ");
    expectResults([finset, list], all);
    search("FINSET.FILTER_α");
    expectResults([finset], one);
    search("→ BOOL");
    expectResults([list], one);
    search("  FiNsEt   PROP  intersections & ");
    expectResults([finset], one);

    const anchor = items[0].querySelector("a");
    assert(document.getElementById(decodeURIComponent(anchor.hash.slice(1))) === articles[0],
      "Filtered index no longer links to its declaration");
    search("github");
    expectResults([], none);
    search("docstring available");
    expectResults([], none);
    search("<img>");
    expectResults([], none);
    assert(!document.querySelector("img"), "Query was inserted as HTML");
    clear.focus();
    clear.click();
    assert(input.value === "" && document.activeElement === input, "Clear did not restore the input");
    expectResults([finset, list], all);
    document.body.dataset.browserTest = "passed";
  } catch (error) {
    document.body.dataset.browserTest = error.message;
  }
})();
