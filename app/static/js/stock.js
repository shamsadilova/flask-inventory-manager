// Stock adjustments go through the JSON API so the page does not reload.
// If fetch fails for any reason we let the browser submit the form normally.

const form = document.getElementById("stock-form");
const errorBox = document.getElementById("stock-error");

function showError(message) {
  errorBox.textContent = message;
  errorBox.hidden = false;
}

async function loadMovements(url) {
  const response = await fetch(url, { headers: { Accept: "application/json" } });
  if (!response.ok) return;
  const movements = await response.json();
  const tbody = document.querySelector("#movement-table tbody");
  tbody.replaceChildren();

  movements.forEach((movement) => {
    const row = tbody.insertRow();
    row.insertCell().textContent = movement.created_at;
    const change = row.insertCell();
    change.className = "numeric " + (movement.change > 0 ? "change-up" : "change-down");
    change.textContent = (movement.change > 0 ? "+" : "") + movement.change;
    row.insertCell().textContent = movement.reason;
    row.insertCell().textContent = movement.user || "-";
  });
}

if (form) {
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    errorBox.hidden = true;

    const apiUrl = form.dataset.api;
    const payload = {
      change: document.getElementById("change").value,
      reason: document.getElementById("reason").value,
    };

    let response;
    try {
      response = await fetch(apiUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
    } catch (networkError) {
      console.error(networkError);
      form.submit(); // offline or blocked - fall back to the plain form post
      return;
    }

    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      showError(data.error || "The server rejected that change.");
      return;
    }

    document.getElementById("current-quantity").textContent = data.quantity;
    document.getElementById("stock-value").textContent =
      new Intl.NumberFormat("pt-PT", { style: "currency", currency: "EUR" })
        .format(data.stock_value);
    await loadMovements(apiUrl.replace("/stock", "/movements"));
  });
}
