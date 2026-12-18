(function () {
  'use strict';

  const API_URL = document.body.dataset.apiUrl || '/blog/api/';
  const DETAIL_URL_TEMPLATE = document.body.dataset.detailUrl || '/blog/__SLUG__/';

  const matrix = document.getElementById('articles-matrix');
  const loadingBox = document.getElementById('loading-box');
  const pagination = document.getElementById('pagination');
  const categoryTabs = document.getElementById('category-tabs');
  const searchForm = document.getElementById('search-form');
  const searchInput = document.getElementById('article-search');
  const articlesCol = document.getElementById('articles-col');

  if (!matrix || !loadingBox || !pagination) {
    console.warn('[blog_list.js] عناصر اصلی پیدا نشدند.');
    return;
  }

  const initialParams = new URLSearchParams(window.location.search);
  const state = {
    q: initialParams.get('q') || '',
    tag: initialParams.get('tag') || '',
    page: parseInt(initialParams.get('page') || '1', 10) || 1,
  };

  function showLoading() {
    loadingBox.hidden = false;
    matrix.classList.add('is-loading');
    pagination.style.display = 'none';
  }

  function hideLoading() {
    loadingBox.hidden = true;
    matrix.classList.remove('is-loading');
    pagination.style.display = '';
  }

  function escapeHtml(str) {
    if (str === null || str === undefined) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function scrollToArticles() {
    if (!articlesCol) return;

    const header = document.querySelector('.site-header');
    const headerHeight = header ? header.getBoundingClientRect().height : 0;
    const offset = headerHeight + 16;

    const top = articlesCol.getBoundingClientRect().top + window.pageYOffset - offset;

    window.scrollTo({
      top: Math.max(top, 0),
      behavior: 'smooth',
    });
  }

  function buildCard(blog) {
    const coverHtml = blog.cover
      ? `<div class="card-image-bg" style="background-image: url('${escapeHtml(blog.cover)}')"></div>`
      : '';
    const excerpt = blog.excerpt ? escapeHtml(blog.excerpt) : '...';
    const detailUrl = DETAIL_URL_TEMPLATE.replace('__SLUG__', encodeURIComponent(blog.slug));

    return `
      <a class="article-card hover-error" href="${detailUrl}">
        <div class="card-image">
          ${coverHtml}
          <span class="card-time"></span>
        </div>
        <div class="card-body">
          <div class="card-top">
            <div class="card-meta">
              <span class="author">${escapeHtml(blog.author)}</span>
              <span>${escapeHtml(blog.created_at)}</span>
            </div>
            <h3 class="card-title">${escapeHtml(blog.title)}</h3>
            <p class="card-excerpt">${excerpt}</p>
          </div>
          <div class="card-footer">
            <span class="card-read">
              مطالعه <span class="material-symbols-outlined">arrow_back</span>
            </span>
          </div>
        </div>
      </a>
    `;
  }

  function buildPagination(data) {
    if (!data.num_pages || data.num_pages <= 1) return '';

    let html = '';

    if (data.has_previous) {
      html += `<a class="page-btn prev" data-page="${data.previous_page}" href="#">
        <span class="material-symbols-outlined">chevron_right</span> قبلی
      </a>`;
    }

    (data.page_range || []).forEach((num) => {
      if (num === data.current_page) {
        html += `<button class="page-num active">${num}</button>`;
      } else if (num > data.current_page - 3 && num < data.current_page + 3) {
        html += `<a class="page-num" data-page="${num}" href="#">${num}</a>`;
      }
    });

    if (data.has_next) {
      html += `<a class="page-btn next" data-page="${data.next_page}" href="#">
        بعدی <span class="material-symbols-outlined">chevron_left</span>
      </a>`;
    }

    return html;
  }

  function render(data) {
    const blogs = data.blogs || [];

    if (blogs.length === 0) {
      const emptyMsg = state.q
        ? `برای «${escapeHtml(state.q)}» مقاله‌ای پیدا نکردیم.`
        : 'هنوز مقاله‌ای در این دسته منتشر نشده.';

      const resetBtn = (state.q || state.tag)
        ? `<a class="empty-reset" href="?">پاک کردن فیلترها</a>`
        : '';

      matrix.innerHTML = `
        <div class="empty-state">
          <span class="material-symbols-outlined empty-icon">search_off</span>
          <h3 class="empty-title">نتیجه‌ای پیدا نشد</h3>
          <p class="empty-text">${emptyMsg}</p>
          ${resetBtn}
        </div>
      `;
    } else {
      matrix.innerHTML = blogs.map(buildCard).join('');
    }

    pagination.innerHTML = buildPagination(data);
  }

  function updateUrl() {
    const params = new URLSearchParams();
    if (state.q) params.set('q', state.q);
    if (state.tag) params.set('tag', state.tag);
    if (state.page > 1) params.set('page', state.page);

    const qs = params.toString();
    const newUrl = window.location.pathname + (qs ? '?' + qs : '');
    window.history.pushState({}, '', newUrl);
  }

  async function fetchBlogs() {
    showLoading();

    const params = new URLSearchParams();
    if (state.q) params.set('q', state.q);
    if (state.tag) params.set('tag', state.tag);
    if (state.page > 1) params.set('page', state.page);

    try {
      const res = await fetch(`${API_URL}?${params.toString()}`, {
        headers: { 'X-Requested-With': 'XMLHttpRequest' },
      });
      if (!res.ok) throw new Error('Network error');
      const data = await res.json();
      render(data);
      updateUrl();
    } catch (err) {
      console.error(err);
      matrix.innerHTML = `
        <div class="empty-state">
          <span class="material-symbols-outlined empty-icon">error</span>
          <h3 class="empty-title">خطا در بارگذاری</h3>
          <p class="empty-text">لطفاً دوباره تلاش کنید.</p>
        </div>
      `;
      pagination.innerHTML = '';
    } finally {
      hideLoading();
    }
  }

  if (categoryTabs) {
    categoryTabs.addEventListener('click', (e) => {
      const tab = e.target.closest('.tab-btn');
      if (!tab) return;
      e.preventDefault();

      const tag = tab.dataset.tag || '';
      if (tag === state.tag) return;

      state.tag = tag;
      state.page = 1;

      categoryTabs.querySelectorAll('.tab-btn').forEach((t) => t.classList.remove('active'));
      tab.classList.add('active');

      fetchBlogs().then(() => {
        requestAnimationFrame(() => scrollToArticles());
      });
    });
  }

  if (searchForm) {
    searchForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const q = searchInput.value.trim();
      if (q === state.q) return;
      state.q = q;
      state.page = 1;
      fetchBlogs().then(() => {
        requestAnimationFrame(() => scrollToArticles());
      });
    });

    let debounceTimer;
    searchInput.addEventListener('input', () => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(() => {
        const q = searchInput.value.trim();
        if (q !== state.q) {
          state.q = q;
          state.page = 1;
          fetchBlogs();
        }
      }, 500);
    });
  }

  if (pagination) {
    pagination.addEventListener('click', (e) => {
      const link = e.target.closest('[data-page]');
      if (!link) return;
      e.preventDefault();

      const page = parseInt(link.dataset.page, 10);
      if (!page || page === state.page) return;

      state.page = page;
      fetchBlogs().then(() => {
        requestAnimationFrame(() => scrollToArticles());
      });
    });
  }

  window.addEventListener('popstate', () => {
    const params = new URLSearchParams(window.location.search);
    state.q = params.get('q') || '';
    state.tag = params.get('tag') || '';
    state.page = parseInt(params.get('page') || '1', 10) || 1;

    if (searchInput) searchInput.value = state.q;

    if (categoryTabs) {
      categoryTabs.querySelectorAll('.tab-btn').forEach((t) => {
        const isActive = (t.dataset.tag || '') === state.tag;
        t.classList.toggle('active', isActive);
      });
    }

    fetchBlogs().then(() => {
      requestAnimationFrame(() => scrollToArticles());
    });
  });
})();