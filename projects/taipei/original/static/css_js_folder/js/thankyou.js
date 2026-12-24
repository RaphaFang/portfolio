"use strict";

document.addEventListener("DOMContentLoaded", async function () {
  await orderGet();
});
function getQueryParams() {
  const params = {};
  const queryString = window.location.search;
  const urlParams = new URLSearchParams(queryString);
  urlParams.forEach((value, key) => {
    params[key] = value;
  });
  return params.number;
}
const orderNum = getQueryParams();

async function orderGet() {
  const response = await fetch(`/tdt/v1/api/order/${orderNum}`, {
    method: "GET",
    headers: {
      "Content-Type": "application/json",
    },
  });
  const result = await response.json();
  if (response.ok) {
    displayThankYouPage(result.data);
  } else {
    alert(result.message);
  }
}

function displayThankYouPage(d) {
  const bookInfoPic = document.getElementById("att-img-div");
  bookInfoPic.innerHTML = `
  <img class="att-img" src="${d.trip.attraction.image}" />`;

  const payState = document.getElementById("thepay");
  payState.textContent = d.status === 1 ? "Paid (demo)" : "Not paid";
  payState.className = d.status === 1 ? "sstate-c" : "sstate-type2";

  const thenumber = document.getElementById("thenumber");
  thenumber.textContent = d.number;

  let attrBlock = document.getElementById("theattr-div");
  attrBlock.innerHTML += `
    <p class="theattr-p">Attraction: ${d.trip.attraction.name}</p>
    <p class="theattr-p">Date: ${d.trip.date}</p>
    <p class="theattr-p">Time: ${d.trip.time}</p>
    <p class="theattr-p">Address: ${d.trip.attraction.address}</p>
    `;
  let contactBlock = document.getElementById("theattr-div-2");
  contactBlock.innerHTML += `
    <p class="theattr-p">Name: ${d.contact.name}</p>
    <p class="theattr-p">Email: ${d.contact.email}</p>
    <p class="theattr-p">Phone: ${d.contact.phone}</p>
      `;
}
