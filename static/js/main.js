// =====================================
// DAIRY MS — MAIN JS (shared utilities)
// =====================================

// Highlight active nav item (already handled via Jinja, but fallback here)
document.querySelectorAll('.nav-item').forEach(link => {
  if (link.href === window.location.href) {
    link.classList.add('active');
  }
});

// Generic fetch helper with error handling
async function apiFetch(url, options = {}) {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...options
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

// Format currency in Indian style
function formatINR(amount) {
  return '₹' + Number(amount).toLocaleString('en-IN');
}

// Format date nicely
function formatDate(dateStr) {
  if (!dateStr) return '—';
  const d = new Date(dateStr);
  return d.toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
}
