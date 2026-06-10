/* Municipal CMS — Main JS */

// ── Notification dropdown toggle ──
document.addEventListener('DOMContentLoaded', function () {

  // Generic dropdown toggle
  document.querySelectorAll('[data-toggle="dropdown"]').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      var target = document.querySelector(btn.dataset.target);
      if (target) target.classList.toggle('open');
    });
  });

  // Close all dropdowns on outside click
  document.addEventListener('click', function () {
    document.querySelectorAll('.dropdown-menu.open').forEach(function (m) {
      m.classList.remove('open');
    });
  });

  // ── Auto-dismiss alerts ──
  document.querySelectorAll('.alert[data-auto-dismiss]').forEach(function (el) {
    var delay = parseInt(el.dataset.autoDismiss || '4000', 10);
    setTimeout(function () {
      el.style.transition = 'opacity 0.4s, transform 0.4s';
      el.style.opacity = '0';
      el.style.transform = 'translateY(-8px)';
      setTimeout(function () { el.remove(); }, 400);
    }, delay);
  });

  // ── Mark notification read via AJAX ──
  document.querySelectorAll('.js-notif-read').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var pk = btn.dataset.pk;
      var csrfToken = getCookie('csrftoken');
      fetch('/complaints/notifications/' + pk + '/read/', {
        method: 'POST',
        headers: { 'X-CSRFToken': csrfToken, 'Content-Type': 'application/json' }
      }).then(function () {
        var badge = document.querySelector('.notif-badge');
        var item = btn.closest('.notif-item');
        if (item) {
          item.style.opacity = '0.5';
          item.style.pointerEvents = 'none';
        }
        if (badge) {
          var count = parseInt(badge.textContent, 10) - 1;
          if (count <= 0) badge.remove();
          else badge.textContent = count;
        }
      });
    });
  });

  // ── Track complaint: clear form on new search ──
  var trackForm = document.querySelector('.js-track-form');
  if (trackForm) {
    trackForm.addEventListener('submit', function () {
      // Let the form submit normally; just remove old result if visible
    });
  }

  // ── Confirm dialogs on danger buttons ──
  document.querySelectorAll('[data-confirm]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      if (!confirm(el.dataset.confirm)) e.preventDefault();
    });
  });

  // ── File input label update ──
  document.querySelectorAll('input[type="file"]').forEach(function (input) {
    input.addEventListener('change', function () {
      var label = document.querySelector('label[for="' + input.id + '"] .file-name');
      if (label && input.files[0]) label.textContent = input.files[0].name;
    });
  });

  // ── Rating stars (feedback form) ──
  var ratingInputs = document.querySelectorAll('.rating-input input[type="radio"]');
  ratingInputs.forEach(function (inp) {
    inp.addEventListener('change', function () {
      var val = parseInt(inp.value, 10);
      document.querySelectorAll('.rating-star').forEach(function (star, idx) {
        star.classList.toggle('active', idx < val);
      });
    });
  });

  // ── Progress bar width from data attribute ──
  document.querySelectorAll('.progress-fill[data-width]').forEach(function (el) {
    el.style.width = el.dataset.width + '%';
  });

});

// ── CSRF cookie helper ──
function getCookie(name) {
  var value = '; ' + document.cookie;
  var parts = value.split('; ' + name + '=');
  if (parts.length === 2) return parts.pop().split(';').shift();
  return '';
}

// ── Copy to clipboard ──
function copyToClipboard(text, btn) {
  navigator.clipboard.writeText(text).then(function () {
    if (btn) {
      var orig = btn.innerHTML;
      btn.innerHTML = '<i class="fas fa-check"></i>';
      setTimeout(function () { btn.innerHTML = orig; }, 1500);
    }
  });
}
