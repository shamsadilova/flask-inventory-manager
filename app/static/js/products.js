// Live filtering for the products table. Without JS the same form still works
// as a normal GET submit, the server renders the filtered table.

const filters = document.getElementById("filters");
const tbody = document.querySelector("#product-table tbody");
const counter = document.getElementById("result-count");

const money = (value) =>
  new Intl.NumberFormat("pt-PT", { style: "currency", currency: "EUR" }).format(value);

function buildQuery() {
  const params = new URLSearchParams();
  const search = document.getElementById("search").value.trim();
  const category = document.getElementById("category").value;
  const sort = document.getElementById("sort").value;

  if (search) params.set("q", search);
  if (category) params.set("category", category);
  if (sort) params.set("sort", sort);
  if (document.getElementById("low").checked) params.set("low", "1");
  return params;
}

function rowFor(product) {
  const row = document.createElement("tr");
  if (product.needs_reorder) row.classList.add("row-warn");

  // textContent everywhere so a product named <script> stays a product name
  const cells = [
    ["code", product.sku],
    ["link", product.name, `/products/${product.id}`],
    ["text", product.category || "-"],
    ["numeric", money(product.unit_price)],
    ["numeric", String(product.quantity)],
    ["numeric", money(product.stock_value)],
    ["link", "edit", `/products/${product.id}/edit`],
  ];

  for (const [type, value, href] of cells) {
    const cell = document.createElement("td");
    if (type === "code") {
      const code = document.createElement("code");
      code.textContent = value;
      cell.appendChild(code);
    } else if (type === "link") {
      const link = document.createElement("a");
      link.href = href;
      link.textContent = value;
      cell.appendChild(link);
    } else {
      if (type === "numeric") cell.classList.add("numeric");
      cell.textContent = value;
    }
    row.appendChild(cell);
  }
  return row;
}

async function refresh() {
  const params = buildQuery();
  try {
    const response = await fetch(`/api/products?${params}`, {
      headers: { Accept: "application/json" },
    });
    if (!response.ok) throw new Error(`API replied ${response.status}`);

    const data = await response.json();
    tbody.replaceChildren();
    if (data.results.length === 0) {
      const row = document.createElement("tr");
      const cell = document.createElement("td");
      cell.colSpan = 7;
      cell.className = "muted";
      cell.textContent = "Nothing matches these filters.";
      row.appendChild(cell);
      tbody.appendChild(row);
    } else {
      data.results.forEach((product) => tbody.appendChild(rowFor(product)));
    }
    counter.textContent = `${data.count} product(s)`;
    // keep the address bar in sync so the filtered view can be bookmarked
    history.replaceState(null, "", params.toString() ? `?${params}` : location.pathname);
  } catch (error) {
    counter.textContent = "Could not refresh the list, showing the last result.";
    console.error(error);
  }
}

// debounce, otherwise every keystroke hits the API
let timer = null;
function scheduleRefresh(delay = 250) {
  clearTimeout(timer);
  timer = setTimeout(refresh, delay);
}

if (filters) {
  filters.addEventListener("submit", (event) => {
    event.preventDefault();
    refresh();
  });
  document.getElementById("search").addEventListener("input", () => scheduleRefresh());
  ["category", "sort", "low"].forEach((id) =>
    document.getElementById(id).addEventListener("change", () => scheduleRefresh(0))
  );
}
