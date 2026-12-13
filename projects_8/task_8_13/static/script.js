/* ============================================================
   task_8_13 — клиентская логика: fetch + innerHTML, без перезагрузок
   ============================================================ */

"use strict";

const content = document.getElementById("content");
const actionButtons = Array.from(document.querySelectorAll("button.action[data-url]"));
const resetButton = document.getElementById("reset");
const initialHTML = content.innerHTML;

let objectUrl = null;

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (char) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  }[char]));
}

function formatValue(data) {
  if (data.format === "int") {
    return new Intl.NumberFormat("ru-RU", { maximumFractionDigits: 0 })
      .format(data.value);
  }
  return new Intl.NumberFormat("ru-RU", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(data.value);
}

function showLoading(title) {
  content.innerHTML =
    `<p class="status" role="status">Загрузка… <strong>${escapeHtml(title)}</strong></p>`;
}

function showError(message) {
  content.innerHTML =
    `<p class="error" role="alert">Ошибка: ${escapeHtml(message)}</p>`;
}

function renderMetric(data) {
  content.innerHTML = `
    <section class="metric-card" aria-label="${escapeHtml(data.title)}">
      <h2>${escapeHtml(data.title)}</h2>
      <p class="metric-value">${formatValue(data)}
        <span>${escapeHtml(data.unit || "")}</span>
      </p>
      <p class="metric-hint">${escapeHtml(data.hint || "")}</p>
    </section>`;
}

function renderChart(blob, title) {
  if (objectUrl) {
    URL.revokeObjectURL(objectUrl);
  }
  objectUrl = URL.createObjectURL(blob);
  content.innerHTML = `
    <figure class="chart-card">
      <img src="${objectUrl}" alt="${escapeHtml(title)}">
      <figcaption>
        ${escapeHtml(title)}. Пунктирная линия и подписи показывают
        статистическую метрику, рассчитанную по тем же данным.
      </figcaption>
    </figure>`;
}

async function runAction(button) {
  const { url, kind, title } = button.dataset;

  actionButtons.forEach((item) => item.classList.remove("active"));
  button.classList.add("active");
  showLoading(title);

  try {
    const response = await fetch(url, {
      cache: "no-store",
      headers: { Accept: kind === "metric" ? "application/json" : "image/png" },
    });

    if (!response.ok) {
      let message = `сервер вернул HTTP ${response.status}`;
      try {
        const body = await response.json();
        if (body && body.error) {
          message = body.error;
        }
      } catch (jsonError) {
        /* тело не JSON — оставляем HTTP-код */
      }
      throw new Error(message);
    }

    if (kind === "metric") {
      renderMetric(await response.json());
    } else {
      renderChart(await response.blob(), title);
    }
  } catch (error) {
    showError(error.message || "не удалось получить данные");
  }
}

actionButtons.forEach((button) => {
  button.addEventListener("click", () => runAction(button));
});

resetButton.addEventListener("click", () => {
  if (objectUrl) {
    URL.revokeObjectURL(objectUrl);
    objectUrl = null;
  }
  actionButtons.forEach((button) => button.classList.remove("active"));
  content.innerHTML = initialHTML;
});
