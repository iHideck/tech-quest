// 遊べる図の入口。ページの [data-playground="<名前>"] ごとに、assets/playgrounds/<名前>.js の mount(要素) を呼ぶ
const base = new URL("../playgrounds/", import.meta.url);
const mounted = new WeakSet();

async function mountAll() {
  for (const element of document.querySelectorAll("[data-playground]")) {
    if (mounted.has(element)) continue;
    mounted.add(element);
    try {
      const module = await import(new URL(`${element.dataset.playground}.js`, base));
      element.replaceChildren();
      element.classList.add("playground--ready");
      module.mount(element);
    } catch (error) {
      element.textContent = "図を読み込めませんでした。ページを開き直してください。";
      console.error(error);
    }
  }
}

if (window.document$) {
  window.document$.subscribe(mountAll);
} else {
  document.addEventListener("DOMContentLoaded", mountAll);
}
