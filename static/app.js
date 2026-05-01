const formatNumber = (value, maxFractionDigits = 2) => {
  if (value === null || value === undefined || Number.isNaN(value)) return "--";
  return Number(value).toLocaleString(undefined, { maximumFractionDigits: maxFractionDigits });
};

const setText = (id, text) => {
  const node = document.getElementById(id);
  if (node) node.textContent = text;
};

const renderOrderBookRows = (rows, targetId) => {
  const target = document.getElementById(targetId);
  if (!target) return;
  target.innerHTML = rows
    .map(
      (row) =>
        `<tr><td>${formatNumber(row.price, 2)}</td><td>${formatNumber(row.qty, 5)}</td></tr>`
    )
    .join("");
};

const renderTradesRows = (rows) => {
  const target = document.getElementById("trades-body");
  if (!target) return;

  target.innerHTML = rows
    .map(
      (row) => `<tr>
      <td>${row.id ?? "--"}</td>
      <td>${formatNumber(row.price, 2)}</td>
      <td>${formatNumber(row.qty, 5)}</td>
      <td class="${row.side === "BUY" ? "buy" : "sell"}">${row.side ?? "--"}</td>
    </tr>`
    )
    .join("");
};

const renderSnapshot = (snapshot) => {
  setText("last-price", formatNumber(snapshot.price?.last_price, 2));
  setText("change", formatNumber(snapshot.stats_24h?.price_change, 2));
  setText("change-percent", `${formatNumber(snapshot.stats_24h?.price_change_percent, 2)}%`);
  setText("high", formatNumber(snapshot.stats_24h?.high_price, 2));
  setText("low", formatNumber(snapshot.stats_24h?.low_price, 2));
  setText("volume", formatNumber(snapshot.stats_24h?.volume, 4));
  setText("quote-volume", formatNumber(snapshot.stats_24h?.quote_volume, 2));

  renderOrderBookRows(snapshot.order_book?.bids ?? [], "bids-body");
  renderOrderBookRows(snapshot.order_book?.asks ?? [], "asks-body");
  renderTradesRows(snapshot.recent_trades ?? []);

  const updatedAt = snapshot.server_time_utc
    ? new Date(snapshot.server_time_utc).toLocaleTimeString()
    : "--";
  setText("updated-at", `Updated: ${updatedAt}`);
};

const showError = (message) => {
  setText("updated-at", `Error: ${message}`);
};

const loadMarketData = async () => {
  try {
    const response = await fetch("/api/market");
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data?.detail || data?.error || "Unknown API error");
    }
    renderSnapshot(data);
  } catch (error) {
    showError(error.message);
  }
};

loadMarketData();
setInterval(loadMarketData, 5000);
