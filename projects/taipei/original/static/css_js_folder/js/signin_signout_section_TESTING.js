"use strict";
async function tokenPut(inputJsonHere) {
  const response = await fetch("/tdt/v1/api/user/auth", {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(inputJsonHere),
    credentials: "include",
  });
  const result = await response.json();
  if (response.ok) {
  } else {
    console.error("Error:", result.message);
    displayLoginMessage(result.message);
  }
}
async function tokenGet(successMessage) {
  const response = await fetch("/tdt/v1/api/user/auth", {
    method: "GET",
    credentials: "include",
  });
  const result = await response.json();
  if (response.ok) {
    if (result["data"]) {
      const backHeight = document.getElementById("signin-form-div");
      if (backHeight) {
        backHeight.style.height = "350px";
      }
      const emailPart = document.getElementById("fieldin-email");
      if (emailPart) {
        emailPart.hidden = true;
      }
      if (successMessage) displayLoginMessage(successMessage);
      localStorage.setItem("userInfo", JSON.stringify(result.data));
    } else {
      localStorage.removeItem("userInfo");
    }
  } else {
    console.error("Error:", result.message);
    displayLoginMessage(result.message);
    localStorage.removeItem("userInfo");
  }
  signinOutSwitch();
}
function convertToJson(formDataInput) {
  const jsonData = {};
  formDataInput.forEach((value, key) => {
    jsonData[key] = value;
  });
  return jsonData;
}
function displayLoginMessage(message) {
  let errorCatchers = document.querySelectorAll(".error-catcher");
  errorCatchers.forEach((element) => {
    element.hidden = false;
    element.textContent = message;
  });
}
document.addEventListener("DOMContentLoaded", async function () {
  await tokenGet("");
  signinOutSwitch();
});
function signinOutSwitch() {
  let userInfo = JSON.parse(localStorage.getItem("userInfo"));
  let switchFormDiv = document.querySelectorAll(".switch-form");
  const login = document.getElementById("login-btn");
  const logout = document.getElementById("logout-btn");
  if (userInfo) {
    login.hidden = true;
    logout.hidden = false;
    logout.textContent = "Sign-out";
    switchFormDiv.forEach((element) => {
      element.hidden = true;
    });
  } else {
    login.hidden = false;
    logout.hidden = true;
    login.textContent = "Sign-in";
  }
}
async function deleteUserInfo() {
  const response = await fetch("/tdt/v1/api/user/logout", {
    method: "POST",
    credentials: "include",
  });
  if (response.ok) {
    localStorage.removeItem("userInfo");
    localStorage.removeItem("journeyRaw");
    localStorage.removeItem("journeyVerified");
    window.location.href = "/tdt/v1/";
  } else {
    console.error("Failed to log out:", await response.json());
  }
}
function userSignOut() {
  if (confirm("You're about to sign out from this page, do you want to sign out?")) {
    deleteUserInfo();
  } else {
  }
}
document.addEventListener("DOMContentLoaded", function () {
  displaySignIn();
});
function displaySignIn() {
  const loginBtn = document.getElementById("login-btn");
  const signinForm = document.getElementById("signin-form-div");
  const overlay = document.getElementById("overlay");
  if (loginBtn) {
    loginBtn.addEventListener("click", async function () {
      signinForm.hidden = false;
      overlay.hidden = false;
    });
  }
}
function hideErrorCatcher() {
  const errorCatchers = document.querySelectorAll(".error-catcher");
  errorCatchers.forEach((element) => {
    element.hidden = true;
  });
}





async function submitSigninForm() {
  await tokenPut({});
  await tokenGet("Signed in as demo visitor.");
  setTimeout(cancelFormDisplay, 900);
}

function cancelFormDisplay() {
  document.getElementById("signin-form-div").hidden = true;
  document.getElementById("overlay").hidden = true;
  hideErrorCatcher();
}
