document.addEventListener("DOMContentLoaded", function () {

  /* ================= PARTICLES ================= */
  if (typeof particlesJS !== "undefined") {
    particlesJS("particles-js", {
      particles: {
        number: { value: 60 },
        color: { value: "#22c55e" },
        shape: { type: "circle" },
        opacity: { value: 0.5 },
        size: { value: 3 },
        line_linked: {
          enable: true,
          distance: 150,
          color: "#22c55e",
          opacity: 0.4,
          width: 1
        },
        move: {
          enable: true,
          speed: 3
        }
      }
    });
  }

  /* ================= FILE UPLOAD ================= */

  const dropArea = document.getElementById("drop-area");
  const fileInput = document.getElementById("fileInput");
  const preview = document.getElementById("preview");

  // If elements exist (works for both pages)
  if (!dropArea || !fileInput || !preview) return;

  /* CLICK TO OPEN FILE */
  dropArea.addEventListener("click", () => {
    fileInput.click();
  });

  /* SELECT FILE */
  fileInput.addEventListener("change", function () {
    const file = this.files[0];
    handleFile(file);
  });

  /* DRAG OVER */
  dropArea.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropArea.classList.add("active");
  });

  /* DRAG LEAVE */
  dropArea.addEventListener("dragleave", () => {
    dropArea.classList.remove("active");
  });

  /* DROP FILE */
  dropArea.addEventListener("drop", (e) => {
    e.preventDefault();
    dropArea.classList.remove("active");

    const file = e.dataTransfer.files[0];
    fileInput.files = e.dataTransfer.files;

    handleFile(file);
  });

  /* HANDLE FILE + PREVIEW */
  function handleFile(file) {
    if (!file) return;

    // Only allow images
    if (!file.type.startsWith("image/")) {
      alert("Please upload a valid image file");
      return;
    }

    // Show filename
    const text = dropArea.querySelector("p");
    if (text) text.textContent = file.name;

    // Preview
    const reader = new FileReader();
    reader.onload = function (e) {
      preview.src = e.target.result;
      preview.style.display = "block";
    };

    reader.readAsDataURL(file);
  }

});