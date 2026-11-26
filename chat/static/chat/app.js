const list = document.querySelector("#items");
if (list) {
  const box = document.querySelector("#scrollbox");
  const status = document.querySelector("#live");
  const form = document.querySelector("#composer");
  let polling = false;
  box.scrollTop = box.scrollHeight;

  async function poll() {
    if (polling) return;
    polling = true;
    try {
      const response = await fetch("/messages/?after_id=" + list.dataset.cursor, {cache: "no-store"});
      if (!response.ok) throw new Error();
      const batch = await response.json();
      const follow = box.scrollHeight - box.clientHeight - box.scrollTop < 65;
      if (batch.cursor > Number(list.dataset.cursor)) {
        document.querySelector("#empty")?.remove();
        // Фрагмент формирует серверный шаблон с экранированием пользовательского текста.
        list.insertAdjacentHTML("beforeend", batch.html);
        list.dataset.cursor = String(batch.cursor);
        if (follow) box.scrollTop = box.scrollHeight;
      }
      status.textContent = "Автообновление";
    } catch {
      status.textContent = "Ожидаем соединения";
    } finally {
      polling = false;
    }
  }
  setInterval(poll, 2000);
  if (form) {
    const button = form.querySelector("button");
    const error = document.querySelector("#error");
    const filename = document.querySelector("#file-name");
    form.elements.file.addEventListener("change", () => {
      filename.textContent = form.elements.file.files[0]?.name || "";
    });
    form.addEventListener("submit", async event => {
      event.preventDefault();
      if (button.disabled) return;
      const data = new FormData(form);
      if (!form.elements.text.value.trim() && !form.elements.file.files.length) {
        error.textContent = "Введите текст или прикрепите документ.";
        form.elements.text.focus();
        return;
      }
      button.disabled = true;
      form.elements.text.readOnly = true;
      form.elements.file.disabled = true;
      error.textContent = "";
      try {
        const response = await fetch(form.action, {method: "POST", body: data});
        if (!response.ok) {
          const result = await response.json().catch(() => ({}));
          throw new Error(result.error || "Отправка не удалась. Проверьте вход в аккаунт.");
        }
        form.reset();
        filename.textContent = "";
        box.scrollTop = box.scrollHeight;
        await poll();
      } catch (reason) {
        error.textContent = reason.message || "Проверьте соединение.";
      } finally {
        button.disabled = false;
        form.elements.text.readOnly = false;
        form.elements.file.disabled = false;
      }
    });
  }
}
