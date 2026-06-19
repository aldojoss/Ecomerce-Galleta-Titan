const $ = (selector, scope = document) => scope.querySelector(selector);
const $$ = (selector, scope = document) => Array.from(scope.querySelectorAll(selector));

let lastQuote = null;
let quoteTimer = null;

function setMessage(node, type, text) {
  if (!node) return;
  node.className = `form-message is-${type}`;
  node.textContent = text;
}

function clearMessage(node) {
  if (!node) return;
  node.className = 'form-message';
  node.textContent = '';
}

function getPrototypeMeta(productId) {
  const source = $(`[data-prototype="${productId}"]`);
  return {
    id: productId,
    name: source?.dataset.name || 'Galleta Titán Original',
    tag: source?.dataset.tag || 'Prototipo real',
    accent: source?.dataset.accent || '#0c4f9d',
  };
}

function updateProgress() {
  const steps = $$('.checkout-progress span');
  const nameReady = ($("input[name='customer_name']")?.value || '').trim().length >= 3;
  const phoneReady = ($("input[name='phone']")?.value || '').trim().length >= 8;

  steps[0]?.classList.add('is-active');
  steps[1]?.classList.toggle('is-active', Boolean(lastQuote));
  steps[2]?.classList.toggle('is-active', nameReady && phoneReady);
}

function setSelectedPrototype(productId, shouldQuote = true) {
  const quoteProduct = $('#quoteProduct');
  const preorderProduct = $('#preorderProduct');
  const meta = getPrototypeMeta(productId);

  if (quoteProduct) quoteProduct.value = productId;
  if (preorderProduct) preorderProduct.value = productId;

  document.documentElement.style.setProperty('--active-accent', meta.accent);
  $('#builderPreview')?.style.setProperty('--active-accent', meta.accent);
  $('.preorder-panel')?.style.setProperty('--active-accent', meta.accent);
  $('.quote-panel')?.style.setProperty('--active-accent', meta.accent);

  $('#previewName').textContent = meta.name;
  $('#previewTag').textContent = meta.tag;
  $('#liveProductName').textContent = meta.name;

  $$('.prototype-pick, .builder-choice').forEach(button => {
    button.classList.toggle('is-selected', button.dataset.prototype === productId);
  });
  $$('[data-prototype-card]').forEach(card => {
    card.classList.toggle('is-selected', card.dataset.prototypeCard === productId);
  });

  if (shouldQuote) scheduleQuote();
}

function payloadFromForm(form) {
  return Object.fromEntries(new FormData(form).entries());
}

function renderQuote(data) {
  lastQuote = data;
  $('#resultUnits').textContent = `${data.singles} suelta(s)`;
  $('#resultPacks').textContent = `${data.packs} paquete(s)`;
  $('#resultBoxes').textContent = `${data.boxes} caja(s)`;
  $('#resultTotal').textContent = data.formatted_total;
  $('#liveTotal').textContent = data.formatted_total;
  $('#liveQuantity').textContent = `${data.quantity} unidades · ${summaryLabel(data)}`;
  $('#preorderQuantity').value = data.quantity;
  updateProgress();
}

function summaryLabel(data) {
  const parts = [];
  if (data.boxes) parts.push(`${data.boxes} caja(s)`);
  if (data.packs) parts.push(`${data.packs} pack(s)`);
  if (data.singles) parts.push(`${data.singles} unidad(es)`);
  return parts.join(' + ') || 'pedido individual';
}

async function fetchQuote() {
  const quoteForm = $('#quoteForm');
  if (!quoteForm) return;

  const payload = payloadFromForm(quoteForm);
  const response = await fetch('/cotizar', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.error || 'No se pudo calcular la cotización.');
  }

  renderQuote(data);
}

function scheduleQuote() {
  clearTimeout(quoteTimer);
  quoteTimer = setTimeout(() => {
    fetchQuote().catch(error => {
      console.warn(error.message);
    });
  }, 180);
}

function celebrate() {
  const burst = $('#celebrationBurst');
  if (!burst) return;

  const colors = ['#bdefff', '#35b9f2', '#0a58b8', '#003b88'];
  burst.innerHTML = '';

  for (let i = 0; i < 24; i += 1) {
    const piece = document.createElement('span');
    piece.style.left = `${8 + Math.random() * 84}%`;
    piece.style.top = `${Math.random() * 18}%`;
    piece.style.background = colors[i % colors.length];
    piece.style.animationDelay = `${Math.random() * 180}ms`;
    burst.appendChild(piece);
  }

  burst.classList.add('is-active');
  setTimeout(() => burst.classList.remove('is-active'), 1100);
}

function setupCatalogFilters() {
  const search = $('#catalogSearch');
  const filters = $$('.catalog-filter');
  const cards = $$('[data-catalog-card]');
  let activeFilter = 'todos';

  const applyFilters = () => {
    const query = (search?.value || '').trim().toLowerCase();

    cards.forEach(card => {
      const text = card.textContent.toLowerCase();
      const category = card.dataset.category || '';
      const availability = card.dataset.availability || '';
      const matchesText = !query || text.includes(query);
      const matchesFilter =
        activeFilter === 'todos' ||
        category.includes(activeFilter) ||
        availability.includes(activeFilter);

      card.classList.toggle('is-hidden', !(matchesText && matchesFilter));
    });
  };

  search?.addEventListener('input', applyFilters);

  filters.forEach(button => {
    button.addEventListener('click', () => {
      activeFilter = button.dataset.filter || 'todos';
      filters.forEach(item => item.classList.toggle('is-active', item === button));
      applyFilters();
    });
  });
}

document.addEventListener('DOMContentLoaded', () => {
  const nav = $('#mainNav');
  const quoteForm = $('#quoteForm');
  const preorderForm = $('#preorderForm');
  const preorderMessage = $('#preorderMessage');
  const contactForm = $('#contactForm');
  const contactMessage = $('#contactMessage');
  const scrollTarget = document.body.dataset.scrollTo;

  if (scrollTarget) {
    setTimeout(() => {
      document.getElementById(scrollTarget)?.scrollIntoView({ behavior: 'smooth' });
    }, 150);
  }

  if ('IntersectionObserver' in window) {
    const revealObserver = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          revealObserver.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });

    $$('.reveal').forEach(element => revealObserver.observe(element));
  } else {
    $$('.reveal').forEach(element => element.classList.add('visible'));
  }

  const updateNav = () => {
    nav?.classList.toggle('is-scrolled', window.scrollY > 16);
  };
  updateNav();
  window.addEventListener('scroll', updateNav, { passive: true });

  $$('.nav-link').forEach(link => {
    link.addEventListener('click', () => {
      const collapse = $('#navMenu');
      if (collapse?.classList.contains('show') && window.bootstrap) {
        window.bootstrap.Collapse.getOrCreateInstance(collapse).hide();
      }
    });
  });

  $$('.campaign-tab').forEach(tabButton => {
    tabButton.addEventListener('click', () => {
      const target = tabButton.dataset.campaignTab;
      $$('.campaign-tab').forEach(button => {
        button.classList.toggle('is-active', button === tabButton);
      });
      $$('.campaign-panel').forEach(panel => {
        panel.classList.toggle('is-active', panel.dataset.campaignPanel === target);
      });
    });
  });

  setupCatalogFilters();

  const firstPrototype = $('.builder-choice')?.dataset.prototype || $('.prototype-pick')?.dataset.prototype;
  if (firstPrototype) setSelectedPrototype(firstPrototype, false);

  $$('.prototype-pick, .builder-choice').forEach(button => {
    button.addEventListener('click', () => {
      setSelectedPrototype(button.dataset.prototype);
      if (button.classList.contains('prototype-pick')) {
        $('#preorden')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
  });

  $('#quoteProduct')?.addEventListener('change', event => {
    setSelectedPrototype(event.target.value);
  });

  $('#preorderProduct')?.addEventListener('change', event => {
    setSelectedPrototype(event.target.value);
  });

  $$('.stepper-btn').forEach(button => {
    button.addEventListener('click', () => {
      const quantity = $('#quoteQuantity');
      const nextValue = Math.max(1, Number(quantity.value || 1) + Number(button.dataset.step || 0));
      quantity.value = nextValue;
      $('#preorderQuantity').value = nextValue;
      scheduleQuote();
    });
  });

  $('#quoteQuantity')?.addEventListener('input', event => {
    const nextValue = Math.max(1, Number(event.target.value || 1));
    $('#preorderQuantity').value = nextValue;
    scheduleQuote();
  });

  quoteForm?.addEventListener('submit', async event => {
    event.preventDefault();
    const submitButton = $('button[type="submit"]', quoteForm);

    submitButton.disabled = true;
    submitButton.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Actualizando';

    try {
      await fetchQuote();
    } catch (error) {
      alert(error.message);
    } finally {
      submitButton.disabled = false;
      submitButton.innerHTML = '<i class="bi bi-arrow-clockwise"></i> Actualizar resumen';
    }
  });

  preorderForm?.addEventListener('input', updateProgress);
  preorderForm?.addEventListener('change', updateProgress);

  preorderForm?.addEventListener('submit', async event => {
    event.preventDefault();
    clearMessage(preorderMessage);

    const submitButton = $('button[type="submit"]', preorderForm);
    const payload = payloadFromForm(preorderForm);
    payload.quantity = $('#preorderQuantity')?.value || $('#quoteQuantity')?.value || '1';

    submitButton.disabled = true;
    submitButton.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Registrando';

    try {
      const response = await fetch('/preordenar', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await response.json();

      if (!response.ok) {
        const errors = data.errors?.join(' ') || 'No se pudo registrar el pedido.';
        throw new Error(errors);
      }

      setMessage(
        preorderMessage,
        'success',
        `Pedido ${data.order.order_id} registrado por C$${data.order.estimated_total.toFixed(2)}. Ya queda listo para seguimiento.`
      );
      celebrate();
      preorderForm.reset();
      $('#quoteQuantity').value = 5;
      $('#preorderQuantity').value = 5;
      setSelectedPrototype(firstPrototype, false);
      await fetchQuote();
    } catch (error) {
      setMessage(preorderMessage, 'error', error.message);
    } finally {
      submitButton.disabled = false;
      submitButton.innerHTML = '<i class="bi bi-send-check"></i> Registrar pedido';
      updateProgress();
    }
  });

  contactForm?.addEventListener('submit', async event => {
    event.preventDefault();
    const submitButton = contactForm.querySelector('button[type="submit"]');
    const payload = Object.fromEntries(new FormData(contactForm).entries());

    try {
      submitButton.disabled = true;
      submitButton.innerHTML = '<i class="bi bi-hourglass-split"></i> Enviando...';

      const response = await fetch('/contacto', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await response.json();

      if (!response.ok) {
        const errors = data.errors?.join(' ') || 'No se pudo registrar la consulta.';
        throw new Error(errors);
      }

      setMessage(
        contactMessage,
        'success',
        `Consulta ${data.contact.message_id} registrada. Queda lista para seguimiento.`
      );
      contactForm.reset();
    } catch (error) {
      setMessage(contactMessage, 'error', error.message);
    } finally {
      submitButton.disabled = false;
      submitButton.innerHTML = '<i class="bi bi-send"></i> Enviar consulta';
    }
  });

  fetchQuote().catch(error => console.warn(error.message));
  updateProgress();
});
