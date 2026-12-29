const email = document.querySelector("#email");
const address = email.textContent.trim();

function copyFromField() {
  const field = document.createElement("textarea");
  const previousFocus = document.activeElement;
  field.value = address;
  field.readOnly = true;
  field.style.cssText = "position:fixed;top:0;left:0;opacity:0";
  document.body.append(field);

  try {
    field.select();
    field.setSelectionRange(0, address.length);
    return document.execCommand("copy");
  } catch {
    return false;
  } finally {
    field.remove();
    previousFocus.focus({ preventScroll: true });
  }
}

const contactStatus = document.querySelector("#copy-status");
for (const control of document.querySelectorAll("[data-copy-email]")) {
  const status = document.getElementById(control.getAttribute("aria-describedby"));
  const label = control.textContent;
  let reset;
  control.hidden = false;

  control.addEventListener("click", async (event) => {
    event.preventDefault();
    let copied;
    try {
      await navigator.clipboard.writeText(address);
      copied = true;
    } catch {
      copied = copyFromField();
    }

    clearTimeout(reset);
    if (copied) {
      control.textContent = "已复制 ✓";
      contactStatus.textContent = "";
      status.textContent = "邮箱已复制";
      reset = setTimeout(() => {
        control.textContent = label;
        status.textContent = "";
      }, 2000);
      return;
    }

    control.textContent = label;
    status.textContent = "";
    email.focus({ preventScroll: true });
    email.scrollIntoView({ block: "center" });
    const selection = window.getSelection();
    const range = document.createRange();
    range.selectNodeContents(email);
    selection.removeAllRanges();
    selection.addRange(range);
    contactStatus.textContent = "请手动复制所选邮箱";
  });
}

if (/MicroMessenger|Lark|Feishu/i.test(navigator.userAgent)) {
  for (const note of document.querySelectorAll(".webview-note")) {
    note.hidden = false;
  }
}
