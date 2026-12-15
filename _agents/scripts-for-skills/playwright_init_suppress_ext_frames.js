/**
 * playwright_init_suppress_ext_frames.js
 *
 * Passed to `@playwright/mcp --extension --init-script ...` so it runs EXCLUSIVELY
 * inside Playwright-controlled tabs (zero effect on the user's personal Chrome tabs).
 *
 * Root cause prevented:
 *   When Chrome extension NordPass (eiaeiblijfjekdanodkjadfinkhbfgcd) detects focus on
 *   a form input, it mounts `<nordpass-frame>` containing a closed shadow iframe to
 *   `chrome-extension://.../biometrics.html`. Chromium's security policy immediately
 *   detaches `chrome.debugger` whenever a tab mounts a `chrome-extension://` frame,
 *   leaving the tab orphaned in Chrome and forcing Playwright to spawn duplicate tabs.
 *
 * Mechanism (100% passive, zero impact on user's own Chrome tabs):
 *   1. Marks every <input>, <textarea>, <select> (including dynamically added SPA nodes
 *      and open shadow roots) with NordPass's native opt-out attribute `data-np-skip="true"`.
 *   2. Inserts an inert, hidden `<nordpass-frame>` sentinel (no iframe, no shadowRoot) so
 *      NordPass's `if (document.querySelector('nordpass-frame')) return Promise.resolve()`
 *      guard short-circuits before creating any `chrome-extension://.../biometrics.html` iframe.
 */
(() => {
  if (globalThis.__pwSuppressExtFramesInstalled) return;
  globalThis.__pwSuppressExtFramesInstalled = true;

  const FIELD_SELECTOR = "input, textarea, select";

  const markNode = (node) => {
    if (!node || node.nodeType !== 1) return;
    const el = node;
    const tag = el.tagName;
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") {
      if (!el.hasAttribute("data-np-skip")) {
        el.setAttribute("data-np-skip", "true");
      }
    }
    if (typeof el.querySelectorAll === "function") {
      const fields = el.querySelectorAll(FIELD_SELECTOR);
      for (let i = 0; i < fields.length; i++) {
        if (!fields[i].hasAttribute("data-np-skip")) {
          fields[i].setAttribute("data-np-skip", "true");
        }
      }
    }
    if (el.shadowRoot) {
      markRoot(el.shadowRoot);
    }
  };

  const observedRoots = new WeakSet();

  const markRoot = (root) => {
    if (!root || observedRoots.has(root)) return;
    observedRoots.add(root);
    try {
      const fields = root.querySelectorAll(FIELD_SELECTOR);
      for (let i = 0; i < fields.length; i++) {
        if (!fields[i].hasAttribute("data-np-skip")) {
          fields[i].setAttribute("data-np-skip", "true");
        }
      }
      const mo = new MutationObserver((mutations) => {
        for (let i = 0; i < mutations.length; i++) {
          const added = mutations[i].addedNodes;
          for (let j = 0; j < added.length; j++) {
            markNode(added[j]);
          }
        }
        ensureSentinel();
      });
      mo.observe(root, { childList: true, subtree: true });
    } catch {
      // ignore cross-origin or restricted roots
    }
  };

  const ensureSentinel = () => {
    try {
      if (!document.documentElement) return;
      if (document.querySelector("nordpass-frame")) return;
      const sentinel = document.createElement("nordpass-frame");
      sentinel.setAttribute("data-playwright-sentinel", "1");
      sentinel.setAttribute("aria-hidden", "true");
      sentinel.hidden = true;
      sentinel.style.cssText =
        "display:none!important;width:0!important;height:0!important;position:fixed!important;pointer-events:none!important;";
      document.documentElement.appendChild(sentinel);
    } catch {
      // ignore before documentElement exists
    }
  };

  // Intercept open shadow roots created later by Angular/WebComponents (e.g. PostFinance fpui)
  try {
    const origAttachShadow = Element.prototype.attachShadow;
    Element.prototype.attachShadow = function (init) {
      const sr = origAttachShadow.call(this, init);
      if (sr) markRoot(sr);
      return sr;
    };
  } catch {
    // ignore if non-configurable
  }

  // Run immediately at document_start and again at DOMContentLoaded
  ensureSentinel();
  markRoot(document);
  document.addEventListener(
    "DOMContentLoaded",
    () => {
      ensureSentinel();
      markRoot(document);
      markNode(document.documentElement);
    },
    { once: true }
  );
})();
