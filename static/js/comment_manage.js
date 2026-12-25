(function () {
  'use strict';

  const csrfMeta = document.querySelector('meta[name="csrf-token"]');
  const csrfToken = csrfMeta ? csrfMeta.content : '';
  const body = document.body;

  const approveTpl = body.dataset.approveUrl || '';
  const rejectTpl  = body.dataset.rejectUrl  || '';
  const deleteTpl  = body.dataset.deleteUrl  || '';
  const replyTpl   = body.dataset.replyUrl   || '';
  const blockUrl   = body.dataset.blockUrl   || '';
  const unblockUrl = body.dataset.unblockUrl || '';

  const toastEl = document.getElementById('toast');

  function showToast(msg, type) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.className = 'toast ' + (type || 'success');
    toastEl.hidden = false;
    clearTimeout(showToast._t);
    showToast._t = setTimeout(function () { toastEl.hidden = true; }, 3000);
  }

  // /manage/comments/0/approve/  ->  /manage/comments/36/approve/
  function urlFor(template, id) {
    if (!template) return '';
    return template.replace(/\/0\//, '/' + id + '/');
  }

  async function postForm(url, data) {
    if (!url) throw new Error('URL نامعتبر است');

    const fd = new FormData();
    if (data) {
      for (const k in data) {
        if (Object.prototype.hasOwnProperty.call(data, k)) {
          fd.append(k, data[k]);
        }
      }
    }

    const res = await fetch(url, {
      method: 'POST',
      headers: { 'X-CSRFToken': csrfToken },
      body: fd,
      credentials: 'same-origin',
    });

    const ct = res.headers.get('content-type') || '';
    if (!ct.includes('application/json')) {
      throw new Error('پاسخ سرور JSON نیست (status ' + res.status + ') — URL: ' + url);
    }

    const json = await res.json();
    if (!res.ok && json && json.message) {
      throw new Error(json.message);
    }
    return json;
  }

  // ---- Filters ----
  const blogFilter = document.getElementById('blog-filter');
  const filterForm = document.getElementById('filter-form');

  if (blogFilter && filterForm) {
    blogFilter.addEventListener('change', function () {
      const params = new URLSearchParams();
      const statusInput = filterForm.querySelector('[name=status]');
      const qInput = filterForm.querySelector('[name=q]');

      if (statusInput && statusInput.value) params.set('status', statusInput.value);
      if (qInput && qInput.value.trim()) params.set('q', qInput.value.trim());
      if (blogFilter.value) params.set('blog', blogFilter.value);

      window.location.href = '?' + params.toString();
    });
  }

  // ---- Comment actions (event delegation) ----
  const commentsList = document.getElementById('comments-list');

  if (commentsList) {
    commentsList.addEventListener('click', async function (e) {
      const btn = e.target.closest('[data-act]');
      if (!btn) return;

      const card = btn.closest('.comment-card');
      if (!card) return;

      const id = card.dataset.id;
      const act = btn.dataset.act;

      try {
        if (act === 'approve') {
          const r = await postForm(urlFor(approveTpl, id), {});
          if (r.success) {
            showToast(r.message || 'تایید شد');
            setTimeout(function () { location.reload(); }, 600);
          } else {
            showToast(r.message || 'خطا', 'error');
          }
        }

        else if (act === 'reject') {
          const r = await postForm(urlFor(rejectTpl, id), {});
          if (r.success) {
            showToast(r.message || 'رد شد');
            setTimeout(function () { location.reload(); }, 600);
          } else {
            showToast(r.message || 'خطا', 'error');
          }
        }

        else if (act === 'delete') {
          if (!confirm('کامنت حذف شود؟')) return;
          const r = await postForm(urlFor(deleteTpl, id), {});
          if (r.success) {
            card.remove();
            showToast(r.message || 'حذف شد');
          } else {
            showToast(r.message || 'خطا', 'error');
          }
        }

        else if (act === 'reply') {
          const form = card.querySelector('.reply-form');
          if (!form) return;
          form.hidden = !form.hidden;
          if (!form.hidden) {
            const ta = form.querySelector('.reply-textarea');
            if (ta) ta.focus();
          }
        }

        else if (act === 'block') {
          const ip = card.dataset.ip;
          if (!ip) {
            showToast('این کامنت IP ندارد', 'error');
            return;
          }
          const modal = document.getElementById('block-modal');
          const ipVal = document.getElementById('block-ip-value');
          const ipDisp = document.getElementById('block-ip-display');
          if (ipVal) ipVal.value = ip;
          if (ipDisp) ipDisp.value = ip;
          if (modal) modal.hidden = false;
        }
      } catch (err) {
        console.error(err);
        showToast(err.message || 'خطای شبکه', 'error');
      }
    });
  }

  // ---- Send reply / cancel reply ----
  if (commentsList) {
    commentsList.addEventListener('click', async function (e) {
      const sendBtn = e.target.closest('.send-reply');
      const cancelBtn = e.target.closest('.cancel-reply');
      if (!sendBtn && !cancelBtn) return;

      const card = sendBtn
        ? sendBtn.closest('.comment-card')
        : cancelBtn.closest('.comment-card');
      if (!card) return;

      const form = card.querySelector('.reply-form');
      if (!form) return;

      if (cancelBtn) {
        form.hidden = true;
        return;
      }

      const textarea = form.querySelector('.reply-textarea');
      const text = textarea ? textarea.value.trim() : '';
      if (text.length < 2) {
        showToast('متن پاسخ خیلی کوتاه است.', 'error');
        return;
      }

      try {
        const id = card.dataset.id;
        const r = await postForm(urlFor(replyTpl, id), { body: text });
        if (r.success) {
          showToast(r.message || 'پاسخ ثبت شد');
          if (textarea) textarea.value = '';
          form.hidden = true;
          setTimeout(function () { location.reload(); }, 600);
        } else {
          showToast(r.message || 'خطا', 'error');
        }
      } catch (err) {
        console.error(err);
        showToast(err.message || 'خطای شبکه', 'error');
      }
    });
  }

  // ---- Block modal ----
  const modal = document.getElementById('block-modal');
  const cancelBlock = document.getElementById('cancel-block');
  const confirmBlock = document.getElementById('confirm-block');

  if (cancelBlock) {
    cancelBlock.addEventListener('click', function () {
      if (modal) modal.hidden = true;
    });
  }

  if (modal) {
    modal.addEventListener('click', function (e) {
      if (e.target === modal) modal.hidden = true;
    });
  }

  if (confirmBlock) {
    confirmBlock.addEventListener('click', async function () {
      try {
        const ipVal = document.getElementById('block-ip-value');
        const reasonEl = document.getElementById('block-reason');
        const daysEl = document.getElementById('block-days');

        const ip = ipVal ? ipVal.value : '';
        const reason = reasonEl ? reasonEl.value.trim() : '';
        const days = daysEl ? daysEl.value.trim() : '';

        if (!ip) {
          showToast('IP نامعتبر است', 'error');
          return;
        }

        const r = await postForm(blockUrl, { ip: ip, reason: reason, days: days });
        if (r.success) {
          showToast(r.message || 'مسدود شد');
          if (modal) modal.hidden = true;
          if (reasonEl) reasonEl.value = '';
          if (daysEl) daysEl.value = '';
          setTimeout(function () { location.reload(); }, 600);
        } else {
          showToast(r.message || 'خطا', 'error');
        }
      } catch (err) {
        console.error(err);
        showToast(err.message || 'خطای شبکه', 'error');
      }
    });
  }

  // ---- Unblock ----
  const blockedList = document.getElementById('blocked-list');

  if (blockedList) {
    blockedList.addEventListener('click', async function (e) {
      const btn = e.target.closest('[data-act="unblock"]');
      if (!btn) return;

      const item = btn.closest('.blocked-item');
      if (!item) return;

      const ip = item.dataset.ip;
      if (!ip) return;

      try {
        const r = await postForm(unblockUrl, { ip: ip });
        if (r.success) {
          item.remove();
          showToast(r.message || 'از بلاک خارج شد');
        } else {
          showToast(r.message || 'خطا', 'error');
        }
      } catch (err) {
        console.error(err);
        showToast(err.message || 'خطای شبکه', 'error');
      }
    });
  }

})();