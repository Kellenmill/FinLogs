// Draws the shark sightings map on the /map/ page.
// The server puts the chosen species' sightings into the page as JSON
// (in the <script id="sighting-points"> tag), and this file draws them.

(function () {
  // Picking a species in the dropdown reloads the page for that species,
  // so the user doesn't have to press the button.
  var picker = document.getElementById("species_id");
  picker.addEventListener("change", function () {
    document.getElementById("map-picker").submit();
  });

  var mapBox = document.getElementById("map");
  if (typeof L === "undefined") {
    // Leaflet didn't load (for example, no internet connection)
    mapBox.textContent = "The map couldn't load. Check your internet connection.";
    return;
  }

  // Start with a view of the whole world
  var map = L.map("map", { worldCopyJump: true }).setView([20, 0], 2);

  // The background map pictures ("tiles") come from OpenStreetMap
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 18,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
  }).addTo(map);

  var points = JSON.parse(document.getElementById("sighting-points").textContent);
  var markers = [];

  points.forEach(function (p) {
    // Build the popup with textContent instead of HTML strings, so text
    // typed into a sighting is always shown as plain text.
    var popup = document.createElement("div");
    var title = document.createElement("strong");
    title.textContent = p.location;
    popup.appendChild(title);
    popup.appendChild(document.createElement("br"));
    popup.appendChild(document.createTextNode(p.date));
    if (p.length_m) {
      popup.appendChild(document.createElement("br"));
      popup.appendChild(document.createTextNode("Est. length: " + p.length_m + " m"));
    }

    markers.push(L.marker([p.lat, p.lon]).bindPopup(popup).addTo(map));
  });

  // Zoom the map so every sighting fits on screen
  if (markers.length === 1) {
    map.setView(markers[0].getLatLng(), 6);
  } else if (markers.length > 1) {
    map.fitBounds(L.featureGroup(markers).getBounds(), { padding: [30, 30], maxZoom: 8 });
  }
})();
