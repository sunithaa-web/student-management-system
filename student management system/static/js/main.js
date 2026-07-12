/**
 * Student Management System — Main JavaScript
 * Handles: dark mode, sidebar, toasts, modals, live search, animations
 */

'use strict';

// ─── Dark Mode ────────────────────────────────────────────────
const THEME_KEY = 'sms_theme';

function applyTheme(theme) {
  document.documentElement.setAttribute('data-theme', theme);
  const icon = document.getElementById('themeIcon');
  if (icon) {
    icon.className = theme === 'dark' ? 'bi bi-sun-fill' : 'bi bi-moon-stars-fill';
  }
}

function toggleTheme() {
  const current = document.documentElement.getAttribute('data-theme') || 'light';
  const next = current === 'dark' ? 'light' : 'dark';
  localStorage.setItem(THEME_KEY, next);
  applyTheme(next);
}

// Apply saved theme immediately
(function () {
  const saved = localStorage.getItem(THEME_KEY) || 'light';
  applyTheme(saved);
})();

// ─── Sidebar Toggle ───────────────────────────────────────────
function initSidebar() {
  const sidebar = document.querySelector('.sidebar');
  const overlay = document.querySelector('.sidebar-overlay');
  const toggleBtn = document.querySelector('.sidebar-toggle');

  if (!sidebar) return;

  function openSidebar() {
    sidebar.classList.add('open');
    overlay && overlay.classList.add('show');
    document.body.style.overflow = 'hidden';
  }

  function closeSidebar() {
    sidebar.classList.remove('open');
    overlay && overlay.classList.remove('show');
    document.body.style.overflow = '';
  }

  toggleBtn && toggleBtn.addEventListener('click', () => {
    sidebar.classList.contains('open') ? closeSidebar() : openSidebar();
  });

  overlay && overlay.addEventListener('click', closeSidebar);
}

// ─── Toast Notifications ──────────────────────────────────────
function showToast(message, type = 'success', duration = 4000) {
  const container = document.getElementById('toastContainer') || createToastContainer();
  const icons = {
    success: 'bi-check-circle-fill',
    danger: 'bi-x-circle-fill',
    warning: 'bi-exclamation-triangle-fill',
    info: 'bi-info-circle-fill'
  };
  const colors = {
    success: '#10b981',
    danger: '#ef4444',
    warning: '#f59e0b',
    info: '#2563eb'
  };

  const toast = document.createElement('div');
  toast.className = 'toast-item';
  toast.innerHTML = `
    <i class="bi ${icons[type] || icons.info}" style="color:${colors[type]};font-size:18px;flex-shrink:0;"></i>
    <span style="flex:1;font-size:13.5px;">${escapeHtml(message)}</span>
    <button onclick="removeToast(this.parentElement)" style="background:none;border:none;cursor:pointer;font-size:16px;color:var(--text-muted);padding:0;margin-left:8px;">&times;</button>
  `;
  container.appendChild(toast);
  setTimeout(() => removeToast(toast), duration);
}

function removeToast(el) {
  if (!el || el.classList.contains('removing')) return;
  el.classList.add('removing');
  setTimeout(() => el.remove(), 300);
}

function createToastContainer() {
  const div = document.createElement('div');
  div.id = 'toastContainer';
  div.className = 'toast-container';
  document.body.appendChild(div);
  return div;
}

// ─── Delete Confirmation Modal ────────────────────────────────
function confirmDelete(studentId, studentName) {
  const existing = document.getElementById('deleteModal');
  if (existing) existing.remove();

  const overlay = document.createElement('div');
  overlay.className = 'modal-overlay';
  overlay.id = 'deleteModal';
  overlay.innerHTML = `
    <div class="modal-box">
      <div class="modal-icon"><i class="bi bi-trash3-fill"></i></div>
      <div class="modal-title">Delete Student</div>
      <div class="modal-body">
        Are you sure you want to permanently delete <strong>${escapeHtml(studentName)}</strong>?
        This action <strong>cannot be undone</strong>.
      </div>
      <div class="modal-actions">
        <button class="btn btn-outline" onclick="closeModal('deleteModal')">
          <i class="bi bi-x-lg"></i> Cancel
        </button>
        <form action="/students/${studentId}/delete" method="POST" style="display:inline;" onsubmit="showSpinner()">
          <button type="submit" class="btn btn-danger">
            <i class="bi bi-trash3-fill"></i> Delete
          </button>
        </form>
      </div>
    </div>
  `;
  overlay.addEventListener('click', (e) => {
    if (e.target === overlay) closeModal('deleteModal');
  });
  document.body.appendChild(overlay);
}

function closeModal(id) {
  const el = document.getElementById(id);
  if (el) {
    el.style.animation = 'fadeIn 0.2s ease reverse';
    setTimeout(() => el.remove(), 200);
  }
}

// ─── Spinner ──────────────────────────────────────────────────
function showSpinner() {
  const spinner = document.getElementById('spinnerOverlay');
  if (spinner) spinner.style.display = 'flex';
}

function hideSpinner() {
  const spinner = document.getElementById('spinnerOverlay');
  if (spinner) spinner.style.display = 'none';
}

// ─── Auto-dismiss Alerts ──────────────────────────────────────
function initAlerts() {
  document.querySelectorAll('.alert-modern').forEach(alert => {
    setTimeout(() => {
      alert.style.transition = 'all 0.4s ease';
      alert.style.opacity = '0';
      alert.style.transform = 'translateX(20px)';
      setTimeout(() => alert.remove(), 400);
    }, 5000);
  });

  document.querySelectorAll('.alert-close').forEach(btn => {
    btn.addEventListener('click', () => {
      const alert = btn.closest('.alert-modern');
      if (alert) {
        alert.style.opacity = '0';
        alert.style.transform = 'translateX(20px)';
        alert.style.transition = 'all 0.3s ease';
        setTimeout(() => alert.remove(), 300);
      }
    });
  });
}

// ─── Live Search (Topbar) ─────────────────────────────────────
function initTopbarSearch() {
  const input = document.getElementById('topbarSearch');
  const dropdown = document.getElementById('searchDropdown');
  if (!input || !dropdown) return;

  let debounceTimer;

  input.addEventListener('input', () => {
    clearTimeout(debounceTimer);
    const q = input.value.trim();
    if (q.length < 2) {
      dropdown.classList.remove('show');
      return;
    }
    debounceTimer = setTimeout(() => fetchSearchResults(q), 250);
  });

  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && input.value.trim()) {
      window.location.href = `/search?q=${encodeURIComponent(input.value.trim())}`;
    }
    if (e.key === 'Escape') {
      dropdown.classList.remove('show');
    }
  });

  document.addEventListener('click', (e) => {
    if (!input.closest('.topbar-search').contains(e.target)) {
      dropdown.classList.remove('show');
    }
  });
}

async function fetchSearchResults(q) {
  const dropdown = document.getElementById('searchDropdown');
  try {
    const res = await fetch(`/api/search?q=${encodeURIComponent(q)}`);
    const data = await res.json();
    renderSearchDropdown(data, q);
  } catch (e) {
    dropdown.classList.remove('show');
  }
}

function renderSearchDropdown(results, q) {
  const dropdown = document.getElementById('searchDropdown');
  if (!results.length) {
    dropdown.innerHTML = `<div style="padding:14px;text-align:center;color:var(--text-muted);font-size:13px;">No results found for "<strong>${escapeHtml(q)}</strong>"</div>`;
  } else {
    dropdown.innerHTML = results.map(s => `
      <a class="search-result-item" href="/students/${s.id}">
        <div class="result-avatar"><i class="bi bi-person-fill"></i></div>
        <div>
          <div class="result-name">${highlightMatch(s.name, q)}</div>
          <div class="result-meta">${escapeHtml(s.roll)} · ${escapeHtml(s.dept)}</div>
        </div>
      </a>
    `).join('');
  }
  dropdown.classList.add('show');
}

function highlightMatch(text, q) {
  const escaped = q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  return escapeHtml(text).replace(new RegExp(escaped, 'gi'), m => `<mark style="background:var(--primary-light);color:var(--primary);border-radius:3px;padding:0 2px;">${m}</mark>`);
}

// ─── Photo Upload Preview ─────────────────────────────────────
function initPhotoUpload() {
  const input = document.getElementById('photoInput');
  const preview = document.getElementById('photoPreview');
  const uploadIcon = document.getElementById('uploadIcon');
  if (!input) return;

  input.addEventListener('change', () => {
    const file = input.files[0];
    if (file && file.type.startsWith('image/')) {
      const reader = new FileReader();
      reader.onload = (e) => {
        if (preview) {
          preview.src = e.target.result;
          preview.style.display = 'block';
        }
        if (uploadIcon) uploadIcon.style.display = 'none';
      };
      reader.readAsDataURL(file);
    }
  });

  // Drag and drop
  const area = document.querySelector('.photo-upload-area');
  if (area) {
    area.addEventListener('dragover', e => { e.preventDefault(); area.classList.add('dragover'); });
    area.addEventListener('dragleave', () => area.classList.remove('dragover'));
    area.addEventListener('drop', e => {
      e.preventDefault();
      area.classList.remove('dragover');
      if (e.dataTransfer.files.length) {
        input.files = e.dataTransfer.files;
        input.dispatchEvent(new Event('change'));
      }
    });
  }
}

// ─── Auto-calculate Age from DOB ─────────────────────────────
function initDobAge() {
  const dobInput = document.getElementById('dobInput');
  const ageInput = document.getElementById('ageInput');
  if (!dobInput || !ageInput) return;

  dobInput.addEventListener('change', () => {
    const dob = new Date(dobInput.value);
    if (isNaN(dob)) return;
    const today = new Date();
    let age = today.getFullYear() - dob.getFullYear();
    const m = today.getMonth() - dob.getMonth();
    if (m < 0 || (m === 0 && today.getDate() < dob.getDate())) age--;
    ageInput.value = age >= 0 ? age : '';
  });
}

// ─── Stats Counter Animation ──────────────────────────────────
function animateCounters() {
  document.querySelectorAll('[data-count]').forEach(el => {
    const target = parseInt(el.dataset.count, 10);
    let current = 0;
    const step = Math.ceil(target / 40);
    const timer = setInterval(() => {
      current = Math.min(current + step, target);
      el.textContent = current.toLocaleString();
      if (current >= target) clearInterval(timer);
    }, 30);
  });
}

// ─── Department Bar Animation ─────────────────────────────────
function animateDeptBars() {
  const bars = document.querySelectorAll('.dept-fill');
  bars.forEach(bar => {
    const width = bar.dataset.width || '0%';
    setTimeout(() => { bar.style.width = width; }, 200);
  });
}

// ─── Table Sort Indicators ────────────────────────────────────
function initTableSort() {
  const url = new URL(window.location.href);
  const currentSort = url.searchParams.get('sort');
  const currentOrder = url.searchParams.get('order') || 'asc';

  document.querySelectorAll('.sortable-th').forEach(th => {
    const col = th.dataset.col;
    if (col === currentSort) {
      th.classList.add('sorted');
      const icon = th.querySelector('.sort-icon');
      if (icon) icon.className = `bi bi-arrow-${currentOrder === 'asc' ? 'up' : 'down'} sort-icon`;
    }
    th.addEventListener('click', () => {
      const newOrder = (col === currentSort && currentOrder === 'asc') ? 'desc' : 'asc';
      url.searchParams.set('sort', col);
      url.searchParams.set('order', newOrder);
      url.searchParams.set('page', 1);
      window.location.href = url.toString();
    });
  });
}

// ─── Keyboard Shortcuts ───────────────────────────────────────
function initKeyboardShortcuts() {
  document.addEventListener('keydown', (e) => {
    // Alt + S = Go to students
    if (e.altKey && e.key === 's') { e.preventDefault(); window.location.href = '/students'; }
    // Alt + A = Add student
    if (e.altKey && e.key === 'a') { e.preventDefault(); window.location.href = '/students/add'; }
    // Alt + F = Focus search
    if (e.altKey && e.key === 'f') {
      e.preventDefault();
      const s = document.getElementById('topbarSearch');
      if (s) { s.focus(); s.select(); }
    }
    // Escape = close modals
    if (e.key === 'Escape') {
      document.querySelectorAll('.modal-overlay').forEach(m => m.remove());
    }
  });
}

// ─── Helper: Escape HTML ──────────────────────────────────────
function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

// ─── Export CSV ───────────────────────────────────────────────
function exportCSV() {
  showSpinner();
  window.location.href = '/export/csv';
  setTimeout(hideSpinner, 2000);
}

// ─── Print Student ────────────────────────────────────────────
function printStudent() {
  window.print();
}

// ─── Toggle Student Status ────────────────────────────────────
async function toggleStatus(studentId, btn) {
  try {
    const res = await fetch(`/api/students/${studentId}/toggle-status`, { method: 'POST' });
    const data = await res.json();
    const badge = document.getElementById(`status-badge-${studentId}`);
    if (badge) {
      badge.textContent = data.status;
      badge.className = `badge-pill badge-${data.status.toLowerCase()}`;
    }
    btn.title = data.status === 'Active' ? 'Deactivate' : 'Activate';
    showToast(`Status updated to ${data.status}`, 'success');
  } catch (e) {
    showToast('Failed to update status', 'danger');
  }
}

// ─── Search Page: Live Filter ─────────────────────────────────
function initSearchFilter() {
  const input = document.getElementById('searchPageInput');
  if (!input) return;

  input.addEventListener('input', () => {
    const q = input.value.toLowerCase().trim();
    document.querySelectorAll('.student-row').forEach(row => {
      const text = row.textContent.toLowerCase();
      row.style.display = text.includes(q) ? '' : 'none';
    });
    const visible = document.querySelectorAll('.student-row:not([style*="none"])').length;
    const counter = document.getElementById('searchCount');
    if (counter) counter.textContent = `${visible} student${visible !== 1 ? 's' : ''} found`;
  });
}

// ─── Page Load Init ───────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  initSidebar();
  initAlerts();
  initTopbarSearch();
  initPhotoUpload();
  initDobAge();
  animateCounters();
  animateDeptBars();
  initTableSort();
  initKeyboardShortcuts();
  initSearchFilter();

  // Show any server flash messages as toasts too
  document.querySelectorAll('[data-flash-type]').forEach(el => {
    showToast(el.dataset.flashMsg, el.dataset.flashType);
  });

  // Add page animation
  const content = document.querySelector('.page-content');
  if (content) content.classList.add('page-animate');
});
