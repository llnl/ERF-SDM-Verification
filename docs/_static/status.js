// Shows whether a cycle is running, read from status.json at view time.
// The element <div id="sdmv-live" data-url="..."></div> names the status.json to read.
document.addEventListener("DOMContentLoaded", function () {
  var box = document.getElementById("sdmv-live");
  if (!box) { return; }
  fetch(box.dataset.url, { cache: "no-store" })
    .then(function (response) { return response.json(); })
    .then(function (status) {
      var state = status.running ? "Running since " + status.created : "Last ran " + status.created;
      box.textContent = state + " (cycle " + status.cycle + ", ERF " + status.erf_sha.slice(0, 12) +
        "; status written " + status.written + ")";
    })
    .catch(function () { box.textContent = "Live status not available."; });
});
