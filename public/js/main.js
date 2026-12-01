(function () {
  // Footer year
  var yr = document.getElementById("yr");
  if (yr) yr.textContent = new Date().getFullYear();

  // Mobile menu
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  // Contact form: open WhatsApp or email with a prefilled message.
  // Update these two values (or set them in src/config.json and copy here).
  var WHATSAPP_NUMBER = "8801XXXXXXXXX";
  var EMAIL_ADDRESS = "hello@example.com";

  var form = document.getElementById("contact-form");
  if (!form) return;
  var err = document.getElementById("form-error");

  function compose() {
    var d = new FormData(form);
    var name = (d.get("name") || "").toString().trim();
    var phone = (d.get("phone") || "").toString().trim();
    if (!name || !phone) {
      err.hidden = false;
      return null;
    }
    err.hidden = true;
    return (
      "Hello Reliance Tax BD,\n\n" +
      "Name: " + name + "\n" +
      "Phone: " + phone + "\n" +
      "Service: " + d.get("service") + "\n\n" +
      (d.get("message") || "").toString().trim()
    );
  }

  form.querySelectorAll("[data-send]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var text = compose();
      if (!text) return;
      if (btn.getAttribute("data-send") === "whatsapp") {
        window.open("https://wa.me/" + WHATSAPP_NUMBER + "?text=" + encodeURIComponent(text), "_blank", "noopener");
      } else {
        window.location.href =
          "mailto:" + EMAIL_ADDRESS +
          "?subject=" + encodeURIComponent("Consultation request") +
          "&body=" + encodeURIComponent(text);
      }
    });
  });
})();
