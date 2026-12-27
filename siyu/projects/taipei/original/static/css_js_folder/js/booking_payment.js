"use strict";
document.addEventListener("DOMContentLoaded", function () {
  document.getElementById("submit-button").addEventListener("click", () => orderPost("demo"));
});
async function orderPost(prime) {
  const contactName = document.getElementById("book-personal-info-place-name").value;
  const contactEmail = document.getElementById("book-personal-info-place-email").value;
  const contactTel = document.getElementById("book-personal-info-place-tel").value;
  const verData = JSON.parse(localStorage.getItem("journeyVerified"));

  let contactAndPrimeForm = {
    prime: prime,
    name: contactName,
    email: contactEmail,
    phone: contactTel,
    price: verData.price,
  };

  const response = await fetch("/tdt/v1/api/orders", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    credentials: "include",
    body: JSON.stringify(contactAndPrimeForm),
  });

  const result = await response.json();
  if (response.ok) {
    if (result.data.number) {
      window.location.href = `/tdt/v1/thankyou?number=${result.data.number}`;
    }
  } else {
    if (response.status === 403) {
      bookingDisplaySignIn();
    } else if (response.status === 400) {
      alert("Facing error booking this trip, " + result.message + ".");
    } else if (response.status === 422) {
      alert("Invalid user-info detected, please make sure the correct formate.");
    }
  }
}
