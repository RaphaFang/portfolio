"use strict";
let nextPage = 0;
let nextKeyword = "";
document.addEventListener("DOMContentLoaded", async function () {
  try {
    let response = await fetch("/tdt/v1/api/mrts");
    if (!response.ok) {
      throw new Error("Network response was not ok " + response.statusText);
    }
    let data = await response.json();
    displayHtmlMrt(data["data"]);
  } catch (error) {
    console.error("Fetch error: ", error);
  }
  try {
    let response = await fetch(`/tdt/v1/api/attractions?page=0`);
    if (!response.ok) {
      throw new Error("Network response was not ok " + response.statusText);
    }
    let data = await response.json();
    displayHtmlAttrac(data["data"]);
    nextPage = data["nextPage"];
  } catch (error) {
    console.error("Fetch error: ", error);
  }
  waitForDivLoaded();

  waitForMrtLoaded();
  const observer = new IntersectionObserver(loadMore, {
    root: null,
    rootMargin: "0px",
    threshold: 0.2,
  });
  observer.observe(document.getElementById("load-more-trigger"));

  backtoMain();
});

document.addEventListener("DOMContentLoaded", function () {
  document.getElementById("search-btn").addEventListener("click", startSearch);
  document.getElementById("search-place").addEventListener("keyup", function (event) {
    if (event.key === "Enter") {
      startSearch();
    }
  });
});

document.addEventListener("DOMContentLoaded", function () {
  const secondMrt = document.getElementById("second-mrt");
  const scrollAmount = 100;
  const leftBtn = document.getElementById("left-mrt-btn");
  const rightBtn = document.getElementById("right-mrt-btn");

  leftBtn.addEventListener("click", function () {
    secondMrt.scrollBy({
      left: -scrollAmount,
      behavior: "smooth",
    });
  });
  rightBtn.addEventListener("click", function () {
    secondMrt.scrollBy({
      left: scrollAmount,
      behavior: "smooth",
    });
  });
});
function waitForDivLoaded() {
  const attractionsContainer = document.getElementById("attracDiv");
  attractionsContainer.addEventListener("click", (event) => {
    const container = event.target.closest(".background-image-container");
    if (container) {
      const attractionId = container.getAttribute("data-id");
      window.location.href = `/tdt/v1/attraction/${attractionId}`;
    }
  });
}
function waitForMrtLoaded() {
  const mrtContainer = document.getElementById("second-mrt");
  mrtContainer.addEventListener("click", async function (event) {
    if (event.target.tagName === "A") {
      event.preventDefault();
      let newKeyword = event.target.dataset.keyword;
      document.getElementById("search-place").value = newKeyword;

      try {
        let response = await fetch(`/tdt/v1/api/attractions?page=0&keyword=${encodeURIComponent(newKeyword)}`);
        if (!response.ok) {
          throw new Error("Network response was not ok " + response.statusText);
        }

        let data = await response.json();
        let attracDiv = document.getElementById("attracDiv");
        attracDiv.innerHTML = "";
        displayHtmlAttrac(data["data"]);
        nextKeyword = newKeyword;
        nextPage = data["nextPage"];
        const observer = new IntersectionObserver(loadMore, {
          root: null,
          rootMargin: "0px",
          threshold: 0.2,
        });
        observer.observe(document.getElementById("load-more-trigger"));
      } catch (error) {
        console.error("Fetch error: ", error);
      }
    }
  });
}

async function startSearch() {
  try {
    let searchedAttrac = document.getElementById("search-place").value;
    let response = await fetch(`/tdt/v1/api/attractions?page=0&keyword=${encodeURIComponent(searchedAttrac)}`);
    if (!response.ok) {
      throw new Error("Network response was not ok " + response.statusText);
    }

    let data = await response.json();
    let attracDiv = document.getElementById("attracDiv");
    attracDiv.innerHTML = "";
    displayHtmlAttrac(data["data"]);
    nextKeyword = searchedAttrac;
    nextPage = data["nextPage"];
    const observer = new IntersectionObserver(loadMore, {
      root: null,
      rootMargin: "0px",
      threshold: 0.2,
    });
    observer.observe(document.getElementById("load-more-trigger"));
  } catch (error) {
    console.error("Fetch error: ", error);
  }
}

function displayHtmlAttrac(data) {
  let attracDiv = document.getElementById("attracDiv");
  for (let n = 0; n < data.length; n++) {
    attracDiv.innerHTML += `
      <div class="background-image-container" data-id="${data[n]["id"]}">
        <div class="first-part">
          <div class="attraction-pic" id="attraction-pic-${n}">
            <img
              src="${data[n]["images"][0]}"
              alt="${data[n]["photo"]["alt"]}" loading="lazy"
              class="attraction-pic-hidden lazy"
            />
          </div>
          <div class="attraction-name-div">
            <div class="attraction-name">${data[n]["name"]}</div>
          </div>
        </div>
        <div class="third-part">
          <div class="mrt-name">${data[n]["mrt"]}</div>
          <div class="tag-name">${data[n]["category"]}</div>
        </div>
      </div>
    `;
  }
}
function displayHtmlMrt(data) {
  let mrtDiv = document.getElementById("second-mrt");
  for (let n = 0; n < data.length; n++) {
    mrtDiv.innerHTML += `
    <a href="#" class="mrt-item" id="mrt-keyword" data-keyword="${data[n]}">${data[n]}</a>
    `;
  }
}
async function addUpFetch(page) {
  const url = `/tdt/v1/api/attractions?page=${page}&keyword=${encodeURIComponent(nextKeyword)}`;
  let response = await fetch(url);
  if (!response.ok) {
    throw new Error("Network response was not ok " + response.statusText);
  }
  let data = await response.json();
  displayHtmlAttrac(data["data"]);
  nextPage = data["nextPage"];
}

function loadMore(entries, observer) {
  entries.forEach(function (entry) {
    if (entry.isIntersecting) {
      observer.unobserve(entry.target);
      if (nextPage !== null) {
        addUpFetch(nextPage, nextKeyword).then(() => {
          observer.observe(document.getElementById("load-more-trigger"));
        });
      } else {
        let attracDiv = document.getElementById("attracDiv");
        attracDiv.innerHTML += `
        <div class="the-empty-block-for-script" data-id="the-empty-block-for-script"></div>
        <div class="the-empty-block-for-script" data-id="the-empty-block-for-script"></div>
        <div class="the-empty-block-for-script" data-id="the-empty-block-for-script"></div>
        `;
      }
    }
  });
}
