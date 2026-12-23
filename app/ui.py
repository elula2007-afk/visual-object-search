HTML_PAGE = """<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Visual Object Search</title>
  <style>
    :root {
      --bg: #f4f7fb;
      --surface: #ffffff;
      --surface-alt: #f8fafc;
      --primary: #2563eb;
      --primary-hover: #1d4ed8;
      --primary-soft: #eff6ff;
      --text-main: #0f172a;
      --text-muted: #64748b;
      --border: #e2e8f0;
      --shadow-sm: 0 2px 8px rgba(15, 23, 42, 0.05);
      --shadow-md: 0 10px 28px rgba(15, 23, 42, 0.08);
      --radius-lg: 18px;
      --radius-md: 12px;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      background: linear-gradient(180deg, #eef4ff 0%, var(--bg) 280px);
      color: var(--text-main);
      min-height: 100vh;
      line-height: 1.5;
    }

    .container {
      max-width: 1160px;
      margin: 0 auto;
      padding: 36px 20px 64px;
    }

    header {
      text-align: center;
      margin-bottom: 30px;
    }

    .badge {
      display: inline-block;
      background: var(--primary-soft);
      color: var(--primary);
      font-weight: 600;
      font-size: 0.85rem;
      padding: 5px 14px;
      border-radius: 999px;
      margin-bottom: 10px;
      border: 1px solid #dbeafe;
    }

    header h1 {
      font-size: 2.1rem;
      font-weight: 800;
      letter-spacing: -0.02em;
      margin-bottom: 8px;
    }

    header p {
      color: var(--text-muted);
      font-size: 1.02rem;
      max-width: 580px;
      margin: 0 auto;
    }

    .search-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      box-shadow: var(--shadow-md);
      padding: 24px;
      margin-bottom: 30px;
    }

    .tabs-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 16px;
      margin-bottom: 20px;
    }

    .tabs {
      display: inline-flex;
      background: var(--surface-alt);
      padding: 4px;
      border-radius: 12px;
      border: 1px solid var(--border);
    }

    .tab-btn {
      border: none;
      background: transparent;
      padding: 9px 18px;
      border-radius: 9px;
      font-size: 0.95rem;
      font-weight: 600;
      color: var(--text-muted);
      cursor: pointer;
      transition: all 0.2s ease;
    }

    .tab-btn.active {
      background: var(--surface);
      color: var(--primary);
      box-shadow: var(--shadow-sm);
    }

    .topk-control {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 0.92rem;
      color: var(--text-muted);
    }

    .topk-control select {
      padding: 7px 12px;
      border-radius: 9px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text-main);
      font-weight: 600;
      cursor: pointer;
    }

    .panel {
      display: none;
    }

    .panel.active {
      display: block;
    }

    .text-search-row {
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
    }

    .text-input {
      flex: 1;
      min-width: 240px;
      padding: 14px 18px;
      font-size: 1rem;
      border: 1.5px solid var(--border);
      border-radius: var(--radius-md);
      outline: none;
      transition: border-color 0.2s, box-shadow 0.2s;
    }

    .text-input:focus {
      border-color: var(--primary);
      box-shadow: 0 0 0 4px rgba(37, 99, 235, 0.12);
    }

    .suggestions {
      margin-top: 12px;
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
      font-size: 0.88rem;
      color: var(--text-muted);
    }

    .chip {
      background: var(--surface-alt);
      border: 1px solid var(--border);
      color: var(--text-main);
      padding: 4px 12px;
      border-radius: 999px;
      cursor: pointer;
      font-size: 0.85rem;
      transition: all 0.15s ease;
    }

    .chip:hover {
      border-color: var(--primary);
      color: var(--primary);
      background: var(--primary-soft);
    }

    .dropzone {
      border: 2px dashed #cbd5e1;
      border-radius: var(--radius-md);
      background: var(--surface-alt);
      padding: 28px 20px;
      text-align: center;
      cursor: pointer;
      transition: all 0.2s ease;
    }

    .dropzone:hover,
    .dropzone.dragover {
      border-color: var(--primary);
      background: var(--primary-soft);
    }

    .dropzone-icon {
      font-size: 2rem;
      margin-bottom: 6px;
    }

    .dropzone p {
      color: var(--text-muted);
      font-size: 0.95rem;
    }

    .preview-row {
      display: none;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 16px;
      margin-top: 16px;
      padding: 12px 16px;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
    }

    .preview-row.visible {
      display: flex;
    }

    .preview-info {
      display: flex;
      align-items: center;
      gap: 14px;
    }

    .preview-info img {
      width: 68px;
      height: 68px;
      object-fit: cover;
      border-radius: 10px;
      border: 1px solid var(--border);
    }

    .btn-primary {
      background: var(--primary);
      color: #ffffff;
      border: none;
      padding: 14px 26px;
      border-radius: var(--radius-md);
      font-size: 1rem;
      font-weight: 700;
      cursor: pointer;
      transition: background 0.2s, transform 0.1s;
    }

    .btn-primary:hover {
      background: var(--primary-hover);
    }

    .btn-primary:active {
      transform: scale(0.99);
    }

    .btn-primary:disabled {
      opacity: 0.6;
      cursor: not-allowed;
    }

    .status-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
      min-height: 28px;
    }

    .status-text {
      font-size: 0.95rem;
      color: var(--text-muted);
      font-weight: 500;
    }

    .loader {
      display: none;
      align-items: center;
      gap: 10px;
      color: var(--primary);
      font-weight: 600;
      font-size: 0.95rem;
    }

    .loader.visible {
      display: inline-flex;
    }

    .spinner {
      width: 18px;
      height: 18px;
      border: 2.5px solid #bfdbfe;
      border-top-color: var(--primary);
      border-radius: 50%;
      animation: spin 0.7s linear infinite;
    }

    @keyframes spin {
      to { transform: rotate(360deg); }
    }

    .results-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
      gap: 18px;
    }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 15px;
      overflow: hidden;
      box-shadow: var(--shadow-sm);
      transition: transform 0.2s ease, box-shadow 0.2s ease;
      display: flex;
      flex-direction: column;
    }

    .card:hover {
      transform: translateY(-4px);
      box-shadow: var(--shadow-md);
    }

    .card-img-wrap {
      width: 100%;
      height: 195px;
      background: #f1f5f9;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
    }

    .card-img-wrap img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }

    .card-body {
      padding: 14px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }

    .card-top {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
    }

    .class-tag {
      font-weight: 700;
      font-size: 0.98rem;
      color: var(--text-main);
      text-transform: capitalize;
    }

    .score-pill {
      background: #ecfdf5;
      color: #047857;
      border: 1px solid #a7f3d0;
      font-size: 0.8rem;
      font-weight: 700;
      padding: 2px 9px;
      border-radius: 999px;
      white-space: nowrap;
    }

    .meta-row {
      font-size: 0.8rem;
      color: var(--text-muted);
      display: flex;
      justify-content: space-between;
    }

    .empty-state {
      grid-column: 1 / -1;
      text-align: center;
      padding: 48px 20px;
      background: var(--surface);
      border: 1px dashed var(--border);
      border-radius: var(--radius-lg);
      color: var(--text-muted);
    }

    .error-banner {
      display: none;
      background: #fef2f2;
      color: #b91c1c;
      border: 1px solid #fecaca;
      padding: 12px 16px;
      border-radius: var(--radius-md);
      margin-bottom: 18px;
      font-size: 0.92rem;
    }

    .error-banner.visible {
      display: block;
    }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <span class="badge">CLIP + FAISS Visual Search</span>
      <h1>Visual Object Search</h1>
      <p>Find visually similar objects across the dataset using a text query or an uploaded image</p>
    </header>

    <section class="search-card">
      <div class="tabs-bar">
        <div class="tabs" role="tablist">
          <button class="tab-btn active" id="tab-text" onclick="switchTab('text')">Text Search</button>
          <button class="tab-btn" id="tab-image" onclick="switchTab('image')">Image Search</button>
        </div>

        <div class="topk-control">
          <label for="topK">Results:</label>
          <select id="topK">
            <option value="8">8</option>
            <option value="12" selected>12</option>
            <option value="20">20</option>
            <option value="32">32</option>
          </select>
        </div>
      </div>

      <!-- Text Search Panel -->
      <div class="panel active" id="panel-text">
        <form class="text-search-row" onsubmit="handleTextSearch(event)">
          <input
            type="text"
            id="queryInput"
            class="text-input"
            placeholder="Enter a description, e.g., dog, red car, person riding bicycle..."
            required
          />
          <button type="submit" class="btn-primary" id="textSearchBtn">Search Objects</button>
        </form>
        <div class="suggestions">
          <span>Quick examples:</span>
          <button type="button" class="chip" onclick="quickSearch('dog')">dog</button>
          <button type="button" class="chip" onclick="quickSearch('car')">car</button>
          <button type="button" class="chip" onclick="quickSearch('cat')">cat</button>
          <button type="button" class="chip" onclick="quickSearch('bicycle')">bicycle</button>
          <button type="button" class="chip" onclick="quickSearch('chair')">chair</button>
        </div>
      </div>

      <!-- Image Search Panel -->
      <div class="panel" id="panel-image">
        <div
          class="dropzone"
          id="dropzone"
          onclick="document.getElementById('imageInput').click()"
        >
          <div class="dropzone-icon">🖼️</div>
          <strong>Click to choose an image or drag and drop here</strong>
          <p>Supports JPG, PNG, WEBP</p>
          <input type="file" id="imageInput" accept="image/*" hidden onchange="handleFileSelect(this.files[0])" />
        </div>

        <div class="preview-row" id="previewRow">
          <div class="preview-info">
            <img id="previewImg" src="" alt="Preview" />
            <div>
              <div id="fileName" style="font-weight: 700;"></div>
              <div style="font-size: 0.85rem; color: var(--text-muted);">Ready for visual similarity search</div>
            </div>
          </div>
          <button type="button" class="btn-primary" id="imageSearchBtn" onclick="handleImageSearch()">
            Find Similar Objects
          </button>
        </div>
      </div>
    </section>

    <div class="error-banner" id="errorBanner"></div>

    <div class="status-bar">
      <div class="status-text" id="statusText">Choose a search method above to get started</div>
      <div class="loader" id="loader">
        <div class="spinner"></div>
        <span>Searching vector index...</span>
      </div>
    </div>

    <main class="results-grid" id="resultsGrid">
      <div class="empty-state">
        Matching objects from the index will appear here with their cropped image, class label, and similarity score.
      </div>
    </main>
  </div>

  <script>
    let selectedFile = null;

    function switchTab(mode) {
      document.getElementById("tab-text").classList.toggle("active", mode === "text");
      document.getElementById("tab-image").classList.toggle("active", mode === "image");
      document.getElementById("panel-text").classList.toggle("active", mode === "text");
      document.getElementById("panel-image").classList.toggle("active", mode === "image");
      hideError();
    }

    function quickSearch(term) {
      document.getElementById("queryInput").value = term;
      runTextSearch(term);
    }

    function handleTextSearch(event) {
      event.preventDefault();
      const query = document.getElementById("queryInput").value.trim();
      if (!query) return;
      runTextSearch(query);
    }

    async function runTextSearch(query) {
      const topK = document.getElementById("topK").value;
      setLoading(true);
      hideError();

      try {
        const params = new URLSearchParams({ q: query, top_k: topK });
        const response = await fetch(`/api/search/text?${params.toString()}`);
        if (!response.ok) {
          const err = await response.json().catch(() => ({}));
          throw new Error(err.detail || "Text search request failed");
        }
        const data = await response.json();
        const results = Array.isArray(data) ? data : (data.results || []);
        renderResults(results, `Found ${results.length} results for "${query}"`);
      } catch (err) {
        showError(err.message);
      } finally {
        setLoading(false);
      }
    }

    const dropzone = document.getElementById("dropzone");
    dropzone.addEventListener("dragover", (e) => {
      e.preventDefault();
      dropzone.classList.add("dragover");
    });
    dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
    dropzone.addEventListener("drop", (e) => {
      e.preventDefault();
      dropzone.classList.remove("dragover");
      if (e.dataTransfer.files && e.dataTransfer.files[0]) {
        handleFileSelect(e.dataTransfer.files[0]);
      }
    });

    function handleFileSelect(file) {
      if (!file) return;
      selectedFile = file;
      document.getElementById("fileName").textContent = file.name;
      document.getElementById("previewImg").src = URL.createObjectURL(file);
      document.getElementById("previewRow").classList.add("visible");
      hideError();
    }

    async function handleImageSearch() {
      if (!selectedFile) return;
      const topK = document.getElementById("topK").value;
      setLoading(true);
      hideError();

      try {
        const formData = new FormData();
        formData.append("file", selectedFile);
        const response = await fetch(`/api/search/image?top_k=${encodeURIComponent(topK)}`, {
          method: "POST",
          body: formData
        });
        if (!response.ok) {
          const err = await response.json().catch(() => ({}));
          throw new Error(err.detail || "Image search request failed");
        }
        const data = await response.json();
        const results = Array.isArray(data) ? data : (data.results || []);
        renderResults(results, `Found ${results.length} visually similar objects`);
      } catch (err) {
        showError(err.message);
      } finally {
        setLoading(false);
      }
    }

    function renderResults(results, summaryText) {
      const grid = document.getElementById("resultsGrid");
      document.getElementById("statusText").textContent = summaryText;

      if (!results.length) {
        grid.innerHTML = `<div class="empty-state">No matching objects were found in the index.</div>`;
        return;
      }

      grid.innerHTML = results.map((item) => {
        const imgSrc = item.crop_url || item.crop_path || "";
        const label = item.class_name || "object";
        const score = typeof item.score === "number" ? `${(item.score * 100).toFixed(1)}%` : "";
        const idText = item.id !== undefined ? `#${item.id}` : "";

        return `
          <article class="card">
            <div class="card-img-wrap">
              <img src="${imgSrc}" alt="${label}" loading="lazy" />
            </div>
            <div class="card-body">
              <div class="card-top">
                <span class="class-tag">${label}</span>
                ${score ? `<span class="score-pill">${score}</span>` : ""}
              </div>
              <div class="meta-row">
                <span>ID: ${idText}</span>
                <span>CLIP Score</span>
              </div>
            </div>
          </article>
        `;
      }).join("");
    }

    function setLoading(isLoading) {
      document.getElementById("loader").classList.toggle("visible", isLoading);
      document.getElementById("textSearchBtn").disabled = isLoading;
      document.getElementById("imageSearchBtn").disabled = isLoading;
    }

    function showError(msg) {
      const banner = document.getElementById("errorBanner");
      banner.textContent = msg;
      banner.classList.add("visible");
    }

    function hideError() {
      document.getElementById("errorBanner").classList.remove("visible");
    }
  </script>
</body>
</html>
"""