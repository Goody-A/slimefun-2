const grid = document.getElementById("guide-grid");

const backButton = document.getElementById("guide-back-btn")
const titleElement = document.getElementById("guide-title-text")

const prevButton = document.getElementById("prev-page");
const nextButton = document.getElementById("next-page");
const pageIndicator = document.getElementById("page-indicator");

const historyStack = []
const ITEMS_PER_PAGE = 36;

let currentItems = [];
let currentPage = 1;

backButton.hidden = true

const loadingOverlay = document.getElementById("guide-loading");
function showLoading() {
    if (loadingOverlay) loadingOverlay.hidden = false;
}

function hideLoading() {
    if (loadingOverlay) loadingOverlay.hidden = true;
}

const emptyState = document.getElementById("guide-empty");

function showEmpty() {
    if (emptyState) emptyState.hidden = false;
}

function hideEmpty() {
    if (emptyState) emptyState.hidden = true;
}


async function openNode(type, id) {
    showLoading();
    try {
        const response = await fetch(
            `${grid.dataset.apiUrl}?type=${type}&id=${id}`
        );
        if (!response.ok) {
            throw new Error("خطا در دریافت اطلاعات");
        }
        const data = await response.json();
        historyStack.push({
            items: currentItems,
            page: currentPage,
            title: titleElement.textContent
        });
        backButton.hidden = false;
        titleElement.textContent = data.title;
        currentItems = data.items.map(item => ({
            ...item,
            type: data.type === "categories" ? "category" : "item"
        }));
        currentPage = 1;
        renderPage();
    } catch (error) {
        console.error(error);
        alert("دریافت اطلاعات با مشکل مواجه شد.");
    } finally {
        hideLoading();
    }
}

function goBack() {
    const previousPage = historyStack.pop();
    if (!previousPage) return;
    currentItems = previousPage.items;
    currentPage = previousPage.page;
    titleElement.textContent = previousPage.title;
    renderPage();
    if (historyStack.length === 0) { backButton.hidden = true; }
}

backButton.addEventListener("click", goBack);

grid.addEventListener("click", (event) => {
    const slot = event.target.closest(".sf-slot");
    if (!slot || !grid.contains(slot)) return;

    const { type, id, description, slug } = slot.dataset;

    // آیتم‌هایی که صفحه اختصاصی دارن → برو به detail
    if (type === "item" && slot.dataset.page === "1" && slug?.trim()) {
        const url = grid.dataset.itemUrlTemplate.replace(
            "__slug__",
            encodeURIComponent(slug)
        );
        window.location.href = url;
        return;
    }

    // کتگوری → باز کردن زیرشاخه
    if (type === "category") {
        openNode(type, id);
    }
});

document.addEventListener('DOMContentLoaded', () => {
    const tooltip = document.getElementById('minecraft-lore-box');

    if (!grid || !tooltip) return;

    const loreTitle = document.getElementById('lore-title');
    const lorePersianName = document.getElementById('lore-persian-name');
    const loreDesc = document.getElementById('lore-desc');
    const loreEnergy = document.getElementById('lore-energy');

    function hideTooltip() {
        tooltip.classList.remove('visible');
    }

    function positionTooltip(e) {
        const rect = tooltip.parentElement.getBoundingClientRect();

        let x = e.clientX - rect.left - 240;
        let y = e.clientY - rect.top + 15;

        if (x < 10) {
            x = e.clientX - rect.left + 20;
        }

        tooltip.style.left = `${x}px`;
        tooltip.style.top = `${y}px`;
    }

    // نمایش Tooltip برای تمام آیتم‌ها، حتی آیتم‌های جدید
    grid.addEventListener('pointerover', (e) => {
        const slot = e.target.closest('.sf-slot');

        if (!slot || !grid.contains(slot)) return;

        if (slot.contains(e.relatedTarget)) return;

        loreTitle.textContent = slot.dataset.title || '';
        lorePersianName.textContent = slot.dataset.lore_persian_name || '';

        // توضیحات: اول short_desc، بعد desc، بعد description
        loreDesc.textContent =
            slot.dataset.short_desc ||
            slot.dataset.desc ||
            slot.dataset.description ||
            '';

        // خط انرژی: انرژی یا "اطلاعات بیشتر"
        const energyLines = [];
        if (slot.dataset.energy) energyLines.push(`مصرف / تولید : ${slot.dataset.energy}`);
        if (slot.dataset.buffer) energyLines.push(`ظرفیت داخلی  آیتم : ${slot.dataset.buffer}`);
        if (slot.dataset.capacity) energyLines.push(`ظرفیت: ${slot.dataset.capacity}`);

        if (slot.dataset.type === "item" && slot.dataset.page === "1") {
            energyLines.push('اطلاعات بیشتر+');
        }

        loreEnergy.innerHTML = energyLines
            .map(line => `<div class="lore-energy-line">${line}</div>`)
            .join('');

        tooltip.classList.add('visible');
        positionTooltip(e);
    });

    // حرکت Tooltip همراه نشانگر
    grid.addEventListener('pointermove', (e) => {
        const slot = e.target.closest('.sf-slot');
        if (slot && grid.contains(slot)) {
            positionTooltip(e);
        }
    });

    // مخفی شدن هنگام خروج از آیتم
    grid.addEventListener('pointerout', (e) => {
        const slot = e.target.closest('.sf-slot');
        if (!slot || !grid.contains(slot)) return;
        if (slot.contains(e.relatedTarget)) return;
        hideTooltip();
    });

    // هنگام کلیک، Tooltip فوراً بسته شود
    grid.addEventListener('click', () => {
        hideTooltip();
    });
});


function renderPage() {
    const tooltip = document.getElementById('minecraft-lore-box');
    if (tooltip) tooltip.classList.remove('visible');

    const start = (currentPage - 1) * ITEMS_PER_PAGE;
    const end = start + ITEMS_PER_PAGE;
    const pageItems = currentItems.slice(start, end);
    grid.innerHTML = "";
    pageItems.forEach(item => {
        // محض احتیاط: اگه خالی بود رد کن
        if (!item) return;

        // اگر آیتم از HTML اولیه آمده باشد
        if (item instanceof HTMLElement) {
            grid.appendChild(item.cloneNode(true));
            return;
        }
        // اگر آیتم از API آمده باشد
        const slot = document.createElement("div");
        slot.className = "sf-slot";
        slot.dataset.type =
            item.type || (item.icon === "inventory_2" ? "item" : "category");
        slot.dataset.id = item.id;
        slot.dataset.title = item.name || "";
        slot.dataset.lore_persian_name = item.persian_name || "";
        slot.dataset.short_desc = item.short_description || "";
        slot.dataset.description = item.description || "";
        slot.dataset.slug = item.slug || "";
        slot.dataset.energy = item.energy || "";
        slot.dataset.buffer = item.buffer || "";
        slot.dataset.capacity = item.capacity || "";
        slot.dataset.is_electric = item.is_electric ? "1" : "";
        slot.dataset.page = item.page ? "1" : "";
        if (item.icon_url) {
            const img = document.createElement("img");
            img.src = item.icon_url;
            img.alt = item.name;
            img.className = "sf-icon";
            slot.appendChild(img);
        } else {
            const icon = document.createElement("span");
            icon.className = "material-symbols-outlined";
            icon.textContent = item.icon || "folder";
            slot.appendChild(icon);
        }
        grid.appendChild(slot);
    });
    // محاسبه تعداد صفحات
    const totalPages = Math.max(
        1,
        Math.ceil(currentItems.length / ITEMS_PER_PAGE)
    );
    // به‌روزرسانی شماره صفحه
    pageIndicator.textContent =
        `صفحه ${currentPage} از ${totalPages}`;
    // فعال و غیرفعال کردن دکمه‌ها
    prevButton.disabled = currentPage === 1;
    nextButton.disabled = currentPage === totalPages;

    if (currentItems.length === 0) {
        showEmpty();
    } else {
        hideEmpty();
    }
}

nextButton.addEventListener("click", () => {
    const totalPages = Math.ceil(currentItems.length / ITEMS_PER_PAGE);
    if (currentPage < totalPages) {
        currentPage++;
        renderPage();
    }
});

prevButton.addEventListener("click", () => {
    if (currentPage > 1) {
        currentPage--;
        renderPage();
    }
});

// دریافت اسلات‌های اولیه از HTML
currentItems = Array.from(grid.children).map(slot => {
    return slot.cloneNode(true);
});

currentPage = 1;

// نمایش صفحه اول
renderPage();

backButton.hidden = true;

// -------------------------search------------------------
let initialItems = [];
initialItems = currentItems.slice();

async function searchItems(query) {
    showLoading();
    try {
        const response = await fetch(`/api/search/?q=${encodeURIComponent(query)}`);
        if (!response.ok) throw new Error("خطا در جستجو");
        const data = await response.json();

        historyStack.push({
            items: currentItems,
            page: currentPage,
            title: titleElement.textContent
        });
        backButton.hidden = false;

        titleElement.textContent = `نتایج جستجو: "${query}"`;
        currentItems = data.items.map(item => ({ ...item, type: "item" }));
        currentPage = 1;
        renderPage();
    } catch (error) {
        console.error(error);
        alert("جستجو با مشکل مواجه شد.");
    } finally {
        hideLoading();
    }
}

document.addEventListener('DOMContentLoaded', () => {
    const searchInput = document.getElementById('search-input');
    if (!searchInput) return;
    let debounceTimer = null;
    searchInput.addEventListener('input', (e) => {
        const query = e.target.value.trim();
        clearTimeout(debounceTimer);
        if (query.length === 0) {
            historyStack.length = 0;
            backButton.hidden = true;
            currentItems = initialItems.slice();
            currentPage = 1;
            titleElement.textContent = "Slimefun Guide (کتابچه راهنما)";
            renderPage();
            return;
        }
        if (query.length < 3) return;
        debounceTimer = setTimeout(() => {
            searchItems(query);
        }, 400);
    });
    searchInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            clearTimeout(debounceTimer);
            const query = searchInput.value.trim();
            if (query.length === 0) return;
            searchItems(query);
        }
    });
});


// ------------------search load----------
document.addEventListener('DOMContentLoaded', () => {
    const params = new URLSearchParams(window.location.search);
    const q = params.get('q');
    if (!q) return;

    const searchInput = document.getElementById('search-input');
    if (searchInput) searchInput.value = q;

    searchItems(q);
});