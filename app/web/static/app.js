(() => {
  "use strict";

  const API = Object.freeze({
    health: "/api/v1/health",
    model: "/api/v1/classification/model",
    text: "/api/v1/classification/text",
    file: "/api/v1/classification/file",
  });

  const MAX_FILE_BYTES = 10 * 1024 * 1024;
  const SUPPORTED_EXTENSIONS = new Set(["txt", "md", "docx", "pdf"]);
  const EXAMPLE_TEXT = `Разработать веб-интерфейс для системы мониторинга серверного оборудования.

Основные требования:
- панель управления с графиками нагрузки CPU и RAM в реальном времени;
- поддержка WebSocket для мгновенного обновления статусов;
- адаптивная верстка под планшеты;
- светлая и темная темы;
- интеграция с API Prometheus.`;

  const elements = {
    tabs: [...document.querySelectorAll("[data-tab]")],
    textTab: document.querySelector("#text-tab"),
    fileTab: document.querySelector("#file-tab"),
    textPanel: document.querySelector("#text-panel"),
    filePanel: document.querySelector("#file-panel"),
    text: document.querySelector("#spec-text"),
    count: document.querySelector("#character-count"),
    insertExample: document.querySelector("#insert-example"),
    fileInput: document.querySelector("#file-input"),
    dropZone: document.querySelector("#drop-zone"),
    selectedFile: document.querySelector("#selected-file"),
    fileName: document.querySelector("#file-name"),
    fileSize: document.querySelector("#file-size"),
    removeFile: document.querySelector("#remove-file"),
    error: document.querySelector("#form-error"),
    errorText: document.querySelector("#form-error-text"),
    classifyButton: document.querySelector("#classify-button"),
    buttonLabel: document.querySelector("#button-label"),
    modelStatus: document.querySelector("#model-status"),
    modelStatusText: document.querySelector("#model-status-text"),
    resultEmpty: document.querySelector("#result-empty"),
    resultContent: document.querySelector("#result-content"),
    resultCard: document.querySelector("#result-card"),
    confidenceLabel: document.querySelector("#confidence-label"),
    resultCategory: document.querySelector("#result-category"),
    confidenceValue: document.querySelector("#confidence-value"),
    confidenceProgress: document.querySelector("#confidence-progress"),
    confidenceFill: document.querySelector("#confidence-progress-fill"),
    resultExplanation: document.querySelector("#result-explanation"),
    reviewNotice: document.querySelector("#review-notice"),
    alternativesList: document.querySelector("#alternatives-list"),
    modelVersion: document.querySelector("#model-version"),
    fileMetadata: document.querySelector("#file-metadata"),
    downloadReport: document.querySelector("#download-report"),
  };

  let activeMode = "text";
  let activeFile = null;
  let latestResult = null;

  function switchMode(mode, { focus = false } = {}) {
    activeMode = mode;
    const textIsActive = mode === "text";

    elements.textTab.classList.toggle("is-active", textIsActive);
    elements.textTab.setAttribute("aria-selected", String(textIsActive));
    elements.textTab.tabIndex = textIsActive ? 0 : -1;
    elements.textPanel.hidden = !textIsActive;

    elements.fileTab.classList.toggle("is-active", !textIsActive);
    elements.fileTab.setAttribute("aria-selected", String(!textIsActive));
    elements.fileTab.tabIndex = textIsActive ? -1 : 0;
    elements.filePanel.hidden = textIsActive;

    clearError();
    if (focus) {
      (textIsActive ? elements.textTab : elements.fileTab).focus();
    }
  }

  function updateCharacterCount() {
    const count = elements.text.value.length.toLocaleString("ru-RU");
    elements.count.textContent = `${count} / 100 000`;
  }

  function getExtension(filename) {
    return filename.includes(".") ? filename.split(".").pop().toLowerCase() : "";
  }

  function formatBytes(bytes) {
    if (bytes < 1024) return `${bytes} Б`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} КиБ`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} МиБ`;
  }

  function selectFile(file) {
    clearError();
    if (!file) {
      activeFile = null;
      elements.fileInput.value = "";
      elements.selectedFile.hidden = true;
      return;
    }

    if (!SUPPORTED_EXTENSIONS.has(getExtension(file.name))) {
      showError("Поддерживаются только файлы DOCX, PDF, MD и TXT.");
      return;
    }
    if (file.size > MAX_FILE_BYTES) {
      showError("Файл превышает допустимый размер 10 MiB.");
      return;
    }

    activeFile = file;
    elements.fileName.textContent = file.name;
    elements.fileSize.textContent = `${getExtension(file.name).toUpperCase()} · ${formatBytes(file.size)}`;
    elements.selectedFile.hidden = false;
  }

  function showError(message) {
    elements.errorText.textContent = message;
    elements.error.hidden = false;
  }

  function clearError() {
    elements.error.hidden = true;
    elements.errorText.textContent = "";
  }

  function setLoading(isLoading) {
    elements.classifyButton.disabled = isLoading;
    elements.classifyButton.classList.toggle("is-loading", isLoading);
    elements.buttonLabel.textContent = isLoading ? "Анализируем…" : "Классифицировать ТЗ";
  }

  async function readJson(response) {
    const body = await response.json().catch(() => ({}));
    if (!response.ok) {
      const detail = typeof body.detail === "string" ? body.detail : "Сервис не выполнил запрос";
      throw new Error(localizeApiError(detail, response.status));
    }
    return body;
  }

  function localizeApiError(detail, status) {
    const normalized = detail.toLowerCase();
    if (status === 413) return "Файл превышает допустимый размер.";
    if (status === 415 || normalized.includes("unsupported file type")) {
      return "Формат файла не поддерживается. Используйте DOCX, PDF, MD или TXT.";
    }
    if (normalized.includes("no text layer")) {
      return "В PDF не найден текстовый слой. Для сканированного документа сначала выполните OCR.";
    }
    if (normalized.includes("password-protected")) {
      return "PDF защищён паролем и не может быть обработан.";
    }
    if (normalized.includes("utf-8")) return "Текстовый файл должен быть сохранён в UTF-8.";
    if (normalized.includes("not contain enough text") || normalized.includes("too short")) {
      return "В документе недостаточно текста для классификации.";
    }
    if (status === 503) return "Модель ещё не готова. Запустите обучение и обновите страницу.";
    return detail;
  }

  async function classify() {
    clearError();

    if (activeMode === "text" && elements.text.value.trim().length < 3) {
      showError("Введите хотя бы три символа технического задания.");
      elements.text.focus();
      return;
    }
    if (activeMode === "file" && !activeFile) {
      showError("Выберите документ для классификации.");
      elements.fileInput.focus();
      return;
    }

    setLoading(true);
    try {
      let response;
      if (activeMode === "text") {
        response = await fetch(API.text, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text: elements.text.value }),
        });
      } else {
        const formData = new FormData();
        formData.append("file", activeFile);
        response = await fetch(API.file, { method: "POST", body: formData });
      }

      latestResult = await readJson(response);
      renderResult(latestResult);
    } catch (error) {
      const message = error instanceof Error ? error.message : "Не удалось связаться с сервисом";
      showError(message);
    } finally {
      setLoading(false);
    }
  }

  function renderResult(result) {
    const confidence = Math.round(result.confidence * 100);
    const requiresReview = Boolean(result.requires_review);

    elements.resultEmpty.hidden = true;
    elements.resultContent.hidden = false;
    elements.resultContent.classList.remove("result-content");
    void elements.resultContent.offsetWidth;
    elements.resultContent.classList.add("result-content");

    elements.resultCard.classList.toggle("requires-review", requiresReview);
    elements.confidenceLabel.classList.toggle("review", requiresReview);
    elements.confidenceLabel.textContent = requiresReview ? "Низкая уверенность" : confidenceLabel(confidence);
    elements.resultCategory.textContent = result.category;
    elements.confidenceValue.textContent = String(confidence);
    elements.confidenceProgress.setAttribute("aria-valuenow", String(confidence));
    elements.confidenceFill.style.width = `${confidence}%`;
    elements.resultExplanation.textContent = buildExplanation(result, confidence);
    elements.reviewNotice.hidden = !requiresReview;
    elements.modelVersion.textContent = result.model_version || "—";

    renderAlternatives(result.alternatives || []);
    renderFileMetadata(result);
  }

  function confidenceLabel(confidence) {
    if (confidence >= 80) return "Высокая точность";
    if (confidence >= 65) return "Уверенный прогноз";
    return "Прогноз модели";
  }

  function buildExplanation(result, confidence) {
    if (result.requires_review) {
      return `Уверенность ${confidence}% ниже рабочего порога модели. Результат сохранён как предварительный и требует проверки специалистом.`;
    }
    return `Модель обнаружила признаки направления «${result.category}». Уверенность ${confidence}% достаточна для автоматической маршрутизации технического задания.`;
  }

  function renderAlternatives(alternatives) {
    elements.alternativesList.replaceChildren();

    for (const alternative of alternatives) {
      const percentage = Math.round(alternative.confidence * 100);
      const row = document.createElement("div");
      row.className = "alternative-row";

      const name = document.createElement("span");
      name.className = "alternative-name";
      name.textContent = alternative.category;

      const score = document.createElement("span");
      score.className = "alternative-score";

      const track = document.createElement("span");
      track.className = "alternative-track";
      const fill = document.createElement("span");
      fill.className = "alternative-fill";
      fill.style.width = `${percentage}%`;
      track.append(fill);

      const percent = document.createElement("span");
      percent.className = "alternative-percent";
      percent.textContent = `${percentage}%`;

      score.append(track, percent);
      row.append(name, score);
      elements.alternativesList.append(row);
    }
  }

  function renderFileMetadata(result) {
    if (result.filename) {
      elements.fileMetadata.textContent = `${result.filename} · ${result.extracted_characters.toLocaleString("ru-RU")} симв.`;
      elements.fileMetadata.title = result.filename;
      elements.fileMetadata.hidden = false;
    } else {
      elements.fileMetadata.hidden = true;
      elements.fileMetadata.textContent = "";
    }
  }

  function downloadReport() {
    if (!latestResult) return;
    const report = {
      generated_at: new Date().toISOString(),
      source: activeMode,
      ...latestResult,
    };
    const blob = new Blob([JSON.stringify(report, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `specscope-${new Date().toISOString().slice(0, 10)}.json`;
    link.click();
    URL.revokeObjectURL(url);
  }

  async function loadServiceStatus() {
    try {
      const [healthResponse, modelResponse] = await Promise.all([fetch(API.health), fetch(API.model)]);
      const health = await readJson(healthResponse);
      const model = await readJson(modelResponse);

      if (!health.modelReady) throw new Error("Модель не готова");
      elements.modelStatus.dataset.state = "ready";
      elements.modelStatusText.textContent = "Модель готова";
      elements.modelStatus.title = `Версия ${model.version}; категорий: ${model.categories.length}`;
    } catch (error) {
      elements.modelStatus.dataset.state = "error";
      elements.modelStatusText.textContent = "Модель недоступна";
      elements.modelStatus.title = error instanceof Error ? error.message : "Сервис недоступен";
    }
  }

  elements.tabs.forEach((tab) => {
    tab.addEventListener("click", () => switchMode(tab.dataset.tab));
    tab.addEventListener("keydown", (event) => {
      if (!["ArrowLeft", "ArrowRight"].includes(event.key)) return;
      event.preventDefault();
      switchMode(activeMode === "text" ? "file" : "text", { focus: true });
    });
  });

  elements.text.addEventListener("input", updateCharacterCount);
  elements.insertExample.addEventListener("click", () => {
    elements.text.value = EXAMPLE_TEXT;
    updateCharacterCount();
    clearError();
    elements.text.focus();
  });

  elements.fileInput.addEventListener("change", () => selectFile(elements.fileInput.files[0]));
  elements.removeFile.addEventListener("click", () => selectFile(null));
  elements.dropZone.addEventListener("dragover", (event) => {
    event.preventDefault();
    elements.dropZone.classList.add("is-dragging");
  });
  elements.dropZone.addEventListener("dragleave", () => {
    elements.dropZone.classList.remove("is-dragging");
  });
  elements.dropZone.addEventListener("drop", (event) => {
    event.preventDefault();
    elements.dropZone.classList.remove("is-dragging");
    selectFile(event.dataTransfer.files[0]);
  });

  elements.classifyButton.addEventListener("click", classify);
  elements.downloadReport.addEventListener("click", downloadReport);

  updateCharacterCount();
  loadServiceStatus();
})();
