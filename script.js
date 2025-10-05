// Show / Hide Password
const togglePassword = document.querySelector("#togglePassword");
const password = document.querySelector("#password");

togglePassword.addEventListener("change", function () {
  if (this.checked) {
    password.type = "text";
  } else {
    password.type = "password";
  }
});
