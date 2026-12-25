"use strict";
function stateCheckBeforeBooking() {
  const userInfo = localStorage.getItem("userInfo");
  if (userInfo) {
    window.location.href = "/tdt/v1/booking";
  } else {
    bookingDisplaySignIn();
  }
}
async function bookingPost() {
  const attrName = document.getElementById("title-of-attrac").innerText;
  const locId = document.getElementById("location-id").innerText;
  const dateInput = document.getElementById("date").value;
  const timeInput = document.querySelector('input[name="time"]:checked').value;
  const charge = timeInput === "morning" ? 2000 : 2500;
  let journeyForm = {
    attractionId: urlAttractionId,
    name: attrName,
    address: locId,
    image: picDataAll[0].toString(),
    date: dateInput,
    time: timeInput,
    price: charge,
  };

  const response = await fetch("/tdt/v1/api/booking", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    credentials: "include",
    body: JSON.stringify(journeyForm),
  });
  const result = await response.json();
  if (response.ok) {
    window.location.href = "/tdt/v1/booking";
  } else {
    if (response.status === 403) {
      bookingDisplaySignIn();
    } else if (response.status === 400) {
      alert(result.message);
    }
  }
}

function bookingDisplaySignIn() {
  const signinForm = document.getElementById("signin-form-div");
  const overlay = document.getElementById("overlay");
  signinForm.hidden = false;
  overlay.hidden = false;
  document.getElementById("signin-form-div").hidden = false;
}
