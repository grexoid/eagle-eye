// A draggable divider between the description column and the mapping/matching column.
// Streamlit columns have fixed weights; this sets the width of the first column from the pointer and
// remembers it (localStorage). It finds the column pair by the "Description" header (.ee-head).
(() => {
  if (window.__eeSplitter) return;
  window.__eeSplitter = true;
  const KEY = "eagle-eye-split";
  const MIN = 18, MAX = 70; // percent of the width

  const columns = (block) => [...block.querySelectorAll(":scope > [data-testid='stColumn']")];
  const gapOf = (block) => parseFloat(getComputedStyle(block).columnGap) || 32;

  function apply(block, percent) {
    const [left, right] = columns(block);
    if (!left || !right) return;
    const gap = gapOf(block);
    const set = (el, prop, value) => el.style.setProperty(prop, value, "important");
    set(left, "flex", `0 0 calc(${percent}% - ${gap / 2}px)`);
    set(left, "width", `calc(${percent}% - ${gap / 2}px)`);
    set(left, "min-width", "0");
    set(right, "flex", "1 1 0");
    set(right, "width", "auto");
    set(right, "min-width", "0");
  }

  function place(block, handle) {
    const [left] = columns(block);
    if (!left) return;
    handle.style.left = `${left.offsetLeft + left.offsetWidth + gapOf(block) / 2 - handle.offsetWidth / 2}px`;
  }

  function install() {
    const head = [...document.querySelectorAll(".ee-head")].find((e) => e.textContent.trim() === "Description");
    const block = head && head.closest("[data-testid='stHorizontalBlock']");
    if (!block) return;
    const saved = parseFloat(localStorage.getItem(KEY));
    let handle = block.querySelector(":scope > .ee-splitter");
    if (!handle) {
      block.style.position = "relative";
      handle = document.createElement("div");
      handle.className = "ee-splitter";
      handle.title = "Drag to change the width of the description";
      handle.addEventListener("mousedown", (down) => {
        down.preventDefault();
        document.body.classList.add("ee-dragging"); // keeps the component iframes from taking the mouse
        const move = (e) => {
          const box = block.getBoundingClientRect();
          const percent = Math.min(MAX, Math.max(MIN, ((e.clientX - box.left) / box.width) * 100));
          localStorage.setItem(KEY, String(percent));
          apply(block, percent);
          place(block, handle);
        };
        const up = () => {
          document.body.classList.remove("ee-dragging");
          document.removeEventListener("mousemove", move);
          document.removeEventListener("mouseup", up);
        };
        document.addEventListener("mousemove", move);
        document.addEventListener("mouseup", up);
      });
      handle.addEventListener("dblclick", () => { // back to the default widths
        localStorage.removeItem(KEY);
        columns(block).forEach((c) => ["flex", "width", "min-width"].forEach((p) => c.style.removeProperty(p)));
        place(block, handle);
      });
      block.appendChild(handle);
    }
    if (!Number.isNaN(saved)) apply(block, saved);
    place(block, handle);
  }

  let queued = false;
  const schedule = () => {
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => { queued = false; install(); });
  };
  new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true });
  window.addEventListener("resize", schedule);
  schedule();
})();
